import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.patches import Patch
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .lop_co_so import BoKiemTraDauVao
from .phan_tich import tong_hop


class TrinhVeBieuDo:
    """Lop dung de ve va luu bieu do vao thu muc ra."""

    def __init__(self, cau_hinh: CauHinhDuAn | None = None):
        if cau_hinh is None:
            self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh
        self.dpi = self.cau_hinh.bieu_do["dpi"]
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

    def _tao_khung(self, kich_thuoc: tuple[int, int], tieu_de: str) -> tuple[Figure, Axes]:
        """Tao fig va ax moi theo kich thuoc trong cau hinh, dat tieu de."""
        fig, ax = plt.subplots(figsize=kich_thuoc, layout="constrained")
        ax.set_title(tieu_de)
        return fig, ax

    def _ve_ty_le_thuong_vong_theo_trang_thai_tt(self, df: pd.DataFrame) -> Figure:
        """Ve bieu do ty le tai nan co thuong vong theo bat loi va quang rao, tra ve fig."""
        bang = tong_hop(df, [self.trang_thai])
        bang_s = bang[bang[self.trang_thai] != self.nhan["nhan_khong_ro"]]
        ten_thoi_tiet = {
            self.nhan["nhan_bat_loi"]: "Bất lợi",
            self.nhan["nhan_quang_rao"]: "Quang ráo",
        }
        truc_y = [
            ten_thoi_tiet.get(str(ten), str(ten).capitalize()) for ten in bang_s[self.trang_thai]
        ]
        fig, ax = self._tao_khung(
            (7, 5),
            "Biểu đồ tỷ lệ tai nạn có thương vong trong thời tiết bất lợi và thời tiết quang ráo (theo vụ)",
        )
        bars = ax.barh(
            range(len(bang_s)), bang_s["ty_le_co_thuong_vong"], height=0.3, color=self.mau_mac_dinh
        )
        ax.set_ylim(-0.45, 1.3)
        ax.set_xlim(0, 52)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", linestyle="--", alpha=0.6)
        ax.set_xlabel("Tỉ lệ vụ tai nạn có thương vong (%)")
        ax.set_yticks(range(len(bang_s)))
        ax.set_yticklabels(truc_y)
        ax.bar_label(bars, fmt="%.2f%%", padding=5)
        ax.set_axisbelow(True)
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
            "Biểu đồ thống kê tỷ lệ vụ tai nạn có thương vong theo từng nhóm điều kiện thời tiết (theo vụ)",
        )
        bar = ax.barh(
            truc_y,
            bang_s["ty_le_co_thuong_vong"],
            color=[self.mau_phu, self.mau_phu, self.mau_chinh],
            height=0.5,
        )
        ax.set_xlim(0, 52)
        ax.set_xlabel("Tỷ lệ tai nạn có thương vong (%)")
        ax.grid(axis="x", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)
        ax.bar_label(bar, fmt="%.2f%%", padding=20)
        qr = (bang.loc[bang["dieu_kien_thoi_tiet"] == "Quang ráo", "ty_le_co_thuong_vong"]).iloc[0]
        ax.axvline(qr, color=self.mau_duong, linestyle="--", label="Quang ráo")
        x_moc = qr
        ax.text(
            x_moc - 2.3,
            0.02,
            f"{x_moc:.2f}%",
            transform=ax.get_xaxis_transform(),
            ha="center",
            va="bottom",
        )
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.legend(
            handles=[ax.lines[0], Patch(color=self.mau_phu), Patch(color=self.mau_chinh)],
            labels=["Mốc quang ráo", "Tỉ lệ thấp hơn quang ráo", "Tỉ lệ cao hơn quang ráo"],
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
            "Biểu đồ chênh lệch giữa tỉ lệ thương vong khi bất lợi và khi quang ráo (theo lượt)",
        )
        mau = [
            self.mau_chinh if v > 0 else self.mau_phu
            for v in bang["chenh_lech_giua_bat_loi_va_quang_rao"]
        ]
        cot = ax.barh(truc_y, bang["chenh_lech_giua_bat_loi_va_quang_rao"], color=mau)
        ax.bar_label(cot, fmt="%+.2f", padding=4)
        ax.axvline(0, lw=1)
        ax.set_xlim(-4, 4)
        ax.set_xlabel("Chênh lệch (%)")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="x", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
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
        dung_dau = float(bang_ty_trong.iloc[-1, 2])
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
            ten_nhom_pt.get(str(ten), str(ten).capitalize())
            for ten in bang_ty_trong["nhom_phuong_tien"]
        ]
        fig, ax = self._tao_khung(
            (7, 4),
            "Biểu đồ cơ cấu nhóm phương tiện gây tai nạn có thương vong trong thời tiết bất lợi (theo lượt)",
        )
        bars_tt = ax.barh(
            bang_ty_trong["nhom_phuong_tien"], bang_ty_trong["ty_trong"], color=self.mau_phu
        )
        bars_tt[-1].set_facecolor(self.mau_chinh)
        ax.bar_label(bars_tt, fmt="%.2f%%", padding=4)
        ax.set_xlim(0, dung_dau + 10)
        ax.set_yticks(range(len(bang_ty_trong)))
        ax.set_yticklabels(truc_y)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_xlabel("Tỷ trọng các nhóm phương tiện (%)")
        ax.grid(axis="x", linestyle="--", alpha=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(axis="y", length=0)
        return fig

    def _luu(self, fig: Figure, duong_dan: Path) -> Path:
        """Nhan fig tu ham ve, luu tep bieu do vao duong dan."""
        fig.savefig(duong_dan, dpi=self.dpi, bbox_inches="tight")
        plt.close(fig)
        return duong_dan

    @property
    def danh_sach_bieu_do(self) -> dict[str, object]:
        """Tra ve dict ten tep bieu do: ham ve bieu do do."""
        return {
            self.ten_bieu_do["h1"]: self._ve_ty_le_thuong_vong_theo_trang_thai_tt,
            self.ten_bieu_do["h2"]: self._ve_ty_le_tv_theo_dieu_kien_tt,
            self.ten_bieu_do["h3"]: self._ve_ty_le_nhom_phuong_tien,
            self.ten_bieu_do["h4"]: self._ve_co_cau_nhom_phuong_tien,
        }

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ham kiem tra dau vao, ve va luu tat ca bieu do."""
        BoKiemTraDauVao(self.cot_bat_buoc, self.phuong_tien_duoc_thieu).kiem_tra_dau_vao(df)
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        return [
            self._luu(ham_ve(df), thu_muc / ten) for ten, ham_ve in self.danh_sach_bieu_do.items()
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve bieu do theo du lieu tong hop tu df va luu bieu do da ve vao thu muc ra."""
    return TrinhVeBieuDo().ve_tat_ca(df, thu_muc_ra)
