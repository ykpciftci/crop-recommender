from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
ECOCROP_PATH = RAW_DATA_DIR / "ecocrop.rds"
ECOCROP_URL = "https://raw.githubusercontent.com/cropmodels/Recocrop/master/inst/parameters/ecocrop.rds"
