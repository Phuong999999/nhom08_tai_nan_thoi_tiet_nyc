from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
from pathlib import Path
from .cau_hinh import CauHinhDuAn

class DuAnError(Exception):
    """Ngoai le goc cho toan bo du an"""

class DuongDanError(DuAnError):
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

class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho qua trinh nap du lieu"""

    def __init__(self):
        self.cac_duong_dan = [] #list cac duong dan da duoc nap

    @staticmethod
    def kiem_tra_duong_dan(duong_dan: str|Path, dinh_dang) -> None:
        """Kiem tra duong dan ton tai, la duong dan tuong doi va dung dinh dang
        Bao loi neu khong"""
        p=Path(duong_dan)
        if not p.exists():
            raise DuongDanError(f"Khong tim thay{duong_dan}")
        if p.is_absolute():
            raise DuongDanError(f"{duong_dan} la duong dan tuyet doi")
        if p.suffix.lower() != dinh_dang.lower():
            raise DuongDanError(f"{duong_dan} khong phai dinh dang {dinh_dang}")

    @abstractmethod
    def nap(self,duong_dan: str | Path) -> pd.DataFrame:
        """Nap du lieu va tra ve mot DataFrame."""

class BoKiemTraDauVao():
    """Lop dinh nghia cho viec kiem tra bang du lieu dau vao"""
    def __init__(self, cot_bat_buoc: list[str], cot_duoc_thieu: list[str] | None = None) -> None:
        self.cot_bat_buoc = cot_bat_buoc
        self.cot_duoc_thieu = cot_duoc_thieu or []

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu"""
        if df is None or df.empty:
            raise DuLieuRongError("Bang du lieu rong.")

        cot_thieu = [c for c in self.cot_bat_buoc if c not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang thieu cot bat buoc: {cot_thieu}")

        cot_toan_thieu = [c for c in self.cot_bat_buoc if c not in self.cot_duoc_thieu and df[c].isna().all()]
        if cot_toan_thieu:
            raise CotToanGiaTriThieuError(f"Bang co cot bat buoc chua toan gia tri thieu: {cot_toan_thieu}")

class BoLamSachDuLieu(ABC):
    """Kiem tra ca bien va thong ke lam sach chung."""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khoi tao bo lam sach voi doi tuong CauHinhDuAn"""
        self.cau_hinh = cau_hinh

    def kiem_tra_dau_vao(self, df: pd.DataFrame, cot_bat_buoc: list[str], cot_duoc_thieu: list[str] | None = None) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu"""
        BoKiemTraDauVao(cot_bat_buoc, cot_duoc_thieu).kiem_tra_dau_vao(self, df)

    @abstractmethod
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu tho va tra ve bang du lieu moi."""
        pass

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame, cot_khoa: list[str] | None = None, giu: str = "first") -> pd.DataFrame:
        """Xoa cac ban ghi trung lap."""
        return df.drop_duplicates(subset=cot_khoa, keep=giu)

class BoPhanTich(ABC):
    """Lop tuong trung dung chung cho phan tich du lieu va tra loi mot ve cau hoi phan tich."""
    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        self.cau_hinh = cau_hinh

    @property
    @abstractmethod
    def cot_bat_buoc(self) -> list[str]:
        """Danh sach cot can cho viec tra loi cau hoi."""

    def kiem_tra_dau_vao(self, df: pd.DataFrame, cot_duoc_thieu: list[str]) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu."""
        BoKiemTraDauVao(self.cot_bat_buoc, cot_duoc_thieu).kiem_tra_dau_vao(df)

    def _co_thuong_vong(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve Series chua True khi co thuong vong, False khi khong co thuong vong."""
        cot = self.cau_hinh.cot_phan_tich["thuong_vong"] ##CAN CHINH SUA THEM
        return (df[cot["cot_bi_thuong"]] > 0) | (df[cot["cot_tu_vong"]] > 0)

    @abstractmethod
    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich du lieu de tra loi cau hoi."""

    def _gan_nhan_bat_loi(self, df_gop: pd.DataFrame) -> pd.DataFrame:
        """Gan nhan bat loi cho bang da gop de phuc vu cho viec phan tich."""
        cac_cot = self.cau_hinh.danh_sach_cot["cot_thoi_tiet"]
        cac_nguong = self.cau_hinh.nguong
        dieu_kien = ((df_gop[cac_cot["cot_luong_mua"]] >= cac_nguong["luong_mua"]["mua_nhe_toi_da"]) |
                     (df_gop[cac_cot["cot_tam_nhin"]] <= cac_nguong["tam_nhin_xa"]["tam_nhin_toi_thieu"]) |
                     (df_gop[cac_cot["cot_toc_do_gio"]] >= cac_nguong["toc_do_gio"]["gio_nhe_toi_da"]) |
                     (df_gop[cac_cot["cot_tuyet"]] >= cac_nguong["do_day_tuyet"]["tuyet_mong_toi_da"]) |
                     (df_gop[cac_cot["cot_hien tuong"]] == "co hien tuong"))
        kq = df_gop.copy()
        kq["NhanThoiTiet"] = np.where(dieu_kien, "bat loi", "quang rao")
        
        
