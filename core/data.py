"""Shared layers for all services. Everything except geometry and IDs is SIMULATED."""
import numpy as np, pandas as pd

def load():
    px = pd.read_csv("data/area_pixels_100m.csv")
    x, y = px.center_e_m - 240000, px.center_n_m - 3337000
    w = lambda a, b: np.sin(x / a) * np.cos(y / b)
    px["ec"] = np.clip(4 + 4 * w(2100, 1700), 0.5, 12)
    px["ph"] = 7.6 + 0.7 * w(1500, 2600)
    px["temp_c"] = 19 + 3 * w(5000, 6000)
    px["clay_pct"] = 20 + 14 * w(1900, 2300)
    px["slope_pct"] = 9 * np.abs(w(1300, 1100))
    return px

def samples(cells, field_id, n):
    s = cells.sample(min(n, len(cells)), random_state=1).copy()
    r = np.random.default_rng(1)
    s["sample_id"] = [f"S-{field_id[3:]}-{i+1:02d}" for i in range(len(s))]
    s["no3_kg_ha"] = np.clip(25 + 15 * np.sin(s.center_e_m / 250) + r.normal(0, 4, len(s)), 3, 60)
    return s[["sample_id", "pixel_id", "tile_id", "center_e_m", "center_n_m", "lon", "lat", "no3_kg_ha"]]
