import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
from matplotlib.patches import Patch
from .cau_hinh import CauHinhDuAn, THU_MUC_GOC
from .phan_tich import tong_hop

class TrinhVeBieuDo():
    def __init__(self, dpi: int, cau_hinh: CauHinhDuAn | None = None):
        if cau_hinh is None:
            self.cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
        else:
            self.cau_hinh = cau_hinh
        self.dpi = max(150, int(dpi))
        self.cot = self.cau_hinh.danh_sach_cot["cot_gop"]
        self.dieu_kien = [self.cot["luong_mua"], self.cot["tam_nhin_xa"], self.cot["toc_do_gio"], self.cot["hien_tuong"]]
        self.trang_thai = self.cot["trang_thai_thoi_tiet"]
        self.phuong_tien = [self.cot["loai_xe"], *self.cot["loai_xe_khong_bat_buoc"]]
        self.nhan = self.cau_hinh.nguong["trang_thai_thoi_tiet"]
        self.mau_chinh = "#B93636"
        self.mau_phu = "#8d99ae"
        self.mau_mac_dinh = "#9569b8"
        self.mau_duong = "#1A173F"

    

    def _tao_khung(self, kich_thuoc: tuple[int, int], tieu_de: str) -> tuple[Figure, Axes]:
        """Tao fig va ax moi theo kich thuoc trong cau hinh, dat tieu de."""
        fig, ax = plt.subplots(figsize=(kich_thuoc), layout = "constrained")
        ax.set_title(tieu_de, fontweight="bold", ha="left", x = 0.02)
        return fig, ax

    def _ve_ty_le_thuong_vong_theo_trang_thai_tt(self, df: pd.DataFrame) -> Path:
        """Ve bieu do ty le tai nan co thuong vong theo bat loi va quang rao, tra ve fig."""
        bang = tong_hop(df, [self.trang_thai])
        bang_s = bang[bang[self.trang_thai] != self.nhan["nhan_khong_ro"]]
        ten_thoi_tiet = {self.nhan["nhan_bat_loi"]:"Bất lợi",
                        self.nhan["nhan_quang_rao"]: "Quang ráo"}
        truc_y = [ten_thoi_tiet.get(str(ten), str(ten).capitalize()) for ten in bang_s[self.trang_thai]]
        fig, ax = self._tao_khung((7, 5), "Biểu đồ tỷ lệ tai nạn có thương vong trong thời tiết bất lợi và thời tiết quang ráo (theo vụ)")
        bars = ax.barh(bang_s[self.trang_thai], bang_s["ty_le_co_thuong_vong"], width=0.3, color=self.mau_mac_dinh)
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

    def _ve_ty_le_tv_theo_dieu_kien_tt(self, df: pd.DataFrame) -> Path:
        bang = tong_hop(df, [*self.dieu_kien])
        bang_s = bang[(bang["dieu_kien_thoi_tiet"] != "Quang ráo") & (bang["dieu_kien_thoi_tiet"] != "Không rõ")]
        bang_s = bang_s[::-1]
        fig, ax = self._tao_khung((10, 5), "Biểu đồ thống kê tỷ lệ vụ tai nạn có thương vong theo từng nhóm điều kiện thời tiết (theo lượt)")
        bar = ax.barh(bang_s["dieu_kien_thoi_tiet"], bang_s["ty_le_co_thuong_vong"], color = [self.mau_phu, self.mau_phu, self.mau_chinh], height = 0.5)
        ax.set_xlim(0, 52)
        ax.set_xlabel("Tỷ lệ tai nạn có thương vong (%)")
        ax.grid(axis ="x", linestyle = "--", alpha = 0.6)
        ax.set_axisbelow(True)
        ax.bar_label(bar, fmt="%.2f%%", padding = 20)
        qr = (bang.loc[bang["dieu_kien_thoi_tiet"] == "Quang ráo", "ty_le_co_thuong_vong"]).iloc[0]
        ax.axvline(qr, color = self.mau_duong, linestyle = "--", label = "Quang ráo")
        x_moc = qr
        ax.text(x_moc - 2.3, 0.02, f"{x_moc:.2f}%", transform=ax.get_xaxis_transform(), ha="center", va="bottom")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.legend(handles=[ax.lines[0], Patch(color= self.mau_phu), Patch(color= self.mau_chinh)], labels=["Mốc quang ráo", "Tỉ lệ thấp hơn quang ráo", "Tỉ lệ cao hơn quang ráo"], loc="center", bbox_to_anchor=(0.45, -0.17), frameon=False, ncols=4)
        return fig
    
    def _ve_ty_le_nhom_phuong_tien(self, df: pd.DataFrame) -> Path:
        bang = tong_hop(df, [*self.phuong_tien, self.trang_thai])[::-1].reset_index(drop=True)
        ten_nhom_pt = {
            "xe buyt": "Xe buýt",
            "xe tai dau keo": "Xe tải đầu kéo",
            "xe dich vu": "Xe dịch vụ",
            "xe ban tai van": "Xe bán tải / van",
            "xe hai banh": "Xe hai bánh",
            "con lai": "Còn lại",
            "xe con ca nhan": "Xe con cá nhân"
            }
        truc_y = [ten_nhom_pt.get(str(ten), str(ten).capitalize()) for ten in bang["nhom_phuong_tien"]]
        fig, ax = self._tao_khung((10,5), "Biểu đồ chênh lệch giữa tỉ lệ thương vong khi bất lợi và khi quang ráo (theo lượt)")
        mau = [self.mau_chinh if v > 0 else self.mau_phu for v in bang["chenh_lech"]]
        cot = ax.barh(truc_y, bang["chenh_lech_giua_bat_loi_va_quang_rao"], color=mau)
        ax.bar_label(cot, fmt="%+.2f", padding=4)
        ax.axvline(0, color="black", lw=1)
        ax.set_xlim(-4, 4)
        ax.set_xlabel("Chênh lệch (%)")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.legend(handles=[Patch(color= self.mau_chinh), Patch(color=self.mau_phu)],
                labels=["Tăng", "Giảm"], frameon=False, loc="center", bbox_to_anchor = (0.45, -0.2), ncols=2)
        return fig

    def _ve_co_cau_nhom_phuong_tien(self, df: pd.DataFrame) -> Path:
        bang_ty_trong = tong_hop(df, [*self.phuong_tien])[::-1].reset_index(drop=True)
        dung_dau = float(bang_ty_trong.iloc[-1,2])
        print(dung_dau)
        print(bang_ty_trong)
        ten_nhom_pt = {
                    "xe buyt": "Xe buýt",
                    "xe tai dau keo": "Xe tải đầu kéo",
                    "xe dich vu": "Xe dịch vụ",
                    "xe ban tai van": "Xe bán tải / van",
                    "xe hai banh": "Xe hai bánh",
                    "con lai": "Còn lại",
                    "xe con ca nhan": "Xe con cá nhân"
                    }
        truc_y = [ten_nhom_pt.get(str(ten), str(ten).capitalize()) for ten in bang_ty_trong["nhom_phuong_tien"]]
        fig, ax = self._tao_khung((7, 4), "Biểu đồ cơ cấu nhóm phương tiện gây tai nạn có thương vong trong thời tiết bất lợi")
        bars_tt = ax.barh(bang_ty_trong["nhom_phuong_tien"], bang_ty_trong["ty_trong"], color = self.mau_phu)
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

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    pass

    