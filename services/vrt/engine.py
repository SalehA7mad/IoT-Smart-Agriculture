"""VRT fertiliser (Service 2 document): QA, kriging, zones, N balance, constraints, gate, Rx."""
import json, numpy as np
from core.data import samples
from core.geo import kmeans1d
SCOPE = "field"

def krige(xy, z, grid, rng):
    g = lambda a, b: 1 - np.exp(-3 * np.linalg.norm(a[:, None] - b[None], axis=2) / rng)
    n = len(z); A = np.ones((n+1, n+1)); A[:n, :n] = g(xy, xy); A[n, n] = 0
    b = np.ones((n+1, len(grid))); b[:n] = g(xy, grid)
    lam = np.linalg.solve(A, b)
    return lam[:n].T @ z, (lam * b).sum(0)

def view(px, site, p):
    fid, e, n = site
    c = px[np.hypot(px.center_e_m-e, px.center_n_m-n) <= p["pivot_radius_m"]].copy()
    s = samples(c, fid, int(p["n_samples"]))
    dev = (s.no3_kg_ha - s.no3_kg_ha.median()).abs()
    s["qa_ok"] = 0.6745 * dev / (dev.median() or 1) <= p["z_max"]
    ok = s[s.qa_ok]; cols = ["center_e_m", "center_n_m"]
    c["no3_kg_ha"], c["kriging_var"] = krige(ok[cols].to_numpy(float), ok.no3_kg_ha.to_numpy(), c[cols].to_numpy(float), p["range_m"])
    z = kmeans1d(c.no3_kg_ha.to_numpy(), int(p["zones"]))
    c["zone_id"] = [f"{fid}-N{i+1:02d}" for i in z]
    need = lambda soil: (p["yield_t"]*p["n_per_t"] - soil - p["mineral_n"]) / p["nue"]
    raw = need(c.groupby("zone_id").no3_kg_ha.transform("mean"))
    c["n_rate"] = raw.clip(p["min_rate"], p["max_rate"])
    c["binding_term"] = np.select([raw < p["min_rate"], raw > p["max_rate"]], ["minimum rate", "maximum rate"], "N balance")
    total = (c.n_rate*c.area_ha).sum()
    if total > p["budget_kg"]:
        c["n_rate"] *= p["budget_kg"]/total; c["binding_term"] = "budget"
    c["uan_l_ha"] = c.n_rate / (p["uan_n"]*p["density"])
    gate = "HOLD" if p["rain_mm"] > p["rain_hold"] else "SPLIT" if c.n_rate.max() > p["split_above"] else "GO"
    used = (c.n_rate*c.area_ha).sum()
    uniform = float(np.clip(need(c.no3_kg_ha.mean()), p["min_rate"], p["max_rate"])) * c.area_ha.sum()
    features = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [r.lon, r.lat]},
        "properties": {"pixel_id": r.pixel_id, "zone_id": r.zone_id, "n_kg_ha": round(r.n_rate, 1), "uan_l_ha": round(r.uan_l_ha, 1)}} for r in c.itertuples()]
    return dict(cells=c, layers=["n_rate", "uan_l_ha", "no3_kg_ha", "kriging_var"], points=s,
        metrics={"Total N (kg)": used, "Uniform N (kg)": uniform, "Change vs uniform (%)": 100*(used/uniform-1) if uniform else 0.0, "Timing gate": gate},
        tables={"Zones": c.groupby(["zone_id", "binding_term"])[["no3_kg_ha", "n_rate", "uan_l_ha"]].mean().round(1).reset_index(), "Soil samples": s},
        files={f"rx_{fid}.csv": c.to_csv(index=False), f"rx_{fid}.geojson": json.dumps({"type": "FeatureCollection", "features": features})},
        note="Gate is HOLD: do not apply." if gate == "HOLD" else "")

TITLE = "Variable rate fertiliser"
