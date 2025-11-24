import pandas as pd
import numpy as np

def define_sectors(df: pd.DataFrame, n_sectors: int = 3) -> pd.DataFrame:
    if 'lat' not in df.columns or 'lon' not in df.columns or df.empty:
        df = df.copy(); df['sector']=0; return df
    lat0, lon0 = df['lat'].mean(), df['lon'].mean()
    theta = np.arctan2(df['lon']-lon0, df['lat']-lat0)
    q = pd.qcut(theta, n_sectors, labels=False, duplicates='drop')
    out = df.copy(); out['sector'] = q.fillna(0).astype(int); return out

def best_lap_and_delta(df: pd.DataFrame, time_col: str = 't') -> pd.DataFrame:
    if df.empty: return df.assign(delta_opt=0.0, lap=0)
    df = df.copy(); dt = df[time_col].diff().fillna(0); lap = (dt>3.0).cumsum(); df['lap']=lap
    df['t_rel'] = df.groupby('lap')[time_col].transform(lambda s: s - s.iloc[0])
    df['delta_opt'] = df['t_rel'] - df['t_rel'].cummin(); return df
