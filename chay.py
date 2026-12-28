import argparse
import logging
import sys
from pathlib import Path
import pandas as pd
import time
from src.nyc_crash_weather import (lam_sach, nap_du_lieu, thong_ke_lam_sach,
                                tong_hop, tra_loi_cau_hoi, ve_bieu_do)
from src.nyc_crash_weather.cau_hinh import CauHinhDuAn
from src.nyc_crash_weather.phan_tich import gop_du_lieu

def main() -> int:
    """Diem vao chinh cua chuong trinh
    Tao tom_tat.json khi va chi khi nguoi dung nhap "tat-ca"."""
    parser = nhan_tham_so()
    args = parser.parse_args()
    logger = tao_logger()
    dieu_phoi = {"nap": xu_ly_nap,
                 "lam-sach": xu_ly_lam_sach,
                 "phan-tich": xu_ly_phan_tich,
                 "bieu-do": xu_ly_bieu_do,
                 "tat-ca": tao_tom_tat_json}
    try:
        cau_hinh = CauHinhDuAn.tu_yaml(Path(args.cau_hinh))
        dieu_phoi[args.giai_doan](cau_hinh, logger)
        return 0
    except Exception as exc:
        logger.error("That bai giai doan=%s: %s", args.giai_doan, exc)
        print(f"Loi giai doan {args.giai_doan}: {exc}", file=sys.stderr)
        return 1
    
def nhan_tham_so() -> argparse.ArgumentParser:
    """Khoi tao bo phan tich tham so dong lenh cho chay.py."""
    parser = argparse.ArgumentParser()

    parser.add_argument('-g', '--giai-doan', required=True, choices=['nap', 'lam-sach', 'phan-tich', 'bieu-do', 'tat-ca'])
    parser.add_argument('-c', '--cau-hinh', default=Path('cau_hinh.yaml'))

    return parser

def tao_logger(duong_dan_log: Path = Path("ket_qua/nhat_ky.log")) -> logging.Logger:
    """Tao logger ghi chi tiet vao ket_qua/nhat_ky.log."""
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("nyc_crash_weather.chay")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    handler = logging.FileHandler(duong_dan_log, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    return logger

def _bat_dau_giai_doan(log: logging.Logger, ten_giai_doan: str) -> None:
    """Ghi log thoi diem bat dau mot giai doan."""
    log.info(f"giai_doan={ten_giai_doan} trang_thai=bat_dau")

def _hoan_tat_giai_doan(log: logging.Logger, ten_giai_doan:str, chi_tiet:str) -> None:
    """Ghi log va in dong [xong] <giai_doan>"""
    log.info(f"giai_doan={ten_giai_doan} trang_thai=xong {chi_tiet}")
    print(f"[xong] {ten_giai_doan}")

def xu_ly_nap(cau_hinh: CauHinhDuAn, log: logging.Logger) -> dict:
    """Nap du lieu tho bang nap_du_lieu"""
    _bat_dau_giai_doan(log, "nap")
    duong_dan_tai_nan, duong_dan_thoi_tiet = cau_hinh.duong_dan["raw"]["tai_nan"], cau_hinh.duong_dan["raw"]["thoi_tiet"]

    df_tai_nan = nap_du_lieu(duong_dan_tai_nan)
    df_thoi_tiet = nap_du_lieu(duong_dan_thoi_tiet)

    so_dong_tai_nan = len(df_tai_nan)
    so_dong_thoi_tiet = len(df_thoi_tiet)

    log.info(f"giai_doan=nap nguon=tai_nan vao={so_dong_tai_nan} ra={so_dong_tai_nan} bi_loai=0")
    log.info(f"giai_doan=nap nguon=thoi_tiet vao={so_dong_thoi_tiet} ra={so_dong_thoi_tiet} bi_loai=0")

    so_dong_tho = so_dong_thoi_tiet + so_dong_tai_nan
    _hoan_tat_giai_doan(log, "nap", f"so_dong_vao={so_dong_tho} so_dong_ra={so_dong_tho} so_dong_bi_loai=0")

    tom_tat_nap = {"nguon_du_lieu":[{"ten": "tai_nan", "loai": Path(duong_dan_tai_nan).suffix.lstrip("."), "duong_dan": duong_dan_tai_nan},
                                    {"ten": "thoi_tiet", "loai": Path(duong_dan_thoi_tiet).suffix.lstrip("."), "duong_dan": duong_dan_thoi_tiet}],
                    "so_dong_tho": so_dong_tho}
    return tom_tat_nap

def tao_csv(duong_dan: str|Path, df: pd.DataFrame) -> None:
    """Tao file csv o duong dan cho truoc tu DataFrame
    Ghi de neu da ton tai file trong duong_dan"""
    p = Path(duong_dan)
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False, encoding="utf-8-sig")

