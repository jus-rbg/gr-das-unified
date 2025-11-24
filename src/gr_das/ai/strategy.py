"""Simple anomaly detection utilities for race strategy analytics."""

from dataclasses import dataclass, field
from typing import Sequence

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

FEATURE_COLUMNS: Sequence[str] = (
    'speed_kph',
    'rpm',
    'throttle',
    'brake',
    'steer_deg',
    'lat_g',
    'lon_g',
)


@dataclass
class RaceAnomalyDetector:
    """Detects anomalous telemetry segments using Isolation Forest."""

    contamination: float = 0.05
    random_state: int = 42
    model: IsolationForest = field(init=False)

    def __post_init__(self) -> None:
        self.model = IsolationForest(
            contamination=self.contamination,
            random_state=self.random_state,
            n_estimators=200,
            warm_start=False,
        )

    def _extract(self, df: pd.DataFrame) -> np.ndarray:
        if df.empty:
            raise ValueError('No telemetry data provided.')
        missing = [c for c in FEATURE_COLUMNS if c not in df.columns]
        if missing:
            raise ValueError(f'Missing telemetry columns: {missing}')
        return df[list(FEATURE_COLUMNS)].to_numpy()

    def fit(self, df: pd.DataFrame) -> 'RaceAnomalyDetector':
        data = self._extract(df)
        if data.shape[0] < 20:
            raise ValueError('Need at least 20 rows to fit anomaly detector.')
        self.model.fit(data)
        return self

    def score(self, df: pd.DataFrame) -> np.ndarray:
        data = self._extract(df)
        return self.model.score_samples(data)

    def detect(self, df: pd.DataFrame, threshold: float = -0.2) -> pd.DataFrame:
        scores = self.score(df)
        mask = scores < threshold
        return df.loc[mask].assign(anomaly_score=scores[mask])
