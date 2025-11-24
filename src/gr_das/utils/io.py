from pathlib import Path
import pandas as pd

def ensure_parent(p): Path(p).parent.mkdir(parents=True, exist_ok=True)

def append_csv(p, df):
    ensure_parent(p); header = not Path(p).exists(); df.to_csv(p, mode='a', index=False, header=header)

def write_parquet(p, df): ensure_parent(p); df.to_parquet(p, index=False)
