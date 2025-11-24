from pathlib import Path
import pandas as pd
class FeatureStore:
    def __init__(self, root='feature_store'):
        self.root=Path(root); self.root.mkdir(parents=True, exist_ok=True)
    def snapshot(self, name, df:pd.DataFrame):
        p=self.root/f"{name}.parquet"; df.to_parquet(p, index=False); return str(p)
    def load(self, name):
        return pd.read_parquet(self.root/f"{name}.parquet")
