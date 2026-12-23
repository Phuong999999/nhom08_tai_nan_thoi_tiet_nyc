import sys
import pytest
import pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nyc_crash_weather.lop_co_so import DuLieuRongError
from nyc_crash_weather.bieu_do import ve_bieu_do

DUONG_DAN_GOP = Path("tests/du_lieu_mau/gop_mau.csv")

def test_ve_bieu_do_thuong(tmp_path: Path) -> None:
    """Test ca thuong cua ve bieu do."""
    df = pd.read_csv(DUONG_DAN_GOP)
    out_dir = tmp_path / "hinh"
    ds_tep = ve_bieu_do(df, out_dir)

    assert isinstance(ds_tep, list)
    assert len(ds_tep) >= 1
    for tep in ds_tep:
        p = Path(tep)
        assert p.exists()
        assert p.suffix.lower() == ".png"

def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Test ca bien nhan bang rong cua ve bieu do."""
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path / "hinh")