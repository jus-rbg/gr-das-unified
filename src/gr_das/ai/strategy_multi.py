from dataclasses import dataclass
import numpy as np
@dataclass
class StrategyCfg:
    total_laps:int=50
    compounds:tuple=("soft","medium","hard")
    sc_prob:float=0.08

def tyre_deg(c): return {"soft":0.22,"medium":0.16,"hard":0.11}.get(c,0.16)

def pit_loss(c): return {"soft":21.5,"medium":20.0,"hard":19.0}.get(c,20.0)

def lap_time_base(): return 95.0

def simulate_stint(laps, c, sc_prob, fuel):
    base = lap_time_base(); deg = tyre_deg(c); t=0.0
    for i in range(laps):
        sc = np.random.rand() < sc_prob
        lt = base + i*deg + 0.03*fuel
        if sc: lt *= 1.15
        t += lt; fuel=max(0,fuel-1.8)
    return t

def optimize_two_stop(cfg: StrategyCfg):
    best={"p1":0,"p2":0,"comp_seq":("medium","medium","medium"),"time":1e18}
    TL=cfg.total_laps
    for p1 in range(10, TL-20):
        for p2 in range(p1+8, TL-5):
            for c1 in cfg.compounds:
                for c2 in cfg.compounds:
                    for c3 in cfg.compounds:
                        t = simulate_stint(p1,c1,cfg.sc_prob,TL*1.8)
                        t += pit_loss(c2)
                        t += simulate_stint(p2-p1,c2,cfg.sc_prob,(p2-p1)*1.8)
                        t += pit_loss(c3)
                        t += simulate_stint(TL-p2,c3,cfg.sc_prob,(TL-p2)*1.8)
                        if t < best['time']:
                            best={"p1":p1,"p2":p2,"comp_seq":(c1,c2,c3),"time":float(t)}
    return best
