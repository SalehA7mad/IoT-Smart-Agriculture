import pandas as pd, yaml
from services.vri import engine
from core.geo import pivots
px = pd.read_csv("data/area_pixels_100m.csv")
p = {k: v[4] for k, v in yaml.safe_load(open("services/vri/params.yaml")).items()}

def test_ids_and_limits():
    assert px.pixel_id.is_unique
    c, n = engine.run(px, pivots(px, 400)[0], p)
    assert set(n.pixel_id) <= set(px.pixel_id) and n.node_id.is_unique
    assert c.required_mm.between(0, p["max_depth_mm"]).all()

def test_heavy_rain_means_no_water():
    c, _ = engine.run(px, pivots(px, 400)[0], {**p, "rain_mm": 200})
    assert c.applied_mm.sum() == 0
