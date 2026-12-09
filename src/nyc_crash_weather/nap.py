from pathlib import Path
from .lop_co_so import BoNapDuLieu
import pandas as pd

class NapTuCsv(BoNapDuLieu):
    """Nap du lieu vao csv"""

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc file csv va tra ve mot DataFrame
        Them duong_dan vao cac_duong_dan neu hop le"""
        NapTuCsv.tim_duong_dan(duong_dan)
        NapTuCsv.la_duong_dan_tuong_doi(duong_dan)
        NapTuCsv.kiem_tra_dinh_dang(duong_dan,'csv')
        p = Path(duong_dan)
        df = pd.read_csv(p)
        if p not in self.cac_duong_dan:
            self.cac_duong_dan.append(p)
        return df

def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc du lieu tu duong dan, tra ve DataFrame"""
    bo_nap = NapTuCsv()
    return bo_nap.nap(duong_dan)
