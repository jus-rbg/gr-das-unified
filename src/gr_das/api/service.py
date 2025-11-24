from fastapi import FastAPI
from pydantic import BaseModel

from ..ai import StrategyCfg, optimize_two_stop

app = FastAPI(title='GR-DAS API', version='1.0.0')


class StrategyReq(BaseModel):
    total_laps: int = 50
    sc_prob: float = 0.08
    compounds: list[str] = ['soft', 'medium', 'hard']


@app.get('/health')
def health() -> dict[str, bool]:
    return {'ok': True}


@app.post('/strategy')
def strategy(req: StrategyReq):
    cfg = StrategyCfg(
        total_laps=req.total_laps,
        compounds=tuple(req.compounds),
        sc_prob=req.sc_prob,
    )
    return optimize_two_stop(cfg)
