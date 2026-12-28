"""VRI engine (VRI_Center_Pivot.pdf s3.3 and s5.4). Soil, weather and sensors are SIMULATED."""
import numpy as np, pandas as pd
from core.geo import kmeans1d

FC = 0.24  # field capacity, placeholder





def run(px, pivot, p):
    pid, e, n = pivot
    c = px[np.hypot(px.center_e_m - e, px.center_n_m - n) <= p["pivot_radius_m"]].copy()
    c["awc"] = 0.11 + 0.04 * np.sin(c.center_e_m / 230) * np.cos(c.center_n_m / 310)  # m3/m3
    z = kmeans1d(c.awc.to_numpy(), int(p["zones"]))
    c["zone_id"] = [f"{pid}-Z{i+1:02d}" for i in z]
    taw = c.awc * p["root_depth_m"] * 1000
    etc = p["kc"] * p["et0"]
    d = np.minimum(p["days"] * etc, taw)
    nodes = []
    for i, (zid, g) in enumerate(c.groupby("zone_id")):
        s = g.iloc[len(g) // 2]
        obs = min(d[s.name] * (1 + 0.15 * np.sin(i + 1)), taw[s.name])
        live = p.get("_live", {}).get(f"N-{pid[3:]}-{i+1:02d}")
        if live is not None: obs = float(np.clip((FC - live) * p["root_depth_m"] * 1000, 0, taw[s.name]))
        conf = round(0.93 - 0.1 * (i % 3), 2)
        vwc = round(float(FC - obs / (p["root_depth_m"] * 1000)), 3)
        nodes.append(dict(node_id=f"N-{pid[3:]}-{i+1:02d}", pivot_id=pid, zone_id=zid,
            pixel_id=s.pixel_id, tile_id=s.tile_id, lat=s.lat, lon=s.lon, vwc=vwc, confidence=conf))
        if conf >= p["min_conf"]:
            v = p["model_sigma"] ** 2
            gain = conf * v / (v + p["sensor_sigma"] ** 2)
            m = c.zone_id == zid
            d[m] = np.clip(d[m] + gain * (obs - d[s.name]), 0, taw[m])
    rain = p["rain_mm"] * 0.8
    need = d + etc * p["horizon"] - rain > p["mad"] * taw
    nir = np.where(need, np.maximum(0, d - p["target_frac"] * taw - rain), 0)
    depth = np.minimum(nir / p["efficiency"], p["max_depth_mm"])
    c["taw_mm"], c["depletion_mm"], c["required_mm"] = taw, d, depth
    ang = np.degrees(np.arctan2(c.center_e_m - e, c.center_n_m - n)) % 360
    c["sector"] = (ang // 30).astype(int) * 30
    top = c.groupby("sector").required_mm.transform("max")
    c["speed_pct"] = np.clip(100 * p["base_depth_mm"] / top.where(top > 0), p["min_speed_pct"], 100).fillna(100)
    dmax = p["base_depth_mm"] * 100 / c.speed_pct
    duty = np.minimum(c.required_mm / dmax, 1)
    duty = np.where(duty < p["min_duty"] / 2, 0, np.maximum(duty, p["min_duty"]))
    c["duty"], c["applied_mm"] = duty, duty * dmax
    return c, pd.DataFrame(nodes)

def kpis(c):
    a = c.area_ha.sum()
    used = (c.applied_mm * c.area_ha).sum()
    uni = c.required_mm.max() * c.area_ha.sum()
    return {"Area (ha)": a, "Water (m3)": used * 10,
            "Saved vs uniform (%)": 100 * (1 - used / uni) if uni else 0.0,
            "Depth error MAE (mm)": (c.applied_mm - c.required_mm).abs().mean()}

SCOPE = "field"
def view(px, site, p):
    c, nodes = run(px, site, p)
    return dict(cells=c, layers=["applied_mm", "required_mm", "depletion_mm", "taw_mm", "duty", "speed_pct"],
        points=nodes, metrics=kpis(c), tables={"Zones": c.groupby("zone_id")[["depletion_mm", "applied_mm", "duty"]].mean().round(2).reset_index(), "Sensors": nodes},
        files={f"rx_{site[0]}.csv": c.to_csv(index=False)}, note="")

TITLE = "Variable rate irrigation"
