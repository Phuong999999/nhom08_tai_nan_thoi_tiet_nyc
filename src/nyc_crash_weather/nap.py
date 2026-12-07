import csv
from pathlib import Path

def doc_csv(duong_dan: str | Path) -> list[dict]:
    """Doc file csv va tra ve danh sach cac dict, moi dict tuong ung voi 1 dong du lieu"""
    ds=[]
    with Path(duong_dan).open(encoding="utf-8-sig", newline="") as f:
        for d in csv.DictReader(f):
            ds.append(d)
    return ds
