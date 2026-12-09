from abc import ABC, abstractmethod
import pandas as pd
from pathlib import Path
from nyc_crash_weather.cau_hinh import CauHinhDuAn

class DuAnError(Exception):
    """Ngoai le goc cho toan bo du an"""

class DuongDanError:
    """Duong dan khong hop le"""

class DuLieuError(DuAnError):
    """Ngoai le chung ve du lieu"""

class DuLieuRongError(DuLieuError):
    """Bang du lieu rong"""

class ThieuCotError(DuLieuError):
    """Bang thieu mot cot bat buoc trong cac cot su dung"""

class CotToanGiaTriThieuError(DuLieuError):
    """Bang co cac cot bat buoc chua toan gia tri thieu"""

class CauHinhError(DuAnError):
    """Tep cau_hinh.yaml thieu hoac co gia tri khong hop le"""
    """Loi phat ra khi tao bieu do"""

class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho qua trinh nap du lieu"""

    def __init__(self):
        self.cac_duong_dan = [] #list cac duong dan da duoc nap

    @staticmethod
    def la_duong_dan_tuong_doi(duong_dan: str|Path) -> None:
        """Kiem tra xem duong_dan co phai duong_dan tuong doi.
        Bao DuongDanError neu la duong dan tuyet doi"""
        p=Path(duong_dan)
        if p.is_absolute():
            raise DuongDanError(f"{duong_dan} la duong dan tuyet doi")

    @staticmethod
    def kiem_tra_dinh_dang(duong_dan: str|Path, dinh_dang) -> None:
        """Kiem tra xem duong dan co dinh dang giong nhu ky vong khong
        Bao loi neu khong"""
        if Path(duong_dan).suffix().lower() != dinh_dang.lower():
            raise DuongDanError(f"{duong_dan} khong phai dinh dang {dinh_dang}")

    @staticmethod
    def tim_duong_dan(duong_dan: str|Path) -> None:
        """Kiem tra duong_dan co ton tai khong
        Bao loi neu khong"""
        if not Path(duong_dan).exists():
            raise DuongDanError(f"Khong tim thay{duong_dan}")

    @abstractmethod
    def nap(self,duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu va tra ve mot DataFrame."""    

class BoLamSachDuLieu(ABC):
    """Kiem tra ca bien va thong ke lam sach chung."""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khoi tao bo lam sach voi doi tuong CauHinhDuAn"""
        self.cau_hinh = cau_hinh

    def kiem_tra_dau_vao(self, df: pd.DataFrame, cot_bat_buoc: list[str]) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu"""
        if df is None or df.empty:
            raise DuLieuRongError("Bang du lieu rong.")

        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang thieu cot bat buoc: {cot_thieu}")

        cot_toan_thieu = [c for c in cot_bat_buoc if df[c].isna().all()]
        if cot_toan_thieu:
            raise CotToanGiaTriThieuError(f"Bang co cot bat buoc chua toan gia tri thieu: {cot_toan_thieu}")

    @abstractmethod
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu tho va tra ve bang du lieu moi."""
        pass

    @abstractmethod
    def _xoa_ban_ghi_trung(self, df: pd.DataFrame, cot_khoa: list[str] | None = None, giu: str = "first") -> pd.DataFrame:
        """Xoa cac ban ghi trung lap."""
        pass