def xu_ly_lam_sach(cau_hinh: CauHinhDuAn, log: logging.Logger) ->dict:
    """Lam sach du lieu, luu du lieu sach vao interim"""
    _bat_dau_giai_doan(log, "lam-sach")
    df_tai_nan = nap_du_lieu(cau_hinh.duong_dan["raw"]["tai_nan"])
    df_thoi_tiet = nap_du_lieu(cau_hinh.duong_dan["raw"]["thoi_tiet"])
    df_tai_nan_sach, df_thoi_tiet_sach = lam_sach(df_tai_nan), lam_sach(df_thoi_tiet)
    so_dong_vao = len(df_tai_nan) + len(df_thoi_tiet)
    so_dong_ra = len(df_tai_nan_sach) + len(df_thoi_tiet_sach)
    duong_dan_tai_nan_sach = cau_hinh.duong_dan["interim"]["tai_nan_sach"]
    duong_dan_thoi_tiet_sach = cau_hinh.duong_dan["interim"]["thoi_tiet_sach"]
    tao_csv(duong_dan_tai_nan_sach,df_tai_nan_sach)
    tao_csv(duong_dan_thoi_tiet_sach,df_thoi_tiet_sach)
    thong_ke_tai_nan = thong_ke_lam_sach(df_tai_nan, df_tai_nan_sach)
    thong_ke_thoi_tiet = thong_ke_lam_sach(df_thoi_tiet, df_thoi_tiet_sach)
    log.info(f"giai_doan=lam_sach nguon=tai_nan vao={len(df_tai_nan)} ra={len(df_tai_nan_sach)} bi_loai={len(df_tai_nan) - len(df_tai_nan_sach)} ly_do={thong_ke_tai_nan}")
    log.info(f"giai_doan=lam_sach nguon=thoi_tiet vao={len(df_thoi_tiet)} ra={len(df_thoi_tiet_sach)} bi_loai={len(df_thoi_tiet) - len(df_thoi_tiet_sach)} ly_do={thong_ke_thoi_tiet}")
    _hoan_tat_giai_doan(log, "lam-sach", f"so_dong_vao={so_dong_vao} so_dong_ra={so_dong_ra} so_dong_bi_loai={so_dong_vao - so_dong_ra}")
    tom_tat_lam_sach = {"so_dong_sach": so_dong_ra,
                        "thong_ke_lam_sach":{k: thong_ke_tai_nan[k] + thong_ke_thoi_tiet[k] for k in thong_ke_tai_nan}}
    return tom_tat_lam_sach
    
def xu_ly_phan_tich(cau_hinh: CauHinhDuAn, log: logging.Logger) -> dict:
    """Phan tich va gop du lieu, luu du lieu gop vao processed"""
    _bat_dau_giai_doan(log, "phan-tich")
    df_tai_nan_sach, df_thoi_tiet_sach = nap_du_lieu(cau_hinh.duong_dan["interim"]["tai_nan_sach"]), nap_du_lieu(cau_hinh.duong_dan["interim"]["thoi_tiet_sach"])
    vao = len(df_tai_nan_sach)
    df_gop = gop_du_lieu(df_tai_nan_sach,df_thoi_tiet_sach)
    tao_csv(cau_hinh.duong_dan["processed"]["du_lieu_gop"], df_gop)
    ra = len(df_gop)

    _hoan_tat_giai_doan(log, "phan-tich", f"so_dong_vao={vao} so_dong_ra={ra} so_dong_bi_loai={vao - ra}")

    tom_tat_phan_tich = {"ket_qua": tra_loi_cau_hoi(df_gop)}
    return tom_tat_phan_tich

