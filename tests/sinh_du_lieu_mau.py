from pathlib import Path
import csv
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.cau_hinh import CauHinhDuAn
THU_MUC_GOC = Path(__file__).resolve().parents[1]
THU_MUC_TEST = THU_MUC_GOC / "tests"
cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC/"cau_hinh.yaml")
RAW_TAI_NAN = THU_MUC_GOC / cau_hinh.duong_dan['raw']['tai_nan']
RAW_THOI_TIET = THU_MUC_GOC / cau_hinh.duong_dan['raw']['thoi_tiet']
GOP = THU_MUC_GOC / cau_hinh.duong_dan['processed']['du_lieu_gop']
DU_LIEU_MAU = {"tai_nan_mau.csv": RAW_TAI_NAN,
               "thoi_tiet_mau.csv": RAW_THOI_TIET,
               "gop_mau.csv": GOP}    #dictionary chua {ten file du lieu mau: raw_data}

seed = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml").seed #lay tu cau_hinh.py
random.seed(seed) 

def doc_csv(raw: Path) -> tuple:
    """Doc file csv"""
    with raw.open(encoding="utf-8-sig", newline="") as f:
        doc = list(csv.reader(f))   
    return doc,len(doc)

def sinh_noi_dung(duong_dan: str|Path, raw: Path, n: int) -> None:
    """Sinh noi dung cho tep duong_dan lay tu n dong ngau nhien cua raw data"""
    with duong_dan.open("w",encoding="utf-8",newline="") as f:
        w = csv.writer(f)
        raw,so_dong = doc_csv(raw)
        w.writerow(raw[0])
        for i in sorted(random.sample(range(1,so_dong),k=n)):
            w.writerow(raw[i])

def sinh_tep_mau(ten:str, raw:Path, n:int):
    """Tao duong_dan trong du_lieu_mau, ghi de neu ton tai duong dan trung ten
    Duong_dan chua du lieu mau"""
    duong_dan = THU_MUC_TEST/"du_lieu_mau"/ten
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    sinh_noi_dung(duong_dan, raw, n)

def sinh_du_lieu_mau(du_lieu_mau=DU_LIEU_MAU) -> None:
    """Sinh 3 tep du lieu mau: tai_nan_mau, thoi_tiet_mau, gop_mau co dinh dang csv"""
    for ten, raw in du_lieu_mau.items():
        sinh_tep_mau(ten, raw, 50)

if __name__ == "__main__":
    sinh_du_lieu_mau()
    print("Sinh du lieu mau thanh cong!!!")