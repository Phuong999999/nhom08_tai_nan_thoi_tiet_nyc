import sys
import pytest
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.lop_co_so import DuLieuRongError, ThieuCotError, CotToanGiaTriThieuError
from nyc_crash_weather.phan_tich import tra_loi_cau_hoi
from nyc_crash_weather.cau_hinh import CauHinhDuAn

DUONG_DAN_THOI_TIET = Path("tests/du_lieu_mau/LCD_USW00094728_2022_mau.csv")
DUONG_DAN_TAI_NAN = Path("tests/du_lieu_mau/Motor_Vehicle_Collisions_-_Crashes_mau.csv")
DUONG_DAN_GOP = None

def test_phan_tich_bang_toan_gia_tri_thieu() -> None:
    df_thieu_cot =  pd.DataFrame({
        "CRASH DATE": ["2022-01-01", "2022-01-02", "2022-01-03"],
        "CRASH TIME": ["8:30", "17:05", "23:40"],
        "NUMBER OF PERSONS INJURED": [0, 2, 1],
        "NUMBER OF PERSONS KILLED": [None, None, None],
        "VEHICLE TYPE CODE 1": ["Sedan", "Taxi", "Bike"],
        "VEHICLE TYPE CODE 2": ["Sedan", "SUV", "Bus"],
        "VEHICLE TYPE CODE 3": ["SUV", "Taxi", "SUV"],
        "VEHICLE TYPE CODE 4": ["SUV", "SUV", "Truck"],
        "VEHICLE TYPE CODE 5": ["Van", None, None],
        "HourlyPrecipitation": [0.0, 1.2, 0.0],
        "HourlyVisibility": [16.093, 4.8, 16.093],
        "HourlyWindSpeed": [10.0, 25.0, 8.0],
        "HourlyPresentWeatherType": ["khong hien tuong", "co hien tuong", "khong hien tuong"],
        "WeatherStatus": ["bat loi", "bat loi", "quang rao"]
        })
    with pytest.raises(CotToanGiaTriThieuError):
        tra_loi_cau_hoi(df_thieu_cot)
