"""Cac lop va ham dung de lam sach du lieu ve tai nan, thoi tiet"""

from pathlib import Path
import pandas as pd
from pandas import DataFrame
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .lop_co_so import BoLamSachDuLieu, BoKiemTraDauVao

class TaiNan(BoLamSachDuLieu):
    """Lam sach du lieu cho bo du lieu tai nan giao thong"""
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien cac buoc de lam sach"""
        cot_bat_buoc = self.cau_hinh.danh_sach_cot.get("cot_tai_nan", [])
        cot_duoc_thieu = ["VEHICLE TYPE CODE 2", "VEHICLE TYPE CODE 3", "VEHICLE TYPE CODE 4", "VEHICLE TYPE CODE 5"]
        BoKiemTraDauVao(cot_bat_buoc, cot_duoc_thieu).kiem_tra_dau_vao(df)
        kq = df.copy()
        kq = self._chuan_hoa_thoi_gian(kq)
        kq = self._xoa_ban_ghi_trung(kq)
        kq = self._chuan_hoa_so(kq)
        kq = self._chuan_hoa_chuoi(kq)
        return kq
    
    def _chuan_hoa_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa ngay, gio cho 2 cot date va time"""
        if "CRASH DATE" in df.columns:
            ngay = pd.to_datetime(df["CRASH DATE"].astype("string").str.strip(), format="%m/%d/%Y", errors="coerce")
            df["CRASH DATE"] = ngay.dt.strftime("%d/%m/%Y")

        if "CRASH TIME" in df.columns:
            chuoi_gio = df["CRASH TIME"].astype("string").str.strip().str.zfill(5)  #Chuyen gio ve du HH:MM
            gio = chuoi_gio.str[:2]
            hop_le = pd.to_numeric(gio, errors="coerce").between(0, 23)
            df["CRASH TIME"] = pd.NA    #xoa cot cu, xem nhu du lieu sau -> cb gan du lieu hop le vao
            df.loc[hop_le, "CRASH TIME"] = gio[hop_le] + ":00"
        df = df.dropna(subset=["CRASH DATE", "CRASH TIME"])
        return df

    def _chuan_hoa_so(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu so va loai cac gia tri am cho cac cot thuong vong."""
        cot_so = ["NUMBER OF PERSONS INJURED", "NUMBER OF PERSONS KILLED"]
        for cot in cot_so:
            if cot in df.columns:
                df[cot] = pd.to_numeric(df[cot], errors="coerce").astype("Int64")
                df.loc[df[cot] < 0, cot] = pd.NA
        return df

    def _chuan_hoa_chuoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa chuoi loai phuong tien (bo khoang trang, chu thuong)"""
        for i in range(1, 6):
            cot = f"VEHICLE TYPE CODE {i}"
            if cot in df.columns:
                df[cot] = df[cot].astype("string").str.strip().str.lower()
        return df

class ThoiTiet(BoLamSachDuLieu):
    """Lam sach du lieu cho bo du lieu thoi tiet"""
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien cac buoc de lam sach"""
        cot_bat_buoc = self.cau_hinh.danh_sach_cot.get("cot_thoi_tiet", [])
        cot_duoc_thieu = ["DailySnowDepth"]
        self.kiem_tra_dau_vao(df, cot_bat_buoc, cot_duoc_thieu)
        kq = df.copy()
        kq = self._chuan_hoa_thoi_gian(kq)
        kq = self._xoa_ban_ghi_trung(kq)
        kq = self._chuan_hoa_so(kq)
        kq = self._chuan_hoa_chuoi(kq, "HourlyPresentWeatherType")
        kq = self._so_nguong(kq)
        return self._gop_trung_gio(kq)

    def _chuan_hoa_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tach cot DATE thanh 2 cot Date, Time"""
        phan = df["DATE"].astype("string").str.strip().str.split("T", n=1, expand=True)
        ngay = pd.to_datetime(phan[0].astype("string").str.strip(), format="%Y-%m-%d", errors="coerce")
        df["DATE"] = ngay.dt.strftime("%d/%m/%Y")

        gio = phan[1].str.split(":").str[0].str.zfill(2)  #Chi lay phan gio (bo phan MM:SS), them so 0 vao phia truoc (neu thieu)
        hop_le = pd.to_numeric(gio, errors="coerce").between(0, 23)
        df["TIME"] = pd.NA  #Tao cot rong TIME
        df.loc[hop_le, "TIME"] = gio[hop_le] + ":00"       
        return df

    def _chuan_hoa_so(self, df: pd.DataFrame) -> pd.DataFrame:
        """Goi cac ham de ep kieu so va xu li cac gia tri thoi tiet."""
        df = self._chuan_hoa_mua(df, "HourlyPrecipitation")
        df = self._chuan_hoa_gio(df, "HourlyVisibility")
        df = self._chuan_hoa_tam_nhin(df, "HourlyWindSpeed")
        df = self._chuan_hoa_tuyet(df, "DailySnowDepth")
        return df

    def _chuan_hoa_mua(self, df: pd.DataFrame, cot: str) -> pd.DataFrame:
        """Ep thanh kieu so, chuyen doi 'T' - Trace -> 0.0, duoi nguong -> 0.0, < 0 -> NA""" 
        if cot in df.columns:
            mua = df[cot].astype("string").str.strip().str.upper().replace("T", "0.0")
            luong_mua = pd.to_numeric(mua, errors="coerce")
            luong_mua.loc[luong_mua < 0] = pd.NA
            df[cot] = luong_mua
        return df
    
    def _chuan_hoa_tam_nhin(self, df: pd.DataFrame, cot: str) -> pd.DataFrame:
        """Ep thanh kieu so, chuyen doi bo ki tu 'V' sau so, duoi nguong -> 0.0, < 0 -> NA"""
        if cot in df.columns:
            tam_nhin = df[cot].astype("string").str.strip().str.upper().str.replace("V", "") 
            gia_tri_tam_nhin = pd.to_numeric(tam_nhin, errors="coerce")
            gia_tri_tam_nhin.loc[gia_tri_tam_nhin < 0] = pd.NA
            df[cot] = gia_tri_tam_nhin
        return df

    def _chuan_hoa_gio(self, df: pd.DataFrame, cot: str) -> pd.DataFrame:
        """Ep thanh kieu so, duoi nguong -> 0.0, < 0 -> NA"""
        if cot in df.columns:
            gio = df[cot].astype("string").str.strip().str.upper()
            toc_do_gio = pd.to_numeric(gio, errors="coerce")
            toc_do_gio.loc[toc_do_gio < 0] = pd.NA
            df[cot] = toc_do_gio
        return df

    def _chuan_hoa_tuyet(self, df: pd.DataFrame, cot: str) -> pd.DataFrame:
        """Ep thanh kieu so, chuyen doi 'T' - Trace -> 0.0, duoi nguong -> 0.0, < 0 -> NA"""
        if cot in df.columns:
            tuyet = df[cot].astype("string").str.strip().str.upper().replace("T", "0.0")
            do_day_tuyet = pd.to_numeric(tuyet, errors="coerce")
            do_day_tuyet.loc[do_day_tuyet < 0] = pd.NA
            df[cot] = do_day_tuyet
        return df

    def _chuan_hoa_chuoi(self, df: pd.DataFrame, cot: str) -> pd.DataFrame:
        """Chuan hoa dieu kien thoi tiet thanh "quang rao" (NaN), con lai la "bat loi"""
        if cot in df.columns:
            chuoi = df[cot].astype("string").str.strip()
            quang_rao = chuoi.isna() | (chuoi == "")
            df[cot] = "bat loi"
            df.loc[quang_rao, cot] = "quang rao"
        return df

    def _so_sanh(self, *, gia_tri_cu: float | None, gia_tri_moi: float | None, chon_lon_hon: bool) -> int:
        """Tra ve 1 neu dong moi co dieu kien thoi tiet xau hon, -1 neu dong cu xau hon, 0 neu bang nhau."""
        if pd.isna(gia_tri_cu) and pd.isna(gia_tri_moi):
            return 0
        if pd.isna(gia_tri_cu):
            return 1
        if pd.isna(gia_tri_moi):
            return -1
        if gia_tri_cu == gia_tri_moi:
            return 0
        if chon_lon_hon == (gia_tri_moi > gia_tri_cu):
            return 1
        return -1

    def _chon_theo_dieu_kien(self, *, dong_cu: dict, dong_moi: dict) -> dict:
        """Chon dong thoi tiet de giu lai theo thu tu uu tien cua dieu kien."""
        #Dieu_kien: (ten_cot, chon_lon_hon)
        dieu_kien = [
            ("HourlyPrecipitation", True),  #1. Chon luong mua chon nhieu hon
            ("HourlyVisibility", False),    #2. Chon tam nhin it hon
            ("DailySnowDepth", True),       #3. Chon tuyet nhieu hon
            ("HourlyWindSpeed", True)       #4. Chon gio lon hon
        ]
        for cot, dk in dieu_kien:
            kq = self._so_sanh(gia_tri_cu=dong_cu.get(cot), gia_tri_moi=dong_moi.get(cot), chon_lon_hon=dk)
            if kq == 1:
                return dong_moi
            if kq == -1:
                return dong_cu
        #5. Chon co hien tuong
        if dong_moi.get("HourlyPresentWeatherType") == "bat loi":
            return dong_moi
        return dong_cu

    def _so_nguong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Cac gia tri thoi tiet duoi nguong thi khong anh huong -> 0.0"""
        nguong = self.cau_hinh.nguong
        #Dieu_kien: (ten_cot, gia_tri, chon_lon_hon)
        dieu_kien = [
            ("HourlyPrecipitation", nguong["luong_mua"]["mua_nhe_toi_da"], True),
            ("HourlyVisibility", nguong["tam_nhin_xa"]["tam_nhin_toi_thieu"], False),
            ("HourlyWindSpeed", nguong["toc_do_gio"]["gio_nhe_toi_da"], True),
            ("DailySnowDepth", nguong["do_day_tuyet"]["tuyet_mong_toi_da"], True)
        ]
        for cot, gia_tri, chon_lon_hon in dieu_kien:
            if chon_lon_hon:
                khong_dang_ke = df[cot] <= gia_tri
            else:
                khong_dang_ke = df[cot] >= gia_tri
            df.loc[khong_dang_ke, cot] = 0.0
        return df
    
    def _gop_trung_gio(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gop trung ngay, gio, so sanh theo dieu kien da quy dinh de chon giu lai 1 dong."""
        ket_qua: dict[tuple, dict] = {}
        for dong in df.to_dict("records"):
            ngay = dong.get("DATE")
            gio = dong.get("TIME")
            if pd.isna(ngay) or pd.isna(gio):
                continue
            khoa = (ngay, gio)
            if khoa not in ket_qua:
                ket_qua[khoa] = dong
            else:
                ket_qua[khoa] = self._chon_theo_dieu_kien(dong_cu=ket_qua[khoa], dong_moi=dong)
        return pd.DataFrame(list(ket_qua.values()), columns=df.columns)

def _chon_bo_lam_sach(df: pd.DataFrame) -> BoLamSachDuLieu:
    """Chon bo lam sach cho du lieu dua vao ten cot"""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    if "CRASH DATE" in df.columns and "CRASH TIME" in df.columns:
        return TaiNan(cau_hinh)
    return ThoiTiet(cau_hinh)

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Goi lam sach chung."""
    return _chon_bo_lam_sach(df).xu_ly(df)

class ThongKe(BoLamSachDuLieu):
    """Tinh thong ke truoc va sau khi lam sach."""
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        cot_bat_buoc, cot_duoc_thieu = self._chon_cot(df)
        self.kiem_tra_dau_vao(df, cot_bat_buoc, cot_duoc_thieu)
        return df

    def _chon_cot(self, df: pd.DataFrame) -> tuple[list[str], list[str]]:
        """Chon list cot bat buoc phu hop voi bo du lieu"""
        if "CRASH DATE" in df.columns and "CRASH TIME" in df.columns:
            cot_bat_buoc = list(self.cau_hinh.danh_sach_cot.get("cot_tai_nan", []))
            cot_duoc_thieu = ["VEHICLE TYPE CODE 2", "VEHICLE TYPE CODE 3", "VEHICLE TYPE CODE 4", "VEHICLE TYPE CODE 5"]
            return cot_bat_buoc, cot_duoc_thieu
        cot_duoc_thieu = ["DailySnowDepth"]
        cot_bat_buoc = list(self.cau_hinh.danh_sach_cot.get("cot_thoi_tiet", [])) 
        #dung list de sau co the them bot ma khong anh huong du lieu goc (sao chep nong)
        return cot_bat_buoc, cot_duoc_thieu

    def tinh_thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tra ve dict ten chi so thong ke (gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa) -> so luong cua bo du lieu sau lam sach."""
        self.xu_ly(truoc)
        self.xu_ly(sau)
        return {"gia_tri_thieu": self._dem_gia_tri_thieu(truoc, sau),
                "ban_ghi_trung": self._dem_ban_ghi_trung(truoc, sau),
                "kieu_sai": self._dem_so_kieu_sai(truoc, sau),
                "danh_muc_chuan_hoa": self._dem_danh_muc_chuan_hoa(truoc, sau)}

    @staticmethod
    def _dem_gia_tri_thieu(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        """Dem gia tri thieu cua bo du lieu sau khi lam sach."""
        thieu_truoc = int(truoc.isna().sum().sum())
        thieu_sau = int(sau.isna().sum().sum())
        return max(0, thieu_truoc - thieu_sau)

    @staticmethod
    def _dem_ban_ghi_trung(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        """Dem ban ghi trung cua bo du lieu sau khi lam sach."""
        trung_truoc = int(truoc.duplicated().sum())
        trung_sau = int(sau.duplicated().sum())
        return max(0,trung_truoc - trung_sau)

    @staticmethod
    def _dem_so_kieu_sai(truoc: pd.DataFrame, sau: pd.DataFrame) -> int:
        ## chinh sua sau dua vao quy tac lam sach
        ## o day tinh kieu sai la kieu so o bang sau lam sach, khong phai kieu so o bang truoc lam sach
        """Dem so kieu sai cua bo du lieu sau khi lam sach."""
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
        """Dem danh muc chuan hoa cua bo du lieu sau khi lam sach."""
        danh_muc_chuan_hoa = 0
        cot_chung = truoc.columns.intersection(sau.columns)
        dong_chung = truoc.index.intersection(sau.index)
        for cot in cot_chung:
            o_truoc = truoc.loc[dong_chung, cot]
            o_sau = sau.loc[dong_chung, cot]
            if str(o_sau.dtype) in ("object", "string", "str", "category"):
                thay_doi = o_truoc.notna() & o_sau.notna() & (o_truoc != o_sau)
                danh_muc_chuan_hoa += int(thay_doi.sum())
        return danh_muc_chuan_hoa

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Goi thong ke lam sach chung."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    return ThongKe(cau_hinh).tinh_thong_ke(truoc, sau)
