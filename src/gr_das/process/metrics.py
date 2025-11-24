"""High-level telemetry metrics computed from rolling telemetry windows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
import pandas as pd

METRIC_COLUMNS = [
    'speed_kph',
    'rpm',
    'throttle',
    'brake',
    'gear',
    'steer_deg',
    'lat_g',
    'lon_g',
]


@dataclass(slots=True)
class TelemetrySummary:
    samples: int
    top_speed: float
    avg_speed: float
    mean_throttle: float
    brake_usage: float
    lateral_g_peak: float
    rpm_peak: float

    def as_dict(self) -> dict[str, float]:
        return {
            'samples': self.samples,
            'top_speed': self.top_speed,
            'avg_speed': self.avg_speed,
            'mean_throttle': self.mean_throttle,
            'brake_usage': self.brake_usage,
            'lateral_g_peak': self.lateral_g_peak,
            'rpm_peak': self.rpm_peak,
        }


def _safe_percentile(series: pd.Series, q: float) -> float:
    return float(np.percentile(series.dropna().values, q)) if not series.dropna().empty else 0.0


def summarise_window(df: pd.DataFrame) -> TelemetrySummary:
    """Build a concise summary for dashboards and alerting."""
    if df.empty:
        return TelemetrySummary(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    numeric = df.select_dtypes(include='number')
    speed = numeric.get('speed_kph', pd.Series(dtype=float))
    throttle = numeric.get('throttle', pd.Series(dtype=float))
    brake = numeric.get('brake', pd.Series(dtype=float))
    lat_g = numeric.get('lat_g', pd.Series(dtype=float))
    rpm = numeric.get('rpm', pd.Series(dtype=float))

    return TelemetrySummary(
        samples=len(df),
        top_speed=float(speed.max()) if not speed.empty else 0.0,
        avg_speed=float(speed.mean()) if not speed.empty else 0.0,
        mean_throttle=float(throttle.mean()) if not throttle.empty else 0.0,
        brake_usage=_safe_percentile(brake, 95.0) if not brake.empty else 0.0,
        lateral_g_peak=_safe_percentile(lat_g.abs(), 99.0) if not lat_g.empty else 0.0,
        rpm_peak=float(rpm.max()) if not rpm.empty else 0.0,
    )


def rolling_extrema(df: pd.DataFrame, window: int = 200) -> pd.DataFrame:
    """Return rolling extrema for key telemetry channels."""
    if df.empty or window <= 1:
        return df.copy()
    df = df.copy()
    for col in METRIC_COLUMNS:
        if col not in df:
            continue
        df[f'{col}_max'] = df[col].rolling(window=window, min_periods=1).max()
        df[f'{col}_min'] = df[col].rolling(window=window, min_periods=1).min()
    return df


def tail_seconds(df: pd.DataFrame, seconds: float, time_col: str = 't') -> pd.DataFrame:
    """Return the last `seconds` of telemetry from a dataframe."""
    if df.empty or time_col not in df:
        return df.tail(0)
    tmax = df[time_col].max()
    return df[df[time_col] >= tmax - seconds]


def load_recent(csv_path: str | Iterable[str], seconds: float = 120) -> pd.DataFrame:
    """Lazy helper to fetch the last N seconds from one or more CSVs."""
    if isinstance(csv_path, str):
        csv_path = [csv_path]
    frames = []
    for path in csv_path:
        try:
            frames.append(pd.read_csv(path))
        except FileNotFoundError:
            continue
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames, ignore_index=True)
    return tail_seconds(df, seconds)
