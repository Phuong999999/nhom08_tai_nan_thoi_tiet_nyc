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

    def kiem_tra_dau_vao(self, df: pd.DataFrame, cot_bat_buoc: list[str]) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu"""
        if df is None or df.empty:
            raise DuLieuRong("Bang du lieu rong.")

        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if cot_thieu:
            raise ThieuCotBatBuoc(f"Bang thieu cot bat buoc: {cot_thieu}")

        cot_toan_thieu = [c for c in cot_bat_buoc if df[c].isna().all()]
        if cot_toan_thieu:
            raise CotToanGiaTriThieu(f"Bang co cot bat buoc chua toan gia tri thieu: {cot_toan_thieu}")

    @abstractmethod
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu tho va tra ve bang du lieu moi."""
        pass

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame, cot_khoa: list[str] | None = None, giu: str = "first") -> pd.DataFrame:
        """Xoa cac ban ghi trung lap."""
        return df.drop_duplicates(subset=cot_khoa, keep=giu)

    @staticmethod
    def _dem_gia_tri_thieu(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        """Dem gia tri thieu cua bo du lieu sau khi lam sach"""
        thieu_truoc = int(truoc.isna().sum().sum())
        thieu_sau = int(sau.isna().sum().sum())
        return max(0, thieu_truoc - thieu_sau)

    @staticmethod
    def _dem_ban_ghi_trung(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        """Dem ban ghi trung cua bo du lieu sau khi lam sach"""
        trung_truoc = int(truoc.duplicated().sum())
        trung_sau = int(sau.duplicated().sum())
        return max(0,trung_truoc - trung_sau)

    @staticmethod
    def _dem_so_kieu_sai(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        ## chinh sua sau dua vao quy tac lam sach
        ## o day tinh kieu sai la kieu so o bang sau lam sach, khong phai kieu so o bang truoc lam sach
        """Dem so kieu sai cua bo du lieu sau khi lam sach"""
        so_kieu_sai = 0
        cot_chung = truoc.columns.intersection(sau.columns)
        for cot in cot_chung:
            c_truoc = truoc[cot]
            c_sau = sau[cot]
            if pd.api.types.is_numeric_dtype(c_sau) and not pd.api.types.is_numeric_dtype(c_truoc):
                ep_kieu_so = pd.to_numeric(c_truoc, errors="coerce")
                so_kieu_sai += int((pd.notna(c_truoc) & pd.isna(ep_kieu_so)).sum())
        return so_kieu_sai
    
    @staticmethod
    def _dem_danh_muc_chuan_hoa(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        """Dem danh muc chuan hoa cua bo du lieu sau khi lam sach"""
        danh_muc_chuan_hoa = 0
        cot_chung = truoc.columns.intersection(sau.columns)
        dong_chung = truoc.index.intersection(sau.index)
        for cot in cot_chung:
            for dong in dong_chung:
                o_truoc = truoc.loc[dong, cot]
                o_sau = sau.loc[dong, cot]
                if pd.notna(o_truoc) and pd.notna(o_sau):
                    if o_truoc != o_sau: ## chinh sua neu khac quy tac lam sach
                        danh_muc_chuan_hoa += 1
        return danh_muc_chuan_hoa

    def tinh_thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tra ve dict ten chi so thong ke (gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa) -> so luong cua bo du lieu sau lam sach"""
        return {"gia_tri_thieu": self._dem_gia_tri_thieu(truoc, sau),
                "ban_ghi_trung": self._dem_ban_ghi_trung(truoc, sau),
                "kieu_sai": self._dem_so_kieu_sai(truoc, sau),
                "danh_muc_chuan_hoa": self._dem_danh_muc_chuan_hoa(truoc, sau)}
