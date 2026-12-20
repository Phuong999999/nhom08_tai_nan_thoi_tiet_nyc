import sys
import pytest
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.lop_co_so import DuLieuRongError, ThieuCotError
from nyc_crash_weather.lam_sach import lam_sach, thong_ke_lam_sach
from nyc_crash_weather.cau_hinh import CauHinhDuAn

DUONG_DAN_CAU_HINH = Path(__file__).parents[1] / "cau_hinh.yaml"
THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"
DUONG_DAN_THOI_TIET = THU_MUC_MAU / "LCD_USW00094728_2022_mau.csv"
DUONG_DAN_TAI_NAN = THU_MUC_MAU / "Motor_Vehicle_Collisions_-_Crashes_mau.csv"

def test_lam_sach_bang_rong() -> None:
    df_rong = pd.DataFrame()
    with pytest.raises(DuLieuRongError):
        lam_sach(df_rong)

def test_lam_sach_bang_thoi_tiet_thieu_cot_bat_buoc() -> None:
    cau_hinh = CauHinhDuAn.tu_yaml(DUONG_DAN_CAU_HINH)
    ten_cot = cau_hinh.danh_sach_cot["cot_thoi_tiet"]["tam_nhin_xa"]
    df_thieu = pd.read_csv(DUONG_DAN_THOI_TIET).drop(columns=ten_cot)
    with pytest.raises(ThieuCotError, match=ten_cot):
        lam_sach(df_thieu)

def test_lam_sach_bang_thoi_tiet_thuong() -> None:
    df_mau = pd.read_csv(DUONG_DAN_THOI_TIET)
    goc = df_mau.copy()
    kq1 = lam_sach(df_mau)
    kq2 = lam_sach(df_mau)

    assert isinstance(kq1, pd.DataFrame)
    assert not kq1.empty
    assert goc.equals(df_mau)
    assert kq1.equals(kq2)
    assert kq1.duplicated().sum() == 0

def test_lam_sach_bang_tai_nan_thuong() -> None:
    df_mau = pd.read_csv(DUONG_DAN_TAI_NAN)
    goc = df_mau.copy()
    kq1 = lam_sach(df_mau)
    kq2 = lam_sach(df_mau)

    assert isinstance(kq1, pd.DataFrame)
    assert not kq1.empty
    assert df_mau.equals(goc)
    assert kq1.equals(kq2)
    assert kq1.duplicated().sum() == 0

def test_thong_ke_lam_sach_bang_rong() -> None:
    df_rong = pd.DataFrame()
    with pytest.raises(DuLieuRongError):
        thong_ke_lam_sach(df_rong, df_rong)

def test_thong_ke_lam_sach_bang_tai_nan_thuong() -> None:
    df_truoc = pd.read_csv(DUONG_DAN_TAI_NAN)
    df_sau = lam_sach(df_truoc)
    kq = thong_ke_lam_sach(df_truoc, df_sau)

    assert kq == {"gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 225} ### TÍNH LẠI

def test_thong_ke_lam_sach_bang_thoi_tiet_thuong() -> None:
    df_truoc = pd.read_csv(DUONG_DAN_THOI_TIET)
    df_sau = lam_sach(df_truoc)
    kq = thong_ke_lam_sach(df_truoc, df_sau)

    assert kq == {"gia_tri_thieu": 3537,
                "ban_ghi_trung": 0,
                "kieu_sai": 10,
                "danh_muc_chuan_hoa": 317} ##can sua so dua theo du lieu mau chinh thuc   