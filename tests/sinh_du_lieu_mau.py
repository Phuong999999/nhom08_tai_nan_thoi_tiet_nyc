from pathlib import Path
import csv
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.cau_hinh import CauHinhDuAn
THU_MUC_GOC = Path(__file__).resolve().parents[1]
THU_MUC_TEST = THU_MUC_GOC / "tests"
RAW_DATA = THU_MUC_GOC / "data" / "raw" / "Motor_Vehicle_Collisions_-_Crashes.csv"
seed = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml").seed #lay tu cau_hinh.py
random.seed(seed) 

def doc_csv(raw: Path=RAW_DATA) -> tuple:
    """Doc file csv"""
    with raw.open(encoding="utf-8-sig", newline="") as f:
        doc = list(csv.reader(f))   
    return doc,len(doc)

def sinh_noi_dung(duong_dan: str|Path, n: int) -> None:
    """Sinh noi dung cho tep duong_dan lay tu n dong ngau nhien cua raw data"""
    with duong_dan.open("w",encoding="utf-8",newline="") as f:
        w = csv.writer(f)
        raw,so_dong = doc_csv()
        w.writerow(raw[0])
        for i in sorted(random.sample(range(1,so_dong),k=n)):
            w.writerow(raw[i])

def sinh_du_lieu_random(ten:str, n:int) -> Path:
    """Tao duong_dan trong du_lieu_mau, ghi de neu ton tai duong dan trung ten
    Duong_dan chua du lieu mau"""
    duong_dan = THU_MUC_TEST/"du_lieu_mau"/ten
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    sinh_noi_dung(duong_dan,n)
    return duong_dan

if __name__ == "__main__":
    sinh_du_lieu_random("tai_nan_mau.csv",50)
    print("Sinh du lieu mau thanh cong!!!")