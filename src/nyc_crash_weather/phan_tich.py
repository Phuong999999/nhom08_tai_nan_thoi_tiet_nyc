import logging
import pandas as pd
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .lop_co_so import BoPhanTich, DuLieuRongError

logger = logging.getLogger(__name__)

def gop_du_lieu(df_tai_nan: pd.DataFrame, df_thoi_tiet: pd.DataFrame) -> pd.DataFrame:
    """Gop hai bang du lieu theo khoa chung va loc bo cac cot khong can dung."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    nam_loc = cau_hinh.loc_du_lieu["nam_loc"]
    ds_cot_tn_ch = cau_hinh.danh_sach_cot["cot_tai_nan"]
    ds_cot_tt_ch = cau_hinh.danh_sach_cot["cot_thoi_tiet"]

    ds_cot_tn = [v for v in ds_cot_tn_ch.values() if isinstance(v, str)] + list(ds_cot_tn_ch.get("loai_xe_khong_bat_buoc", []))
    ds_cot_tt = [v for v in ds_cot_tt_ch.values() if isinstance(v, str)]

    cot_tn = [c for c in ds_cot_tn if c in df_tai_nan.columns]
    cot_tt = [c for c in ds_cot_tt if c in df_thoi_tiet.columns]

    cot_ngay_tn = ds_cot_tn_ch["ngay_tai_nan"]
    cot_gio_tn = ds_cot_tn_ch["gio_tai_nan"]
    cot_ngay_tt = ds_cot_tt_ch["ngay"]
    cot_gio_tt = ds_cot_tt_ch.get("gio", "TIME")
    cot_tttt_tt = ds_cot_tt_ch.get("trang_thai_thoi_tiet", "WeatherStatus")

    if cot_gio_tt in df_thoi_tiet.columns and cot_gio_tt not in cot_tt:
        cot_tt.append(cot_gio_tt)
    if cot_tttt_tt in df_thoi_tiet.columns and cot_tttt_tt not in cot_tt:
            cot_tt.append(cot_tttt_tt)

    tn = df_tai_nan[cot_tn].copy()
    tt = df_thoi_tiet[cot_tt].copy()
    if nam_loc is not None:
        tn = tn[tn[cot_ngay_tn].astype("string").str.endswith(f"/{nam_loc}")].copy()
        tt = tt[tt[cot_ngay_tt].astype("string").str.endswith(f"/{nam_loc}")].copy()
    truoc = len(tn)
    ket_qua = tn.merge(tt, 
                       left_on=[cot_ngay_tn, cot_gio_tn], 
                       right_on=[cot_ngay_tt, cot_gio_tt], 
                       how="left", validate="many_to_one").drop(columns=[cot_ngay_tt, cot_gio_tt])
    logger.info(f"Gop tai nan va thoi tiet trong nam {nam_loc}: {truoc} -> {len(ket_qua)} dong.")
    return ket_qua

class PhanTichThuongVong(BoPhanTich):
    """Lop con phan tich cho ve mot: ty le thuong vong thay doi giua thoi tiet bat loi va quang rao."""
    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        if cau_hinh is None:
            cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC/"cau_hinh.yaml")
        super().__init__(cau_hinh)

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve cot bat buoc cho ve mot cau hoi phan tich lay tu cau_hinh."""
        return self.cau_hinh.cot_phan_tich["thuong_vong"].values() ##CAN CHINH SUA PHU THUOC CAU_HINH

    def _ty_le_nhom(self, df: pd.DataFrame, nhan: str) -> float:
        """Tinh ty le vu co thuong vong trong mot nhom thoi tiet."""
        thuoc_nhom = df["NhanThoiTiet"] == nhan
        tong_so_vu = int(thuoc_nhom.sum())
        if tong_so_vu == 0:
            return 0.0
        co_tv = self._co_thuong_vong(df)
        so_vu_co_tv = int((co_tv & thuoc_nhom).sum())
        return round((so_vu_co_tv / tong_so_vu) * 100, 2)

    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich du lieu de tra loi ve mot cau hoi phan tich."""
        cot_duoc_thieu = None ##CAN CHINH SUA THEM PHU THUOC CAU HINH (# COT VEHICLE CODE 3 4 5)
        self.kiem_tra_dau_vao(df, cot_duoc_thieu)
        ty_le_bat_loi = self._ty_le_nhom(df, "bat loi")
        ty_le_quang_rao = self._ty_le_nhom(df, "quang rao")
        return {"ty_le_thuong_vong_bat_loi": ty_le_bat_loi,
                "ty_le_thuong_vong_quang_rao": ty_le_quang_rao,
                "chenh_lech_ty_le": round(abs(ty_le_bat_loi - ty_le_quang_rao), 2)}

class PhanTichPhuongTien(BoPhanTich):
    """Lop con phan tich cho ve hai: nhom phuong tien co ty trong gay thuong vong cao nhat trong thoi tiet bat loi."""
    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        if cau_hinh is None:
            cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC/"cau_hinh.yaml")
        super().__init__(cau_hinh)

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve cot bat buoc cho ve hai cau hoi phan tich lay tu cau_hinh"""
        return self.cau_hinh.cot_phan_tich["phuong_tien"].values()##CAN CHINH SUA THEM PHU THUOC CAU_HINH

    @staticmethod
    def _lay_gia_tri(cap: tuple[str,float]) -> float:
        """Lay gia tri dung sau cua cap tuple."""
        return cap[1]

    def _luot_phuong_tien(self, df: pd.DataFrame) -> pd.Series:
        """Gop cac cot phuong tien cua vu co thuong vong khi bat loi ve mot Series."""
        cac_dong = df[(df["NhanThoiTiet"] == "bat loi") & self._co_thuong_vong(df)]
        cac_cot = list(self.cau_hinh.cot_phan_tich["phuong_tien"].values())
        return cac_dong[cac_cot].melt()["value"].dropna()

    def _dem_theo_nhom(self, luot: pd.Series) -> pd.Series:
        """Dem so luot cac nhom phuong tien."""
        muc = self.cau_hinh.phan_loai_phuong_tien["chia_theo_nhom"]
        nhom_tuong_ung = {phuong_tien: nhom for nhom, cac_phuong_tien in muc.items() for phuong_tien in cac_phuong_tien}
        return luot.map(nhom_tuong_ung).dropna().value_counts()

    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich du lieu de tra loi ve hai cau hoi phan tich."""
        cot_duoc_thieu = None ##CAN CHINH SUA THEM
        self.kiem_tra_dau_vao(df, cot_duoc_thieu)
        dem = self._dem_theo_nhom(self._luot_phuong_tien(df))
        if dem.empty:
            raise DuLieuRongError("Khong co vu thuong vong nao khi thoi tiet bat loi.")
        ty_trong = (dem / int(dem.sum()) * 100).round(2)
        nhom_lon_nhat, ty_trong_lon_nhat = max(ty_trong.items(), key=self._lay_gia_tri)
        return {"nhom_phuong_tien_cao_nhat": nhom_lon_nhat,
                "ty_trong_nhom_phuong_tien_cao_nhat": ty_trong_lon_nhat}

class BoTraLoi:
    """Chay cac bo phan tich va gop ket qua ve mot dict."""
    def __init__(self, cac_bo: list[BoPhanTich]) -> None:
        self.cac_bo = cac_bo

    def tra_loi(self, df: pd.DataFrame) -> dict[str, object]:
        """Gop cau tra loi thanh mot dict."""
        return {khoa: gia_tri for bo in self.cac_bo for khoa, gia_tri in bo.phan_tich(df).items()}

def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich."""
    return BoTraLoi([PhanTichThuongVong(), PhanTichPhuongTien()]).tra_loi(df)

if __name__ == "__main__":
    # Tao 2 bang nho gia lap de kiem tra logic gop
    tn_mau = pd.DataFrame({
        "CRASH DATE": ["01/01/2022", "01/01/2022", "15/05/2021"],
        "CRASH TIME": ["08:00", "08:00", "10:00"],
        "NUMBER OF PERSONS INJURED": [1, 0, 2],
    })
    tt_mau = pd.DataFrame({
        "DATE": ["01/01/2022", "01/01/2022"],
        "TIME": ["08:00", "09:00"],
        "HourlyPrecipitation": [0.5, 0.0],
        "DailySnowDepth": [150.0, 150.0],
    })

    kq = gop_du_lieu(tn_mau, tt_mau)
    print("So dong sau gop:", len(kq))        # Phai ra 2 (bo dong nam 2021, khong no dong)
    print("Cac cot sau gop:", list(kq.columns)) # Phai bo duoc cot DATE, TIME thua
    print(kq)