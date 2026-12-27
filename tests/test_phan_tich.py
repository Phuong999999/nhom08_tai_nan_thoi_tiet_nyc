import sys
import pytest
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.lop_co_so import ThieuCotError, CotToanGiaTriThieuError
from nyc_crash_weather.phan_tich import tra_loi_cau_hoi, tong_hop
from nyc_crash_weather.cau_hinh import CauHinhDuAn, THU_MUC_GOC

DUONG_DAN_GOP = Path("tests/du_lieu_mau/gop_mau.csv")

def test_tra_loi_cau_hoi_cot_toan_gia_tri_thieu() -> None:
    """Test ca bien cot toan gia tri thieu cua phan tich."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    df = pd.read_csv(DUONG_DAN_GOP)
    df_cot_thieu = df.copy()
    df_cot_thieu[cau_hinh.danh_sach_cot["cot_gop"]["so_nguoi_bi_thuong"]] = pd.NA
    with pytest.raises(CotToanGiaTriThieuError):
        tra_loi_cau_hoi(df_cot_thieu)

def test_tra_loi_cau_hoi_bang_thuong() -> None:
    """Test ca thuong cua phan tich."""
    df = pd.read_csv(DUONG_DAN_GOP)
    goc = df.copy()
    kq = tra_loi_cau_hoi(df)

    assert df.equals(goc)
    assert set(kq.keys()) == {
        "ty_le_thuong_vong_bat_loi",
        "ty_le_thuong_vong_quang_rao",
        "chenh_lech_ty_le",
        "nhom_phuong_tien_cao_nhat",
        "chenh_lech_giua_bat_loi_va_quang_rao_cao_nhat",
    }
    assert isinstance(kq["ty_le_thuong_vong_bat_loi"], float)
    assert isinstance(kq["ty_le_thuong_vong_quang_rao"], float)
    assert isinstance(kq["chenh_lech_ty_le"], float)
    assert isinstance(kq["nhom_phuong_tien_cao_nhat"], str)
    assert isinstance(kq["chenh_lech_giua_bat_loi_va_quang_rao_cao_nhat"], float)

def test_tong_hop_bang_thieu_cot() -> None:
    """Test ca bien bang thieu cot cua tong hop."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    cot = cau_hinh.danh_sach_cot["cot_gop"]
    df = pd.read_csv(DUONG_DAN_GOP)
    df_thieu_cot = df.drop(columns=cot["trang_thai_thoi_tiet"])
    with pytest.raises(ThieuCotError):
        tong_hop(df_thieu_cot, [cot["trang_thai_thoi_tiet"]])

def test_tong_hop_bang_thuong() -> None:
    """Test ca thuong cua tong hop."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    trang_thai = cau_hinh.danh_sach_cot["cot_gop"]["trang_thai_thoi_tiet"]
    df = pd.read_csv(DUONG_DAN_GOP)
    goc = df.copy()
    kq = tong_hop(df, [trang_thai])

    assert isinstance(kq, pd.DataFrame)
    assert not kq.empty
    assert df.equals(goc)
    assert {"so_vu_co_thuong_vong", "tong_so_vu", "ty_le_co_thuong_vong"}.issubset(kq.columns)