from abc import ABC, abstractmethod
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.patches import Patch
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC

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
        BoKiemTraDauVao(cot_bat_buoc, cot_duoc_thieu).kiem_tra_dau_vao(df)

    @abstractmethod
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu tho va tra ve bang du lieu moi."""
        pass

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame, cot_khoa: list[str] | None = None, giu: str = "first") -> pd.DataFrame:
        """Xoa cac ban ghi trung lap."""
        return df.drop_duplicates(subset=cot_khoa, keep=giu)

class BoPhanTich(ABC):
    """Lop tuong trung dung chung cho phan tich du lieu va tra loi mot ve cau hoi phan tich."""
    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        if cau_hinh is None:
            self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC/"cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh

    @property
    @abstractmethod
    def cot_bat_buoc(self) -> list[str]:
        """Danh sach cot can cho viec tra loi cau hoi."""

    @property
    def cot_duoc_thieu(self) -> list[str]:
        """Danh sach cot duoc thieu (khong can) cho viec tra loi cau hoi."""
        ds_cot = []
        for cot in self.cot.values():
            ds_cot.extend(cot if isinstance(cot, list) else [cot])
        return [c for c in ds_cot if c not in set(self.cot_bat_buoc)]

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra 3 ca bien: bang rong, bang thieu mot cot bat buoc, cot toan gia tri thieu."""
        BoKiemTraDauVao(self.cot_bat_buoc, self.cot_duoc_thieu).kiem_tra_dau_vao(df)

    def _co_thuong_vong(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve Series chua True khi co thuong vong, False khi khong co thuong vong."""
        cot = self.cau_hinh.danh_sach_cot["cot_gop"]
        return (df[cot["so_nguoi_bi_thuong"]] > 0) | (df[cot["so_nguoi_tu_vong"]] > 0)

    @abstractmethod
    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich du lieu de tra loi cau hoi."""

class BoVeBieuDo(ABC):
    """Lop ve truu tuong cho ve va luu bieu do."""
    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        if cau_hinh is None:
            self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh
        self.dpi = self.cau_hinh.bieu_do["dpi"]

    @property
    @abstractmethod
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve cac cot ma du lieu dau vao phai co."""

    @property
    def cot_duoc_thieu(self) -> list[str]:
        """Tra ve cac cot khong bat buoc."""
        return []

    @property
    @abstractmethod
    def danh_sach_bieu_do(self) -> dict[str, object]:
        """Tra ve dict ten tep: ham ve bieu do tuong ung."""

    def _tao_khung(self, kich_thuoc: tuple[float, float], tieu_de: str) -> tuple[Figure, Axes]:
        """Tao khung bieu do ngang voi dinh dang dung chung."""
        fig, ax = plt.subplots(figsize=kich_thuoc, layout="constrained")
        ax.set_title(tieu_de)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)
        return fig, ax

    def _luu(self, fig: Figure, duong_dan: Path) -> Path:
        """Luu bieu do vao duong dan roi dong figure."""
        fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        plt.close(fig)
        return duong_dan

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Kiem tra dau vao, ve va luu tat ca bieu do."""
        BoKiemTraDauVao(self.cot_bat_buoc, self.cot_duoc_thieu).kiem_tra_dau_vao(df)
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return [
            self._luu(ham_ve(df), thu_muc / ten)
            for ten, ham_ve in self.danh_sach_bieu_do.items()
        ]