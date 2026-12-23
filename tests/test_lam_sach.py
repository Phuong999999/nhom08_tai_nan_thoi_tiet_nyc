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
DUONG_DAN_THOI_TIET = Path("tests/du_lieu_mau/thoi_tiet_mau.csv")
DUONG_DAN_TAI_NAN = Path("tests/du_lieu_mau/tai_nan_mau.csv")

def test_lam_sach_bang_rong() -> None:
    """Test ca bien bang rong cua lam sach."""
    df_rong = pd.DataFrame()
    with pytest.raises(DuLieuRongError):
        lam_sach(df_rong)

def test_lam_sach_bang_thoi_tiet_thieu_cot_bat_buoc() -> None:
    """Test ca bien bang thoi tiet thieu cot cua lam sach."""
    cau_hinh = CauHinhDuAn.tu_yaml(DUONG_DAN_CAU_HINH)
    ten_cot = cau_hinh.danh_sach_cot["cot_thoi_tiet"]["tam_nhin_xa"]
    df_thieu = pd.read_csv(DUONG_DAN_THOI_TIET).drop(columns=ten_cot)
    with pytest.raises(ThieuCotError, match=ten_cot):
        lam_sach(df_thieu)

def test_lam_sach_bang_thoi_tiet_thuong() -> None:
    """Test ca thuong bang thoi tiet cua lam sach."""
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
    """Test ca thuong bang tai nan cua lam sach."""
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
    """Test ca bien bang rong cua thong ke lam sach."""
    df_rong = pd.DataFrame()
    with pytest.raises(DuLieuRongError):
        thong_ke_lam_sach(df_rong, df_rong)

def test_thong_ke_lam_sach_bang_tai_nan_thuong() -> None:
    """Test ca thuong bang tai nan cua thong ke lam sach."""
    df_truoc = pd.read_csv(DUONG_DAN_TAI_NAN)
    df_sau = lam_sach(df_truoc)
    kq = thong_ke_lam_sach(df_truoc, df_sau)

    assert kq == {"gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 180} # 47 CRASH DATE + 35 CRASH TIME + 49 TYPE 1 + 45 TYPE 2 + 4 TYPE 3

def test_thong_ke_lam_sach_bang_thoi_tiet_thuong() -> None:
    """Test ca thuong bang thoi tiet cua thong ke lam sach."""
    df_truoc = pd.read_csv(DUONG_DAN_THOI_TIET)
    df_sau = lam_sach(df_truoc)
    kq = thong_ke_lam_sach(df_truoc, df_sau)

    assert kq == {"gia_tri_thieu": 40, # 40 HourlyPresentWeatherType
                "ban_ghi_trung": 0,
                "kieu_sai": 2, # 2 HourlyPrecipitation
                "danh_muc_chuan_hoa": 60} # 50 DATE + 10 HourlyPresentWeatherType