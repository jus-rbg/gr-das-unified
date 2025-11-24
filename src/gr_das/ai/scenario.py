from dataclasses import dataclass,asdict
import random, json
from pathlib import Path
@dataclass
class ScenarioConfig: laps:int=15; base_grip:float=1.0; weather:str='clear'; safety_car_prob:float=0.05; tyre_compound:str='medium'; fuel_load:float=30.0

def run_monte_carlo(n:int,cfg:ScenarioConfig):
    def mods(weather): return {'clear':(1.0,1.0),'hot':(0.98,1.15),'wet':(0.9,0.9)}.get(weather,(1.0,1.0))
    gk,dk=mods(cfg.weather); grip=cfg.base_grip*gk; deg=0.02*dk; fuel=cfg.fuel_load; base=95.0; wear=0.0; out=[]
    for _ in range(n):
        sc = random.random() < cfg.safety_car_prob
        lt = base/max(0.7, grip-0.1*wear) + 0.03*fuel
        if sc: lt *= 1.2
        out.append(lt); wear += deg; fuel=max(0.0,fuel-1.8)
    return out

def save_scenario_results(path:str,samples):
    s=sorted(samples); rep={'n':len(s),'mean':sum(s)/len(s),'p10':s[int(0.1*len(s))],'p50':s[int(0.5*len(s))],'p90':s[int(0.9*len(s))]}; Path(path).write_text(json.dumps(rep,indent=2)); return rep
