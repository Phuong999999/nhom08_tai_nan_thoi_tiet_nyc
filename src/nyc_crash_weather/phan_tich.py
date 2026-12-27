import logging
import pandas as pd
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .lop_co_so import BoPhanTich, BoKiemTraDauVao, DuLieuRongError

logger = logging.getLogger(__name__)


def gop_du_lieu(df_tai_nan: pd.DataFrame, df_thoi_tiet: pd.DataFrame) -> pd.DataFrame:
    """Gop hai bang du lieu theo khoa chung va loc bo cac cot khong can dung."""
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    nam_loc = cau_hinh.loc_du_lieu["nam_loc"]
    ds_cot_tn_ch = cau_hinh.danh_sach_cot["cot_tai_nan"]
    ds_cot_tt_ch = cau_hinh.danh_sach_cot["cot_thoi_tiet"]

    ds_cot_tn = [v for v in ds_cot_tn_ch.values() if isinstance(v, str)] + list(
        ds_cot_tn_ch.get("loai_xe_khong_bat_buoc", [])
    )
    ds_cot_tt = [v for v in ds_cot_tt_ch.values() if isinstance(v, str)]

    cot_tn = [c for c in ds_cot_tn if c in df_tai_nan.columns]
    cot_tt = [c for c in ds_cot_tt if c in df_thoi_tiet.columns]

    cot_ngay_tn = ds_cot_tn_ch["ngay_tai_nan"]
    cot_gio_tn = ds_cot_tn_ch["gio_tai_nan"]
    cot_ngay_tt = ds_cot_tt_ch["ngay"]
    cot_gio_tt = ds_cot_tt_ch.get("gio", "TIME")
    cot_tttt_tt = ds_cot_tt_ch.get("trang_thai_thoi_tiet", "WeatherStatus")

    if cot_gio_tt in df_thoi_tiet.columns and cot_gio_tt not in cot_tt:
        cot_tt.append(cot_gio_tt)
    if cot_tttt_tt in df_thoi_tiet.columns and cot_tttt_tt not in cot_tt:
        cot_tt.append(cot_tttt_tt)

    tn = df_tai_nan[cot_tn].copy()
    tt = df_thoi_tiet[cot_tt].copy()
    if nam_loc is not None:
        tn = tn[tn[cot_ngay_tn].astype("string").str.endswith(f"/{nam_loc}")].copy()
        tt = tt[tt[cot_ngay_tt].astype("string").str.endswith(f"/{nam_loc}")].copy()
    truoc = len(tn)
    ket_qua = tn.merge(
        tt,
        left_on=[cot_ngay_tn, cot_gio_tn],
        right_on=[cot_ngay_tt, cot_gio_tt],
        how="left",
        validate="many_to_one",
    ).drop(columns=[cot_ngay_tt, cot_gio_tt])
    logger.info(f"Gop tai nan va thoi tiet trong nam {nam_loc}: {truoc} -> {len(ket_qua)} dong.")
    nhan_khong_ro = cau_hinh.nguong["trang_thai_thoi_tiet"]["nhan_khong_ro"]
    ket_qua[cot_tttt_tt] = ket_qua[cot_tttt_tt].fillna(nhan_khong_ro)
    return ket_qua


