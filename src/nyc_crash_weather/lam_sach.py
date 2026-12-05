import pandas as pd
from .cau_hinh import doc_yaml

class BoLamSachDuLieu:
    """Kiem tra ca bien va thong ke lam sach chung."""

    def __init__(self, cau_hinh: dict | None = None) -> None:
        """Khoi tao bo lam sach, tu dien cau hinh lay tu cau_hinh.yaml"""
        if cau_hinh is None:
            self.cau_hinh = doc_yaml("cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh
        self._thong_ke = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

class TaiNan(BoLamSachDuLieu):
    """Lam sach du lieu cho bo du lieu tai nan giao thong"""
    def _chuan_hoa_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

    def _chuan_hoa_so(self, df: pd.DataFrame) -> pd.DataFrame:
            pass

    def _chuan_hoa_chuoi(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

class ThoiTiet(BoLamSachDuLieu):
    """Lam sach du lieu cho bo du lieu tai nan giao thong"""
    def _chuan_hoa_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

    def _chuan_hoa_so(self, df: pd.DataFrame) -> pd.DataFrame:
            pass

def _chon_bo_lam_sach(df: pd.DataFrame) -> BoLamSachDuLieu:
    """Chon bo lam sach cho du lieu dua vao ten cot"""
    cau_hinh = doc_yaml("cau_hinh.yaml")
    if "CRASH DATE" in df.columns and "CRASH TIME" in df.columns:
        return TaiNan(cau_hinh)
    return ThoiTiet(cau_hinh)
