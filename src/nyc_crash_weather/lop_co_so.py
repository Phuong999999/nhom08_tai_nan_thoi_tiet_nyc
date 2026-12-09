from abc import ABC, abstractmethod
import pandas as pd
from .cau_hinh import CauHinhDuAn

class LoiDuAn(Exception):
    """Ngoai le goc cho toan bo du an"""

class LoiDuLieu(LoiDuAn):
    """Ngoai le chung ve du lieu (3 ca bien)"""

class DuLieuRong(LoiDuLieu):
    """Bang du lieu rong"""

class ThieuCotBatBuoc(LoiDuLieu):
    """Bang thieu mot cot bat buoc"""

class CotToanGiaTriThieu(LoiDuLieu):
    """Bang co cac cot bat buoc chua toan gia tri thieu"""

class BoLamSachDuLieu(ABC):
    """###Kiem tra ca bien va thong ke lam sach chung."""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khoi tao bo lam sach voi doi tuong CauHinhDuAn"""
        self.cau_hinh = cau_hinh

    def kiem_tra_dau_vao(self, df: pd.DataFrame, cot_bat_buoc: list[str], cot_duoc_thieu: list[str]) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu"""
        if df is None or df.empty:
            raise DuLieuRong("Bang du lieu rong.")

        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if cot_thieu:
            raise ThieuCotBatBuoc(f"Bang thieu cot bat buoc: {cot_thieu}")

        cot_toan_thieu = [c for c in cot_bat_buoc if c not in cot_duoc_thieu and df[c].isna().all()]
        if cot_toan_thieu:
            raise CotToanGiaTriThieu(f"Bang co cot bat buoc chua toan gia tri thieu: {cot_toan_thieu}")

    @abstractmethod
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu tho va tra ve bang du lieu moi."""
        pass

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame, cot_khoa: list[str] | None = None, giu: str = "first") -> pd.DataFrame:
        """Xoa cac ban ghi trung lap."""
        return df.drop_duplicates(subset=cot_khoa, keep=giu)