class PhanTichThuongVong(BoPhanTich):
    """Lop con phan tich cho ve mot: ty le thuong vong thay doi giua thoi tiet bat loi va quang rao."""

    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        super().__init__(cau_hinh)
        self.cot = self.cau_hinh.danh_sach_cot["cot_gop"]
        self.bi_thuong = self.cot["so_nguoi_bi_thuong"]
        self.tu_vong = self.cot["so_nguoi_tu_vong"]
        self.trang_thai = self.cot["trang_thai_thoi_tiet"]
        self.nguong = self.cau_hinh.nguong["trang_thai_thoi_tiet"]

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve cot bat buoc cho ve mot cau hoi phan tich."""
        return [self.bi_thuong, self.tu_vong, self.trang_thai]

    def _ty_le_nhom(self, df: pd.DataFrame, nhan: str) -> float:
        """Tinh ty le vu co thuong vong trong mot nhom thoi tiet."""
        thuoc_nhom = df[self.trang_thai] == nhan
        tong_so_vu = int(thuoc_nhom.sum())
        if tong_so_vu == 0:
            raise DuLieuRongError(f"Khong co vu va cham nao trong thoi tiet {nhan}.")
        co_tv = self._co_thuong_vong(df)
        so_vu_co_tv = int((co_tv & thuoc_nhom).sum())
        return round((so_vu_co_tv / tong_so_vu) * 100, 2)

    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich du lieu de tra loi ve mot cau hoi phan tich."""
        self.kiem_tra_dau_vao(df)
        ty_le_bat_loi = self._ty_le_nhom(df, self.nguong["nhan_bat_loi"])
        ty_le_quang_rao = self._ty_le_nhom(df, self.nguong["nhan_quang_rao"])
        return {
            "ty_le_thuong_vong_bat_loi": ty_le_bat_loi,
            "ty_le_thuong_vong_quang_rao": ty_le_quang_rao,
            "chenh_lech_ty_le": round(ty_le_bat_loi - ty_le_quang_rao, 2),
        }


class PhanTichPhuongTien(BoPhanTich):
    """Lop con phan tich cho ve hai: nhom phuong tien co ty trong gay thuong vong cao nhat trong thoi tiet bat loi."""

    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        super().__init__(cau_hinh)
        self.cot = self.cau_hinh.danh_sach_cot["cot_gop"]
        self.bi_thuong = self.cot["so_nguoi_bi_thuong"]
        self.tu_vong = self.cot["so_nguoi_tu_vong"]
        self.trang_thai = self.cot["trang_thai_thoi_tiet"]
        self.phuong_tien = [self.cot["loai_xe"], *self.cot["loai_xe_khong_bat_buoc"]]
        self.nguong = self.cau_hinh.nguong["trang_thai_thoi_tiet"]

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve cot bat buoc cho ve mot cau hoi phan tich."""
        return [self.bi_thuong, self.tu_vong, self.trang_thai, self.phuong_tien[0]]

    @staticmethod
    def _lay_gia_tri(cap: tuple[str, float]) -> float:
        """Lay gia tri dung sau cua cap tuple."""
        return cap[1]

    def _dem_tong_luot_nhom_pt(self, df: pd.DataFrame, nhan: str) -> pd.Series:
        """Dem tong so luot phuong tien theo nhom."""
        cac_dong = df[df[self.trang_thai] == nhan]
        return cac_dong[self.phuong_tien].melt()["value"].dropna().value_counts()

    def _dem_luot_nhom_phuong_tien(self, df: pd.DataFrame, nhan: str) -> pd.Series:
        """Dem so luot cac nhom phuong tien theo nhan trang thai thoi tiet."""
        cac_dong = df[(df[self.trang_thai] == nhan) & self._co_thuong_vong(df)]
        return cac_dong[self.phuong_tien].melt()["value"].dropna().value_counts()

    def phan_tich(self, df: pd.DataFrame) -> dict[str, object]:
        """Phan tich du lieu de tra loi ve hai cau hoi phan tich."""
        self.kiem_tra_dau_vao(df)
        nhan = self.cau_hinh.nguong["trang_thai_thoi_tiet"]
        dem_bat_loi = self._dem_luot_nhom_phuong_tien(df, nhan["nhan_bat_loi"])
        dem_quang_rao = self._dem_luot_nhom_phuong_tien(df, nhan["nhan_quang_rao"])
        tong_bat_loi = self._dem_tong_luot_nhom_pt(df, nhan["nhan_bat_loi"])
        tong_quang_rao = self._dem_tong_luot_nhom_pt(df, nhan["nhan_quang_rao"])
        if tong_bat_loi.empty:
            raise DuLieuRongError("Khong co vu va cham co thuong vong nao trong thoi tiet bat loi.")
        if tong_quang_rao.empty:
            raise DuLieuRongError("Khong co vu va cham co thuong vong nao trong thoi tiet quang rao.")
        dem_bat_loi = dem_bat_loi.reindex(tong_bat_loi.index).fillna(0)
        dem_quang_rao = dem_quang_rao.reindex(tong_quang_rao.index).fillna(0)
        ty_le_bat_loi = (dem_bat_loi / tong_bat_loi) * 100
        ty_le_quang_rao = (dem_quang_rao / tong_quang_rao) * 100
        chenh = ty_le_bat_loi - ty_le_quang_rao
        nhom_lon_nhat, chenh_lech_lon_nhat = max(chenh.items(), key=self._lay_gia_tri)
        return {
            "nhom_phuong_tien_cao_nhat": nhom_lon_nhat,
            "chenh_lech_giua_bat_loi_va_quang_rao_cao_nhat": round(chenh_lech_lon_nhat, 2),
        }


class BoTraLoi:
    """Chay cac bo phan tich va gop ket qua ve mot dict."""

    def __init__(self, cac_bo: list[BoPhanTich]) -> None:
        self.cac_bo = cac_bo

    def __iter__(self):
        """Duyet qua cac bo phan tich."""
        return iter(self.cac_bo)

    def tra_loi(self, df: pd.DataFrame) -> dict[str, object]:
        """Gop cau tra loi thanh mot dict."""
        return {khoa: gia_tri for bo in self for khoa, gia_tri in bo.phan_tich(df).items()}


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich."""
    return BoTraLoi([PhanTichThuongVong(), PhanTichPhuongTien()]).tra_loi(df)


