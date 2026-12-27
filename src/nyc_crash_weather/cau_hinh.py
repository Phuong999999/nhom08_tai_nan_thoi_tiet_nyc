import yaml
from pathlib import Path 

THU_MUC_GOC = Path(__file__).resolve().parents[2]
KHOA_BAT_BUOC = ('duong_dan', 'nguong', 'danh_sach_cot', 'quy_tac_chuan_hoa', 'seed', 'loc_du_lieu', 'bieu_do', 'bang')
KHOA_DUONG_DAN = {'raw': ('tai_nan', 'thoi_tiet'),
                  'external': (),
                  'interim': ('tai_nan_sach', 'thoi_tiet_sach'),
                  'processed': ('du_lieu_gop',),
                  'ket_qua': ('hinh', 'bang', 'tom_tat', 'nhat_ky')}

def doc_yaml(duong_dan:Path) -> dict:
    """Lay du lieu tu file yaml. Tra ve 1 dict (tra ve {} neu file rong).
    Bao loi neu du lieu doc duoc khong phai dict"""
    with duong_dan.open("r",encoding="utf-8") as f:
        data=yaml.safe_load(f)
    if data is None:
        return {}
    if  not isinstance(data,dict):
        raise ValueError(f"Du lieu tra ve la {type(data)}, khong phai dict")
    return data

class CauHinhDuAn:
    """Doc va kiem tra du lieu cua cau_hinh.yaml"""
    def __init__(self, duong_dan, nguong, danh_sach_cot, quy_tac_chuan_hoa, seed, loc_du_lieu, bieu_do, bang):
        self.duong_dan = duong_dan
        self.danh_sach_cot = danh_sach_cot
        self.quy_tac_chuan_hoa = quy_tac_chuan_hoa
        self.nguong = nguong
        self.seed = seed
        self.loc_du_lieu = loc_du_lieu
        self.bieu_do = bieu_do
        self.bang = bang

    @staticmethod
    def kiem_tra_duong_dan(duong_dan: dict) -> None:
        """Kiem tra dict duong_dan co du 5 khoa: (raw, external, interim, processed, ket_qua) va noi dung cac khoa.
        Bao loi neu thieu noi dung hoac sai kieu du lieu"""
        if not isinstance(duong_dan,dict):
            raise CauHinhError(f"Duong dan khong phai dict, dang co kieu du lieu {type(duong_dan)}")
        for k in KHOA_DUONG_DAN.keys():
            if k not in duong_dan:
                raise ValueError(f"Dict duong_dan thieu khoa {k}")
            for h in KHOA_DUONG_DAN[k]:
                if h not in duong_dan[k]:
                    raise ValueError(f"Thieu duong dan {h}")

    @staticmethod
    def kiem_tra_seed(seed: any) -> None:
        """Kiem tra seed co dung dinh dang int khong.
        Bao loi neu khong"""
        if  not isinstance(seed,int):
            raise ValueError(f"Seed khong phai int, dang co kieu du lieu {type(seed)}")
        
    @staticmethod
    def kiem_tra_khoa(cau_hinh: any) -> None:
        """Kiem tra cau hinh co du cac khoa theo yeu cau khong, 
        kiem tra cac khoa dung dinh dang chua"""
        if not cau_hinh: #cau_hinh la dict rong
            raise ValueError(f"File cau_hinh.yalm rong")
        thieu = [k for k  in KHOA_BAT_BUOC if k not in cau_hinh]
        if thieu:
            raise ValueError(f"Thieu khoa bat buoc: {','.join(thieu)}")
        CauHinhDuAn.kiem_tra_duong_dan(cau_hinh['duong_dan'])
        CauHinhDuAn.kiem_tra_seed(cau_hinh['seed'])

    @classmethod
    def tu_yaml(cls,duong_dan: Path) -> 'CauHinhDuAn':
        """Khoi tao doi tuong cua CauHinhDuAn tu duong dan cua cau_hinh.yaml"""
        cau_hinh=doc_yaml(duong_dan)
        CauHinhDuAn.kiem_tra_khoa(cau_hinh)
        return cls(*[cau_hinh[k] for k in KHOA_BAT_BUOC])

    def __str__(self):
        dong=[f"Seed: {self.seed}",
              f"Cac nhom duong dan: {list(self.duong_dan.keys())}",
              f"Cac nguong phan tich: {list(self.nguong.keys())}",
              "Danh sach cot:",]
        for k in self.danh_sach_cot.keys():
            dong.append(f"  {k}:")
            for h in self.danh_sach_cot[k]:
                dong.append(f"    - {h}")
        return "\n".join(dong)

    def __repr__(self) -> str:
        return (
            f"CauHinhDuAn(duong_dan={getattr(self, 'duong_dan', 'cau_hinh.yaml')!r}, "
            f"so_nhom_cot={len(self.danh_sach_cot)})"
        )

if __name__ == "__main__":
    cau_hinh = CauHinhDuAn.tu_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    print("Doc va kiem tra cau hinh thanh cong!")
    print(cau_hinh)
