import sys
import pytest
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.lop_co_so import DuongDanError
from nyc_crash_weather.nap import nap_du_lieu

DUONG_DAN_THOI_TIET = Path("tests/du_lieu_mau/thoi_tiet_mau.csv")
DUONG_DAN_TAI_NAN = Path("tests/du_lieu_mau/tai_nan_mau.csv")

def test_nap_du_lieu_duong_dan_sai_dinh_dang() -> None:
    """Test ca bien sai dinh dang cua nap du lieu."""
    p_sai = Path("tests/du_lieu_mau/sai.json")
    with pytest.raises(DuongDanError):
        nap_du_lieu(p_sai)

def test_nap_du_lieu_thoi_tiet_thuong() -> None:
    """Test ca thuong bang thoi tiet cua nap du lieu."""
    ten_cot = ["DATE", "DailySnowDepth"]
    df = nap_du_lieu(DUONG_DAN_THOI_TIET)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 50
    assert all(c in df.columns for c in ten_cot)

def test_nap_du_lieu_tai_nan_thuong() -> None:
    """Test ca thuong bang tai nan cua nap du lieu."""
    ten_cot = ["CRASH TIME", "NUMBER OF PERSONS INJURED"]
    df = nap_du_lieu(DUONG_DAN_TAI_NAN)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 50
    assert all(c in df.columns for c in ten_cot)