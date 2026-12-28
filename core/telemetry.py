import uuid, numpy as np, yaml
from core import data
from core.geo import pivots
from services.vri import engine
FARM = "FARM-001"

def topic(m):
    return f"farm/{FARM}/field/{m['field_id']}/node/{m['node_id']}/telemetry"

def nodes():
    """Same node IDs and positions the VRI page shows with default parameters."""
    px = data.load()
    p = {k: v[4] for k, v in yaml.safe_load(open("services/vri/params.yaml")).items()}
    return [n for s in pivots(px, p["pivot_radius_m"]) for n in engine.run(px, s, p)[1].to_dict("records")]

def message(node, ts):
    base = node["vwc"] + 0.025 * np.cos(ts.timestamp() / 86400 * 2 * np.pi / 4) + np.random.normal(0, 0.004)
    return dict(message_id=str(uuid.uuid4()), node_id=node["node_id"], field_id=node["pivot_id"], ts=ts.isoformat(),
        depth_cm=[15, 30, 60], vwc=[round(float(np.clip(base + k, 0.02, 0.6)), 3) for k in (-0.015, 0, 0.015)],
        battery_v=3.7, confidence=node["confidence"])

def error(m):
    missing = {"node_id", "ts", "depth_cm", "vwc", "confidence"} - set(m)
    if missing: return f"missing {sorted(missing)}"
    if len(m["vwc"]) != len(m["depth_cm"]) or not all(0.02 <= v <= 0.6 for v in m["vwc"]): return "vwc invalid or out of range"