class BoTongHop:
    """Tong hop du lieu theo cot chi dinh."""

    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        if cau_hinh is None:
            self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh
        self.cot = self.cau_hinh.danh_sach_cot["cot_gop"]
        self.bi_thuong = self.cot["so_nguoi_bi_thuong"]
        self.tu_vong = self.cot["so_nguoi_tu_vong"]
        self.mua = self.cot["luong_mua"]
        self.tam_nhin = self.cot["tam_nhin_xa"]
        self.gio = self.cot["toc_do_gio"]
        self.hien_tuong = self.cot["hien_tuong"]
        self.trang_thai = self.cot["trang_thai_thoi_tiet"]
        self.phuong_tien = [self.cot["loai_xe"], *self.cot["loai_xe_khong_bat_buoc"]]
        self.nguong = self.cau_hinh.nguong
        self.nguong_mua = self.nguong["luong_mua"]["mua_nhe_toi_da"]
        self.nguong_tam_nhin = self.nguong["tam_nhin_xa"]["tam_nhin_toi_thieu"]
        self.nguong_gio = self.nguong["toc_do_gio"]["gio_nhe_toi_da"]
        self.nhan_ht = self.nguong["hien_tuong_thoi_tiet"]
        self.nhan_tt = self.nguong["trang_thai_thoi_tiet"]

    def _kiem_tra_dau_vao(self, df: pd.DataFrame, theo: list[str]) -> None:
        """Kiem tra bang du lieu va danh sach cot dau vao."""
        BoKiemTraDauVao(theo, self.cot["loai_xe_khong_bat_buoc"]).kiem_tra_dau_vao(df)

    def _danh_dau_thuong_vong(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve Series chua True khi co thuong vong, False khi khong co thuong vong."""
        return (df[self.cot["so_nguoi_bi_thuong"]] > 0) | (df[self.cot["so_nguoi_tu_vong"]] > 0)

    @staticmethod
    def _tinh_ty_le(tu: pd.Series, mau: pd.Series) -> pd.Series:
        """Tinh ty le voi tu va mau la 2 Series."""
        mau = mau.replace(0, float("nan"))
        return ((tu / mau) * 100).round(2)

    def _xu_ly_phuong_tien(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Chuyen cac cot phuong tien thanh 1 cot duy nhat de dem so luot phuong tien."""
        cot_pt_chon = [c for c in theo if c in df.columns and c in self.phuong_tien]
        cot_pt_bo = [c for c in self.phuong_tien if c in df.columns and c not in cot_pt_chon]
        df_bo = df.drop(columns=cot_pt_bo)
        id_vars = [c for c in df_bo.columns if c not in cot_pt_chon]
        df_dai = (
            df_bo.melt(
                id_vars=id_vars,
                value_vars=cot_pt_chon,
                var_name="cac_nhom_pt",
                value_name="nhom_phuong_tien",
            )
            .dropna(subset=["nhom_phuong_tien"])
            .reset_index(drop=True)
        )
        return df_dai

    def _danh_dau_vuot_nguong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tra ve Series chua dieu kien thoi tiet cua moi dong voi thu tu uu tien: Mua > Tam nhin > Gio > Hien tuong dac biet."""
        vuot_mua = (df[self.mua] >= self.nguong_mua).fillna(False)
        vuot_tam_nhin = (df[self.tam_nhin] <= self.nguong_tam_nhin).fillna(False)
        vuot_gio = (df[self.gio] >= self.nguong_gio).fillna(False)
        co_hien_tuong = (df[self.hien_tuong] == self.nhan_ht["nhan_co_hien_tuong"]).fillna(False)
        kq = df.copy()
        kq["dieu_kien_thoi_tiet"] = "khong ro"
        kq.loc[df[self.trang_thai] == self.nhan_tt["nhan_quang_rao"], "dieu_kien_thoi_tiet"] = (
            "quang rao"
        )
        kq.loc[co_hien_tuong, "dieu_kien_thoi_tiet"] = "co hien tuong"
        kq.loc[vuot_gio, "dieu_kien_thoi_tiet"] = "gio"
        kq.loc[vuot_tam_nhin, "dieu_kien_thoi_tiet"] = "tam nhin"
        kq.loc[vuot_mua, "dieu_kien_thoi_tiet"] = "mua"
        return kq

    def _bang_mac_dinh(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop bang mac dinh neu theo khong phai cot phuong tien, gom so vu co thuong vong, tong so vu va ty le co thuong vong."""
        if all(x in [self.mua, self.tam_nhin, self.gio, self.hien_tuong] for x in theo):
            df_xu_ly = self._danh_dau_vuot_nguong(df)
            theo = ["dieu_kien_thoi_tiet"]
        else:
            df_xu_ly = df.copy()
        bang = df_xu_ly.assign(co_tv=self._danh_dau_thuong_vong(df_xu_ly))
        kq = bang.groupby(theo, dropna=False, as_index=False).agg(
            so_vu_co_thuong_vong=("co_tv", "sum"), tong_so_vu=("co_tv", "size")
        )
        kq["ty_le_co_thuong_vong"] = self._tinh_ty_le(kq["so_vu_co_thuong_vong"], kq["tong_so_vu"])
        if theo == [self.trang_thai]:
            kq = kq.rename(columns={self.trang_thai: "trang_thai_thoi_tiet"})
        return kq.sort_values("ty_le_co_thuong_vong", ascending=False).reset_index(drop=True)

    def _bang_phuong_tien_theo_trang_thai(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop bang so luot, ty le, ty so nhom phuong tien theo trang thai thoi tiet quang rao va bat loi."""
        cot_nhom = "nhom_phuong_tien"
        df_dai = self._xu_ly_phuong_tien(df, theo)
        bang = df_dai.assign(co_tv=self._danh_dau_thuong_vong(df_dai))
        rong = (
            bang.groupby([cot_nhom, self.trang_thai], dropna=False)
            .agg(tong_luot=("co_tv", "size"), so_luot_tv=("co_tv", "sum"))
            .unstack(self.trang_thai, fill_value=0)
        )
        tv_bl = rong["so_luot_tv"].get(self.nhan_tt["nhan_bat_loi"], 0)
        tv_qr = rong["so_luot_tv"].get(self.nhan_tt["nhan_quang_rao"], 0)
        tong_bl = rong["tong_luot"].get(self.nhan_tt["nhan_bat_loi"], 0)
        tong_qr = rong["tong_luot"].get(self.nhan_tt["nhan_quang_rao"], 0)

        ty_le_bl = self._tinh_ty_le(tv_bl, tong_bl)
        ty_le_qr = self._tinh_ty_le(tv_qr, tong_qr)
        rr = ty_le_bl / ty_le_qr.replace(0, float("nan"))
        return (
            pd.DataFrame(
                {
                    "so_luot_tv_bat_loi": tv_bl,
                    "so_luot_tv_quang_rao": tv_qr,
                    "tong_luot_bat_loi": tong_bl,
                    "tong_luot_quang_rao": tong_qr,
                    "ty_le_bat_loi": round(ty_le_bl, 2),
                    "ty_le_quang_rao": round(ty_le_qr, 2),
                    "chenh_lech_giua_bat_loi_va_quang_rao": round(ty_le_bl - ty_le_qr, 4),
                },
                index=rong.index
            )
            .sort_values("chenh_lech_giua_bat_loi_va_quang_rao", ascending=False)
            .reset_index()
        )

    def _bang_co_cau_phuong_tien(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop bang co cau nhom phuong tien tham gia tai nan co thuong vong trong thoi tiet bat loi."""
        cot_nhom = "nhom_phuong_tien"
        df_dai = self._xu_ly_phuong_tien(df, theo)
        bang = df_dai.assign(co_tv=self._danh_dau_thuong_vong(df_dai))
        bang_loc = (
            bang.groupby([cot_nhom, self.trang_thai], dropna=False)["co_tv"]
            .sum()
            .unstack()
            .fillna(0)
        )
        tv_bl = bang_loc[self.nhan_tt["nhan_bat_loi"]]
        tong_tv_bl = int(tv_bl.sum())
        ty_trong = (
            (tv_bl / tong_tv_bl) * 100 if tong_tv_bl > 0 else pd.Series(0.0, index=tv_bl.index)
        )
        kq = pd.DataFrame(
            {"so_luot_tv_bat_loi": tv_bl, "ty_trong": round(ty_trong, 2)}, index=tv_bl.index
        ).reset_index()
        return kq.sort_values("ty_trong", ascending=False).reset_index(drop=True)

    def _chon_mau_bang(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Dua vao theo chon ham tong hop bang."""
        self._kiem_tra_dau_vao(df, theo)
        theo_set = set(theo)
        co_trang_thai = bool(theo_set & set([self.trang_thai]))
        co_phuong_tien = bool(theo_set & set(self.phuong_tien))
        if co_trang_thai and co_phuong_tien:
            return self._bang_phuong_tien_theo_trang_thai(df, theo)
        elif co_phuong_tien:
            return self._bang_co_cau_phuong_tien(df, theo)
        else:
            return self._bang_mac_dinh(df, theo)


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh."""
    return BoTongHop()._chon_mau_bang(df, theo)


if __name__ == "__main__":
    # Tao 2 bang nho gia lap de kiem tra logic gop
    tn_mau = pd.DataFrame(
        {
            "CRASH DATE": ["01/01/2022", "01/01/2022", "15/05/2021"],
            "CRASH TIME": ["08:00", "08:00", "10:00"],
            "NUMBER OF PERSONS INJURED": [1, 0, 2],
        }
    )
    tt_mau = pd.DataFrame(
        {
            "DATE": ["01/01/2022", "01/01/2022"],
            "TIME": ["08:00", "09:00"],
            "HourlyPrecipitation": [0.5, 0.0],
            "DailySnowDepth": [150.0, 150.0],
        }
    )

    kq = gop_du_lieu(tn_mau, tt_mau)
    print("So dong sau gop:", len(kq))  # Phai ra 2 (bo dong nam 2021, khong no dong)
    print("Cac cot sau gop:", list(kq.columns))  # Phai bo duoc cot DATE, TIME thua
    print(kq)