def xu_ly_bieu_do(cau_hinh: CauHinhDuAn, log: logging.Logger) -> dict:
    """Tao bieu do va tao bang luu vao ket_qua"""
    _bat_dau_giai_doan(log, "bieu-do")
    df_gop = nap_du_lieu(cau_hinh.duong_dan["processed"]["du_lieu_gop"])
    duong_dan_bieu_do = ve_bieu_do(df_gop,cau_hinh.duong_dan["ket_qua"]["hinh"])
    duong_dan_bieu_do_str = [d.as_posix() for d in duong_dan_bieu_do]
    duong_dan_bang = []
    bang=cau_hinh.bang
    for h in bang:
        thu_muc = cau_hinh.duong_dan["ket_qua"]["bang"]
        ten_tep = bang[h]["ten"]
        duong_dan = f"{thu_muc}/{ten_tep}"
        tao_csv(duong_dan,(tong_hop(df_gop,bang[h]["theo"])))
        duong_dan_bang.append(duong_dan)
    _hoan_tat_giai_doan(log, "bieu-do", f"sinh ra {len(duong_dan_bieu_do)} bieu do gom: {duong_dan_bieu_do_str} bang gom: {duong_dan_bang}")
    tom_tat_bieu_do={"hinh": duong_dan_bieu_do_str,
                     "bang": duong_dan_bang}
    return tom_tat_bieu_do

def xu_ly_tat_ca(cau_hinh: CauHinhDuAn, log: logging.Logger) -> tuple[dict]:
    """Xu ly tat ca cac giai doan"""
    return xu_ly_nap(cau_hinh,log), xu_ly_lam_sach(cau_hinh,log), xu_ly_phan_tich(cau_hinh,log), xu_ly_bieu_do(cau_hinh,log)

def tao_noi_dung_tom_tat(cau_hinh: CauHinhDuAn, log: logging.Logger) -> dict:
    """Tao noi dung cho ham tom_tat.json"""
    tom_tat={}
    tom_tat["nhom"] = "08"
    tom_tat["thanh_vien"] = ["25280121", "25280123", "25280023"]
    tom_tat["cau_hoi"] = "Trong nam 2022 tai Thanh pho New York, ty le vu va cham giao thong gay thuong vong trong dieu kien thoi tiet bat loi thay doi the nao so voi khi troi quang rao, va o nhom phuong tien nao ty le nay chenh lech nhieu nhat giua hai trang thai thoi tiet?"
    bat_dau = time.perf_counter()
    d1 = xu_ly_tat_ca(cau_hinh,log)
    thoi_gian = time.perf_counter() - bat_dau
    for d2 in d1:
        tom_tat.update(d2)
    tom_tat["seed"] = cau_hinh.seed
    tom_tat["phien_ban_python"] = "3.13.5"
    tom_tat["thoi_gian_chay_giay"] = round(thoi_gian,1)
    return tom_tat

def tao_json(duong_dan: str|Path, du_lieu: dict) -> None:
    """Ghi 1 dict ra tep json"""
    import json
    p = Path(duong_dan)
    p.parent.mkdir(parents=True, exist_ok=True)
    noi_dung = json.dumps(du_lieu, ensure_ascii=False, indent=2)
    p.write_text(noi_dung, encoding="utf-8")

def tao_tom_tat_json(cau_hinh: CauHinhDuAn, log: logging.Logger) -> None:
    """Tao file tom_tat.json va chay tat ca giai doan"""
    du_lieu = tao_noi_dung_tom_tat(cau_hinh,log)
    tao_json(cau_hinh.duong_dan["ket_qua"]["tom_tat"],du_lieu)

if __name__ =="__main__":
    raise SystemExit(main())