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

    def _xoa_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        pass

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

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tinh va tra ve dict ten chi so thong ke (gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa) -> so luong cua bo du lieu sau lam sach"""
    bo_lam_sach = BoLamSachDuLieu()
    return bo_lam_sach.tinh_thong_ke(truoc, sau) ##truoc, sau: bang ten bang du lieu thuc te