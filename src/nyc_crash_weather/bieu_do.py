import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.axes import Axes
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

    def _tao_khung(self, kich_thuoc: tuple[int, int], tieu_de: str) -> tuple[Figure, Axes]:
        """Tao fig va ax moi theo kich thuoc trong cau hinh, dat tieu de."""
        fig, ax = plt.subplots(figsize=(kich_thuoc), layout = "constrained")
        ax.set_title(tieu_de)
        return fig, ax

    def _ve_ty_le_thuong_vong_theo_trang_thai_tt(self, df: pd.DataFrame) -> Path:
        """Ve bieu do ty le tai nan co thuong vong theo bat loi va quang rao, tra ve fig."""
        bang = tong_hop(df, [self.trang_thai])
        bang_s = bang[bang[self.trang_thai] != self.nhan["nhan_khong_ro"]]
        ten_thoi_tiet = {self.nhan["nhan_bat_loi"]:"Bất lợi",
                        self.nhan["nhan_quang_rao"]: "Quang ráo"}
        truc_y = [ten_thoi_tiet.get(str(ten), str(ten).capitalize()) for ten in bang_s[self.trang_thai]]
        fig, ax = self._tao_khung((7, 5), "Biểu đồ tỷ lệ tai nạn có thương vong trong thời tiết bất lợi và thời tiết quang ráo (theo vụ)")
        bars = ax.barh(bang_s[self.trang_thai], bang_s["ty_le_co_thuong_vong"], width=0.3, color="#9569b8")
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
        pass

    def _ve_ty_le_nhom_phuong_tien(self, df: pd.DataFrame) -> Path:
        pass

    def _ve_co_cau_nhom_phuong_tien(self, df: pd.DataFrame) -> Path:
        pass

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    pass

    