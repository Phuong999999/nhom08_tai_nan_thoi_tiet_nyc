"""Cac lop va ham dung de lam sach du lieu ve tai nan, thoi tiet"""

import pandas as pd
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .lop_co_so import BoLamSachDuLieu, BoKiemTraDauVao

class TaiNan(BoLamSachDuLieu):
    """Lam sach du lieu cho bo du lieu tai nan giao thong"""
    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        super().__init__(cau_hinh)
        self.cot = self.cau_hinh.danh_sach_cot["cot_tai_nan"]
        self.ngay_tai_nan = self.cot["ngay_tai_nan"]
        self.gio_tai_nan = self.cot["gio_tai_nan"]
        self.so_nguoi_bi_thuong = self.cot["so_nguoi_bi_thuong"]
        self.so_nguoi_tu_vong = self.cot["so_nguoi_tu_vong"]
        self.loai_xe = self.cot["loai_xe"]
        self.loai_xe_khong_bat_buoc = list(self.cot["loai_xe_khong_bat_buoc"])
        self.cot_bat_buoc = [v for v in self.cot.values() if isinstance(v, str)]

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien cac buoc de lam sach"""
        self.kiem_tra_dau_vao(df, self.cot_bat_buoc, self.loai_xe_khong_bat_buoc)
        kq = df.copy()
        kq = self._chuan_hoa_thoi_gian(kq)
        kq = self._xoa_ban_ghi_trung(kq)
        kq = self._chuan_hoa_so(kq)
        kq = self._chuan_hoa_chuoi(kq)
        return kq
    
    def _chuan_hoa_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa ngay, gio cho 2 cot date va time"""
        if self.ngay_tai_nan in df.columns:
            ngay = pd.to_datetime(df[self.ngay_tai_nan].astype("string").str.strip(), format="%m/%d/%Y", errors="coerce")
            df[self.ngay_tai_nan] = ngay.dt.strftime("%d/%m/%Y")

        if self.gio_tai_nan in df.columns:
            chuoi_gio = df[self.gio_tai_nan].astype("string").str.strip().str.zfill(5)  #Chuyen gio ve du HH:MM
            gio = chuoi_gio.str[:2]
            hop_le = pd.to_numeric(gio, errors="coerce").between(0, 23)
            df[self.gio_tai_nan] = pd.NA    #xoa cot cu, xem nhu du lieu sau -> cb gan du lieu hop le vao
            df.loc[hop_le, self.gio_tai_nan] = gio[hop_le] + ":00"
        df = df.dropna(subset=[self.ngay_tai_nan, self.gio_tai_nan])
        return df

    def _chuan_hoa_so(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu so va loai cac gia tri am cho cac cot thuong vong."""
        cot_so = [self.so_nguoi_tu_vong, self.so_nguoi_bi_thuong]
        for cot in cot_so:
            if cot in df.columns:
                df[cot] = pd.to_numeric(df[cot], errors="coerce").astype("Int64")
                df.loc[df[cot] < 0, cot] = pd.NA
        return df

    def _chuan_hoa_chuoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa chuoi loai phuong tien (bo khoang trang, chu thuong), chia theo cac nhom"""
        chia_nhom = self.cau_hinh.quy_tac_chuan_hoa["phan_loai_phuong_tien"]["chia_theo_nhom"]
        cot_chuoi = [self.loai_xe, *self.loai_xe_khong_bat_buoc]
        for cot in cot_chuoi:
            if cot in df.columns:
                chuan_hoa = df[cot].astype("string").str.strip().str.lower()
                co_du_lieu = (chuan_hoa.notna()) & (chuan_hoa != "")

                #Cot khong co gia tri thi van NA
                df[cot] = pd.NA
                df.loc[co_du_lieu, cot] = "con lai"
                for nhom, ds_xe in chia_nhom.items():
                    ds_chuan_hoa = [xe.strip().lower() for xe in ds_xe]
                    thuoc_nhom = co_du_lieu & chuan_hoa.isin(ds_chuan_hoa)
                    df.loc[thuoc_nhom, cot] = nhom
        return df

class ThoiTiet(BoLamSachDuLieu):
    """Lam sach du lieu cho bo du lieu thoi tiet"""
    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        super().__init__(cau_hinh)
        self.cot = self.cau_hinh.danh_sach_cot["cot_thoi_tiet"]
        self.ngay = self.cot["ngay"]
        self.gio = "TIME"  #Tao cot rong TIME
        self.luong_mua = self.cot["luong_mua"]
        self.tam_nhin_xa = self.cot["tam_nhin_xa"]
        self.toc_do_gio = self.cot["toc_do_gio"]
        self.hien_tuong = self.cot["hien_tuong"]
        self.trang_thai = "WeatherStatus"
        self.cot_bat_buoc = [v for v in self.cot.values() if isinstance(v, str)]

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien cac buoc de lam sach"""
        self.kiem_tra_dau_vao(df, self.cot_bat_buoc, [])
        kq = df.copy()
        kq = self._chuan_hoa_thoi_gian(kq)
        kq = self._xoa_ban_ghi_trung(kq)
        kq = self._chuan_hoa_so(kq)
        kq = self._chuan_hoa_chuoi(kq, self.hien_tuong)
        kq = self._gop_trung_gio(kq)
        return self._trang_thai_thoi_tiet(kq)

    def _chuan_hoa_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tach cot DATE thanh 2 cot Date, Time"""
        phan = df[self.ngay].astype("string").str.strip().str.split("T", n=1, expand=True)
        ngay = pd.to_datetime(phan[0].astype("string").str.strip(), format="%Y-%m-%d", errors="coerce")
        df[self.ngay] = ngay.dt.strftime("%d/%m/%Y")

        gio = phan[1].str.split(":").str[0].str.zfill(2)  #Chi lay phan gio (bo phan MM:SS), them so 0 vao phia truoc (neu thieu)
        hop_le = pd.to_numeric(gio, errors="coerce").between(0, 23)
        df[self.gio] = pd.NA
        df.loc[hop_le, self.gio] = gio[hop_le] + ":00"       
        return df

    def _chuan_hoa_so(self, df: pd.DataFrame) -> pd.DataFrame:
        """Goi cac ham de ep kieu so va xu li cac gia tri thoi tiet."""
        df = self._chuan_hoa_mua(df, self.luong_mua)
        df = self._chuan_hoa_gio(df, self.toc_do_gio)
        df = self._chuan_hoa_tam_nhin(df, self.tam_nhin_xa)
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

    def _chuan_hoa_chuoi(self, df: pd.DataFrame, cot: str) -> pd.DataFrame:
        """Chuan hoa dieu kien thoi tiet thanh "khong hien tuong" (NaN), con lai la "co hien tuong"""
        if cot in df.columns:
            chuoi = df[cot].astype("string").str.strip()
            k_hien_tuong = chuoi.isna() | (chuoi == "")
            df[cot] = "co hien tuong"
            df.loc[k_hien_tuong, cot] = "khong hien tuong"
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
    
    def _trang_thai_thoi_tiet(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chia thoi tiet thanh 2 loai: bat loi, khong ro va quang rao
        Cac dieu kien:  mua_nhe_toi_da duoi nguong, 
                        tam_nhin_toi_thieu tren nguong, 
                        gio_nhe_toi_da duoi nguong thi coi la anh huong khong dang ke
                        neu thieu mot dieu kien + khong dieu kien nao duoi nguong -> khong ro)"""
        
        nguong_mua = self.cau_hinh.nguong["luong_mua"]["mua_nhe_toi_da"]
        nguong_tam_nhin = self.cau_hinh.nguong["tam_nhin_xa"]["tam_nhin_toi_thieu"]
        nguong_gio = self.cau_hinh.nguong["toc_do_gio"]["gio_nhe_toi_da"]
        nhan_bat_loi = self.cau_hinh.nguong["trang_thai_thoi_tiet"]["nhan_bat_loi"]
        nhan_quang_rao = self.cau_hinh.nguong["trang_thai_thoi_tiet"]["nhan_quang_rao"]
        nhan_khong_ro = self.cau_hinh.nguong["trang_thai_thoi_tiet"]["nhan_khong_ro"]

        # Mac dinh la quang rao
        df[self.trang_thai] = nhan_quang_rao

        #Kiem tra thieu dieu kien
        thieu_dieu_kien = (df[self.luong_mua].isna()| df[self.tam_nhin_xa].isna()| df[self.toc_do_gio].isna()| df[self.hien_tuong].isna())
        
        #Kiem tra cac dieu kien
        mua_bat_loi = (df[self.luong_mua] > nguong_mua).fillna(False)
        tam_nhin_bat_loi = (df[self.tam_nhin_xa] < nguong_tam_nhin).fillna(False)
        gio_bat_loi = (df[self.toc_do_gio] > nguong_gio).fillna(False)
        hien_tuong_bat_loi = (df[self.hien_tuong] == "co hien tuong").fillna(False)
        dieu_kien_bat_loi = mua_bat_loi | tam_nhin_bat_loi | gio_bat_loi | hien_tuong_bat_loi

        df.loc[thieu_dieu_kien & ~dieu_kien_bat_loi, self.trang_thai] = nhan_khong_ro
        df.loc[dieu_kien_bat_loi, self.trang_thai] = nhan_bat_loi
        return df

    def _chon_theo_dieu_kien(self, *, dong_cu: dict, dong_moi: dict) -> dict:
        """Chon dong thoi tiet de giu lai theo thu tu uu tien cua dieu kien. (Danh cho gop trung gio)"""
        gop = dict(dong_cu)
        #Dieu_kien: (ten_cot, chon_lon_hon)
        dieu_kien = [
            (self.luong_mua, True),       #1. Chon luong mua chon nhieu hon
            (self.tam_nhin_xa, False),    #2. Chon tam nhin it hon
            (self.toc_do_gio, True)       #3. Chon gio lon hon
        ]
        for cot, dk in dieu_kien:
            kq = self._so_sanh(gia_tri_cu=dong_cu.get(cot), gia_tri_moi=dong_moi.get(cot), chon_lon_hon=dk)
            if kq == 1:
                gop[cot] = dong_moi.get(cot)
        #4. Chon co hien tuong
        ht_cu = gop.get(self.hien_tuong)
        ht_moi = dong_moi.get(self.hien_tuong)
        if ht_moi == "co hien tuong" or pd.isna(ht_cu):
            gop[self.hien_tuong] = ht_moi  
        return gop

    def _gop_trung_gio(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gop trung ngay, gio, so sanh theo dieu kien da quy dinh de chon giu lai 1 dong."""
        ket_qua: dict[tuple, dict] = {}
        for dong in df.to_dict("records"):
            ngay = dong.get(self.ngay)
            gio = dong.get(self.gio)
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
    cot_tai_nan = cau_hinh.danh_sach_cot["cot_tai_nan"]
    if cot_tai_nan["ngay_tai_nan"] in df.columns and cot_tai_nan["gio_tai_nan"] in df.columns:
        return TaiNan(cau_hinh)
    return ThoiTiet(cau_hinh)

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Goi lam sach chung."""
    return _chon_bo_lam_sach(df).xu_ly(df)

class ThongKe:
    """Tinh thong ke truoc va sau khi lam sach."""
    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        if cau_hinh is None:
            self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh
        self.cot = self.cau_hinh.danh_sach_cot

    def _kiem_tra_dau_vao(self, df: pd.DataFrame, cot_bat_buoc: list[str], cot_duoc_thieu: list[str] | None = None) -> None:
        """Kiem tra bang du lieu va danh sach cot dau vao."""
        BoKiemTraDauVao(cot_bat_buoc, cot_duoc_thieu).kiem_tra_dau_vao(df)

    def _chon_nhom_cot(self, df: pd.DataFrame)-> tuple[list[str], list[str]]:
        tai_nan = self.cot["cot_tai_nan"]["ngay_tai_nan"] in df.columns
        thoi_tiet = self.cot["cot_thoi_tiet"]["luong_mua"] in df.columns
        if thoi_tiet and tai_nan:
            khoa = "cot_gop"
        elif tai_nan:
            khoa = "cot_tai_nan"
        else:
            khoa = "cot_thoi_tiet"

        if khoa not in self.cot:
            raise KeyError(f"Thieu nhom cot {khoa} trong {self.cau_hinh!r}")
        nhom = self.cot[khoa]
        cot_bat_buoc = [v for v in nhom.values() if isinstance(v, str)]
        cot_duoc_thieu = list(nhom.get("loai_xe_khong_bat_buoc", []))
        return cot_bat_buoc, cot_duoc_thieu
    
    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        cot_bat_buoc, cot_duoc_thieu = self._chon_nhom_cot(df)
        self._kiem_tra_dau_vao(df, cot_bat_buoc, cot_duoc_thieu)
        return df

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
                thay_doi = o_truoc.astype("object").notna() & o_sau.astype("object").notna() & (o_truoc.astype("object") != o_sau.astype("object"))
                danh_muc_chuan_hoa += int(thay_doi.sum())
        return danh_muc_chuan_hoa

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Goi thong ke lam sach chung."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    return ThongKe(cau_hinh).tinh_thong_ke(truoc, sau)
