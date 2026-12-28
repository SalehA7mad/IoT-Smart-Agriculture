import importlib, yaml
from core import data
from core.geo import pivots
px = data.load()

def go(k, **over):
    p = {n: v[4] for n, v in yaml.safe_load(open(f"services/{k}/params.yaml")).items()} | over
    return importlib.import_module(f"services.{k}.engine").view(px, pivots(px, 400)[0], p)

def test_lsa():
    r = go("lsa")
    assert r["cells"].score.between(0, 100).all()
    assert abs(r["tables"]["AHP weights"].weight.sum() - 1) < .01

def test_vrt():
    assert go("vrt")["cells"].n_rate.between(0, 220).all()
    assert go("vrt", rain_mm=40)["metrics"]["Timing gate"] == "HOLD"
    c = go("vrt", budget_kg=1000)["cells"]
    assert (c.n_rate * c.area_ha).sum() <= 1000.1
