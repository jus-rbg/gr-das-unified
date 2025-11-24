import sys
from pathlib import Path

UDP_IP = '127.0.0.1'
UDP_PORT = 5005

def _detect_base_dir() -> Path:
    """Resolve the project root for both source and PyInstaller bundles."""
    if hasattr(sys, '_MEIPASS'):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]


BASE_DIR = _detect_base_dir()
DATA_DIR = BASE_DIR / 'data'
ARTIFACTS_DIR = BASE_DIR / 'artifacts'
EXPORTS_DIR = BASE_DIR / 'exports'

CSV_PATH = DATA_DIR / 'telemetry_live.csv'
PARQUET_PATH = DATA_DIR / 'telemetry_live.parquet'

RING_BUFFER_MAXLEN = 20000
SAMPLE_RATE_HZ = 10
