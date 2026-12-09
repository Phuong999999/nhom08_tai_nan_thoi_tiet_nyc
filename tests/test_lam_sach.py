import sys
import pytest
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.lop_co_so import DuLieuRongError, ThieuCotError
from nyc_crash_weather.lam_sach import lam_sach
from nyc_crash_weather.cau_hinh import CauHinhDuAn

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"

p_thoi_tiet = THU_MUC_MAU / "LCD_USW00094728_2022_mau.csv"
p_tai_nan = THU_MUC_MAU / "Motor_Vehicle_Collisions_-_Crashes_mau.csv"

def test_lam_sach_bang_rong() -> None:
    df_rong = pd.DataFrame()
    with pytest.raises(DuLieuRongError):
        lam_sach(df_rong)

def test_lam_sach_bang_thoi_tiet_thieu_cot_bat_buoc() -> None:
    cau_hinh = CauHinhDuAn.tu_yaml(Path(__file__).resolve().parents[1] / "cau_hinh.yaml")
    ten_cot = cau_hinh.danh_sach_cot.get("cot_thoi_tiet", [])[0]
    df_thieu = pd.read_csv(p_thoi_tiet).drop(columns=[ten_cot])
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu)

def test_lam_sach_bang_thoi_tiet_thuong() -> None:
    df_mau = pd.read_csv(p_thoi_tiet)
    goc = df_mau.copy()
    kq1 = lam_sach(df_mau)
    kq2 = lam_sach(df_mau)

    assert isinstance(kq1, pd.DataFrame)
    assert not kq1.empty
    assert goc.equals(df_mau)
    assert kq1.equals(kq2)
    assert kq1.duplicated().sum() == 0

def test_lam_sach_bang_tai_nan_thuong() -> None:
    df_mau = pd.read_csv(p_tai_nan)
    goc = df_mau.copy()
    kq1 = lam_sach(df_mau)
    kq2 = lam_sach(df_mau)

    assert isinstance(kq1, pd.DataFrame)
    assert not kq1.empty
    assert df_mau.equals(goc)
    assert kq1.equals(kq2)
    assert kq1.duplicated().sum() == 0