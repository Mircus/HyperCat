"""Run all HCDS v0.2 mathematical fixtures independently of HyperCat imports."""
import json
from dataclasses import asdict, is_dataclass
from . import horizontal, spans, rewrites, trees, homotopy_pullback, nerve


def normalize(o):
    if is_dataclass(o): return asdict(o)
    if isinstance(o,tuple): return [normalize(x) for x in o]
    if isinstance(o,dict): return {str(k): normalize(v) for k,v in o.items()}
    if isinstance(o,list): return [normalize(x) for x in o]
    return o


def run():
    return {m.__name__.split('.')[-1]:normalize(m.demo()) for m in
            (horizontal, spans, rewrites, trees, homotopy_pullback, nerve)}

if __name__ == '__main__':
    print(json.dumps(run(),indent=2))
