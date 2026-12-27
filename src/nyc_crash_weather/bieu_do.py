import pandas as pd
from pathlib import Path
from matplotlib.figure import Figure
from matplotlib.patches import Patch
from .cau_hinh import CauHinhDuAn
from .lop_co_so import BoVeBieuDo
from .phan_tich import tong_hop


class TrinhVeBieuDo(BoVeBieuDo):
    """Lop dung de ve va luu bieu do vao thu muc ra."""

    def __init__(self, cau_hinh: CauHinhDuAn | None = None):
        super().__init__(cau_hinh)
        self.cot = self.cau_hinh.danh_sach_cot["cot_gop"]
        self.dieu_kien = [
            self.cot["luong_mua"],
            self.cot["tam_nhin_xa"],
            self.cot["toc_do_gio"],
            self.cot["hien_tuong"],
        ]
        self.trang_thai = self.cot["trang_thai_thoi_tiet"]
        self.phuong_tien = [self.cot["loai_xe"], *self.cot["loai_xe_khong_bat_buoc"]]
        self.phuong_tien_duoc_thieu = self.cot["loai_xe_khong_bat_buoc"]
        self.nhan = self.cau_hinh.nguong["trang_thai_thoi_tiet"]
        bieu_do = self.cau_hinh.bieu_do
        self.mau_chinh = bieu_do["mau"]["mau_chinh"]
        self.mau_phu = bieu_do["mau"]["mau_phu"]
        self.mau_mac_dinh = bieu_do["mau"]["mau_mac_dinh"]
        self.mau_duong = bieu_do["mau"]["mau_duong"]
        self.ten_bieu_do = bieu_do["ten_tep_bieu_do"]

    @property
    def cot_bat_buoc(self) -> list[str]:
        """Tra ve danh sach cot bat buoc dung cho kiem tra dau vao."""
        return [*self.phuong_tien, *self.dieu_kien, self.trang_thai]

    @property
    def cot_duoc_thieu(self) -> list[str]:
        """Tra ve cac cot phuong tien khong bat buoc."""
        return self.phuong_tien_duoc_thieu

    def _ve_ty_le_thuong_vong_theo_trang_thai_tt(self, df: pd.DataFrame) -> Figure:
        """Ve bieu do ty le tai nan co thuong vong theo bat loi va quang rao, tra ve fig."""
        bang = tong_hop(df, [self.trang_thai])
        bang_s = bang[bang["trang_thai_thoi_tiet"] != self.nhan["nhan_khong_ro"]]
        ten_thoi_tiet = {
            self.nhan["nhan_bat_loi"]: "Bất lợi",
            self.nhan["nhan_quang_rao"]: "Quang ráo",
        }
        truc_y = [
            ten_thoi_tiet.get(str(ten), str(ten).capitalize()) for ten in bang_s["trang_thai_thoi_tiet"]
        ]
        fig, ax = self._tao_khung(
            (7, 3.5),
            "Biểu đồ tỷ lệ va chạm có thương vong trong thời tiết bất lợi và thời tiết quang ráo \n tại thành phố New York, 2022 (theo vụ)",
        )
        bars = ax.barh(
            truc_y, bang_s["ty_le_co_thuong_vong"], height=0.3, color=self.mau_mac_dinh
        )
        ax.set_ylim(-0.45, 1.3)
        ax.set_xlim(0, max(bang_s["ty_le_co_thuong_vong"].max() * 1.35, 1))
        ax.set_xlabel("Tỷ lệ vụ tai nạn có thương vong (%)")
        ax.bar_label(bars, fmt="%.2f%%", padding=5)
        return fig

    def _ve_ty_le_tv_theo_dieu_kien_tt(self, df: pd.DataFrame) -> Figure:
        """Ve bieu do ty le tai nan co thuong vong theo cac nhom dieu kien thoi tiet (neu vuot nguong), tra ve fig."""
        bang = tong_hop(df, [*self.dieu_kien])
        bang_s = bang[
            (bang["dieu_kien_thoi_tiet"] != "quang rao")
            & (bang["dieu_kien_thoi_tiet"] != "khong ro")
        ][::-1]
        ten_dieu_kien_tt = {
            "co hien tuong": "Có hiện tượng đặc biệt",
            "mua": "Mưa vừa trở lên",
            "gio": "Gió mạnh trở lên",
            "tam nhin": "Tầm nhìn kém",
        }
        truc_y = [
            ten_dieu_kien_tt.get(str(ten), str(ten).capitalize())
            for ten in bang_s["dieu_kien_thoi_tiet"]
        ]
        fig, ax = self._tao_khung(
            (10, 5),
            "Biểu đồ tỷ lệ va chạm có thương vong \n theo từng nhóm điều kiện thời tiết tại thành phố New York, 2022 (theo vụ)",
        )
        bar = ax.barh(
            truc_y,
            bang_s["ty_le_co_thuong_vong"],
            color=[self.mau_phu, self.mau_phu, self.mau_chinh],
            height=0.5,
        )
        ax.set_xlim(0, max(bang["ty_le_co_thuong_vong"].max() * 1.35, 1))
        ax.set_xlabel("Tỷ lệ tai nạn có thương vong (%)")
        ax.bar_label(bar, fmt="%.2f%%", padding=20)
        qr = (bang.loc[bang["dieu_kien_thoi_tiet"] == "quang rao", "ty_le_co_thuong_vong"]).iloc[0]
        ax.axvline(qr, color=self.mau_duong, linestyle="--", label="Quang ráo")
        ax.legend(
            handles=[ax.lines[0], Patch(color=self.mau_phu), Patch(color=self.mau_chinh)],
            labels=[f"Mốc quang ráo ({qr:.2f}%)", "Tỷ lệ thấp hơn quang ráo", "Tỷ lệ cao hơn quang ráo"],
            loc="center",
            bbox_to_anchor=(0.45, -0.17),
            frameon=False,
            ncols=4,
        )
        return fig

    def _ve_ty_le_nhom_phuong_tien(self, df: pd.DataFrame) -> Figure:
        """Ve bieu do chenh lech ty le nhom phuong tien gay tai nan co thuong vong giua khi bat loi va khi quang rao, tra ve fig."""
        bang = tong_hop(df, [*self.phuong_tien, self.trang_thai])[::-1].reset_index(drop=True)
        ten_nhom_pt = {
            "xe buyt": "Xe buýt",
            "xe tai dau keo": "Xe tải đầu kéo",
            "xe dich vu": "Xe dịch vụ",
            "xe ban tai van": "Xe bán tải / van",
            "xe hai banh": "Xe hai bánh",
            "con lai": "Còn lại",
            "xe con ca nhan": "Xe con cá nhân",
        }
        truc_y = [
            ten_nhom_pt.get(str(ten), str(ten).capitalize()) for ten in bang["nhom_phuong_tien"]
        ]
        fig, ax = self._tao_khung(
            (10, 5),
            "Biểu đồ chênh lệch của tỷ lệ thương vong khi bất lợi so với khi quang ráo \n giữa các nhóm phương tiện tại thành phố New York, 2022 (theo lượt)",
        )
        mau = [
            self.mau_chinh if v > 0 else self.mau_phu
            for v in bang["chenh_lech_giua_bat_loi_va_quang_rao"]
        ]
        cot = ax.barh(truc_y, bang["chenh_lech_giua_bat_loi_va_quang_rao"], color=mau)
        ax.bar_label(cot, fmt="%+.2f%%", padding=4)
        ax.axvline(0, lw=1)
        bien = max(bang["chenh_lech_giua_bat_loi_va_quang_rao"].abs().max() * 1.25, 1)
        ax.set_xlim(-bien, bien)
        ax.set_xlabel("Chênh lệch (%)")
        ax.legend(
            handles=[Patch(color=self.mau_chinh), Patch(color=self.mau_phu)],
            labels=["Tăng", "Giảm"],
            frameon=False,
            loc="center",
            bbox_to_anchor=(0.45, -0.2),
            ncols=2,
        )
        return fig

    def _ve_co_cau_nhom_phuong_tien(self, df: pd.DataFrame) -> Figure:
        """Ve bieu do co cau nhom phuong tien gay tai nan co thuong vong trong thoi tiet bat loi, tra ve fig."""
        bang_ty_trong = tong_hop(df, [*self.phuong_tien])[::-1].reset_index(drop=True)
        ten_nhom_pt = {
            "xe buyt": "Xe buýt",
            "xe tai dau keo": "Xe tải đầu kéo",
            "xe dich vu": "Xe dịch vụ",
            "xe ban tai van": "Xe bán tải/ van",
            "xe hai banh": "Xe hai bánh",
            "con lai": "Còn lại",
            "xe con ca nhan": "Xe con cá nhân",
        }
        truc_y = [
            ten_nhom_pt.get(str(ten), str(ten).capitalize())
            for ten in bang_ty_trong["nhom_phuong_tien"]
        ]
        fig, ax = self._tao_khung(
            (7, 4),
            "Biểu đồ cơ cấu nhóm phương tiện tham gia va chạm có thương vong trong thời tiết bất lợi \n tại thành phố New York, 2022 (theo lượt)",
        )
        bars_tt = ax.barh(
            truc_y, bang_ty_trong["ty_trong"], color=self.mau_phu
        )
        bars_tt[-1].set_facecolor(self.mau_chinh)
        ax.bar_label(bars_tt, fmt="%.2f%%", padding=4)
        ax.set_xlim(0, bang_ty_trong["ty_trong"].max() + 10)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_xlabel("Tỷ trọng các nhóm phương tiện (%)")
        return fig

    @property
    def danh_sach_bieu_do(self) -> dict[str, object]:
        """Tra ve dict ten tep bieu do: ham ve bieu do do."""
        return {
            self.ten_bieu_do["h1"]: self._ve_ty_le_thuong_vong_theo_trang_thai_tt,
            self.ten_bieu_do["h2"]: self._ve_ty_le_tv_theo_dieu_kien_tt,
            self.ten_bieu_do["h3"]: self._ve_ty_le_nhom_phuong_tien,
            self.ten_bieu_do["h4"]: self._ve_co_cau_nhom_phuong_tien,
        }

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve bieu do theo du lieu tong hop tu df va luu bieu do da ve vao thu muc ra."""
    return TrinhVeBieuDo().ve_tat_ca(df, thu_muc_ra)
