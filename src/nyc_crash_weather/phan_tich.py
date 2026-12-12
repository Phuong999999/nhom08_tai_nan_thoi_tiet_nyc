import logging
import pandas as pd
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .lop_co_so import BoKiemTraDauVao, BoPhanTich

logger = logging.getLogger(__name__)

def gop_du_lieu(df_tai_nan: pd.DataFrame, df_thoi_tiet: pd.DataFrame, nam_loc: str | None = "2022") -> pd.DataFrame:
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    cot_tn = [c for c in cau_hinh.danh_sach_cot["cot_tai_nan"] if c in df_tai_nan.columns]
    cot_tt = [c for c in cau_hinh.danh_sach_cot["cot_thoi_tiet"] if c in df_thoi_tiet.columns]

    if "TIME" in df_thoi_tiet.columns and "TIME" not in cot_tt:
        cot_tt.append("TIME")

    tn = df_tai_nan[cot_tn].copy()
    tt = df_thoi_tiet[cot_tt].copy()

    if nam_loc is not None:
        tn = tn[tn["CRASH DATE"].astype("string").str.endswith(f"/{nam_loc}")].copy()
        tt = tt[tt["DATE"].astype("string").str.endswith(f"/{nam_loc}")].copy()

    truoc = len(tn)
    ket_qua = tn.merge(tt, 
                       left_on=["CRASH DATE", "CRASH TIME"], 
                       right_on=["DATE", "TIME"], 
                       how="left", validate="many_to_one").drop(columns=["DATE", "TIME"])
    logger.info(f"Gop tai nan va thoi tiet trong nam {nam_loc}: {truoc} -> {len(ket_qua)} dong.")
    return ket_qua

class PhanTichThuongVong(BoPhanTich):
    def __init__(self) -> None:
        self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC/"cau_hinh.yaml")

    @property
    def cot_bat_buoc(self):
        return 

    def kiem_tra_dau_vao(self, df, cot_duoc_thieu):
        return BoPhanTich(cau_hinh).kiem_tra_dau_vao(df, cot_duoc_thieu)

    def phan_tich(self, df: pd.DataFrame) -> None:
        pass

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