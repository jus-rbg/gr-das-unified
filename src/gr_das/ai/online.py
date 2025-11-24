"""Online learning loop for live telemetry regression."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import SGDRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from ..logging import get_logger

logger = get_logger('ai.online')

TARGETS = ['lap_time_pred', 'tyre_deg_pred']
FEATURES = [
    'speed_kph',
    'rpm',
    'throttle',
    'brake',
    'gear',
    'steer_deg',
    'lat_g',
    'lon_g',
    'tyre_temp_fl',
    'tyre_temp_fr',
    'tyre_temp_rl',
    'tyre_temp_rr',
]


class PageHinkley:
    """Simple drift detector to reset the online learner when variance spikes."""

    def __init__(self, delta: float = 0.005, lambda_: float = 80, alpha: float = 0.999) -> None:
        self.delta = delta
        self.lambda_ = lambda_
        self.alpha = alpha
        self.mean = 0.0
        self.m_t = 0.0

    def update(self, x: float) -> bool:
        self.mean = self.alpha * self.mean + (1 - self.alpha) * x
        self.m_t = min(0.0, self.m_t + x - self.mean - self.delta)
        return abs(self.m_t) > self.lambda_


def _build_model(random_state: int) -> MultiOutputRegressor:
    base = SGDRegressor(
        loss='squared_error',
        learning_rate='optimal',
        alpha=1e-4,
        random_state=random_state,
    )
    pipeline = Pipeline([
        ('scaler', StandardScaler(with_mean=False)),
        ('sgd', base),
    ])
    return MultiOutputRegressor(pipeline)


@dataclass
class OnlineTrainer:
    model_dir: Path
    random_state: int = 42
    drift: PageHinkley = field(default_factory=PageHinkley)

    def __post_init__(self) -> None:
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.model = _build_model(self.random_state)
        logger.info('online trainer ready — model dir %s', self.model_dir)

    def _ensure_targets(self, df: pd.DataFrame) -> pd.DataFrame:
        if set(TARGETS).issubset(df.columns):
            return df

        df = df.copy()
        df['lap_time_pred'] = 200 - (df['speed_kph'] - 50).clip(lower=0) * 0.8
        temps = df[['tyre_temp_fl', 'tyre_temp_fr', 'tyre_temp_rl', 'tyre_temp_rr']].mean(axis=1)
        df['tyre_deg_pred'] = 0.01 * (temps - 70).clip(lower=0)
        return df

    def partial_fit(self, X: np.ndarray, y: np.ndarray) -> None:
        try:
            self.model.partial_fit(X, y)
        except Exception as exc:
            logger.debug('partial_fit failed (%s); fitting from scratch', exc)
            self.model.fit(X, y)

    def step(self, df: pd.DataFrame) -> dict[str, float | bool]:
        if df.empty:
            return {'residual_proxy': 0.0, 'drift': False}

        df = self._ensure_targets(df)
        X = df[FEATURES].to_numpy()
        y = df[TARGETS].to_numpy()
        self.partial_fit(X, y)

        tail = X[-50:] if len(X) >= 50 else X
        preds = self.model.predict(tail)
        residual = float(np.mean(np.var(preds, axis=0)))
        drifted = self.drift.update(residual)
        if drifted:
            logger.warning('drift detected (residual %.4f) — resetting model', residual)
            self.__post_init__()

        joblib.dump(self.model, self.model_dir / 'online_model.joblib')
        return {'residual_proxy': residual, 'drift': drifted}


def tail_csv(path: Path | str, seconds: int = 60) -> pd.DataFrame:
    csv_path = Path(path)
    if not csv_path.exists():
        return pd.DataFrame()
    df = pd.read_csv(csv_path)
    if df.empty or 't' not in df:
        return pd.DataFrame()
    tmax = df['t'].max()
    return df[df['t'] >= tmax - seconds]


def run_online_trainer(csv_path: Path | str, model_dir: Path | str, interval_s: int = 2) -> None:
    csv_path = Path(csv_path)
    model_dir = Path(model_dir)
    trainer = OnlineTrainer(model_dir=model_dir)
    logger.info('watching %s (interval %ss)', csv_path, interval_s)

    while True:
        try:
            window = tail_csv(csv_path, 60)
            stats = trainer.step(window)
            logger.debug('trainer metrics %s', stats)
        except Exception as exc:
            model_dir.mkdir(parents=True, exist_ok=True)
            error_path = model_dir / 'online_error.log'
            error_path.write_text(str(exc))
            logger.error('online trainer error: %s (saved to %s)', exc, error_path)
        time.sleep(interval_s)
