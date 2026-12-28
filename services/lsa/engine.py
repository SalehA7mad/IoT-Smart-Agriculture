"""LSA: FAO land evaluation classes + AHP (Saaty) + weighted linear combination."""
import json, numpy as np, pandas as pd
SCOPE, NAMES = "area", ["salinity", "pH", "texture", "temperature"]
# ECe threshold and % yield loss per dS/m: FAO-56 Table 23 (verify). temp/pH ranges are placeholders.
CROPS = {"wheat": (6.0, 7.1, (12, 22)), "barley": (8.0, 5.0, (12, 22)), "maize": (1.7, 12.0, (18, 30))}

def ahp(p):
    A = np.ones((4, 4))
    for (i, j), k in zip([(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)], ["ec_ph","ec_tx","ec_tp","ph_tx","ph_tp","tx_tp"]):
        v = p[k]; A[i, j] = v + 1 if v >= 0 else 1 / (1 - v); A[j, i] = 1 / A[i, j]
    val, vec = np.linalg.eig(A)
    m = val.real.argmax(); w = np.abs(vec[:, m].real)
    return w / w.sum(), (val[m].real - 4) / 3 / 0.90

def band(x, lo, hi, margin):
    return np.clip(1 - np.maximum(np.maximum(lo - x, x - hi), 0) / margin, 0, 1)

def view(px, site, p):
    c = px.copy(); w, cr = ahp(p); thr, slope, t = CROPS[p["crop"]]
    S = np.column_stack([np.clip(1 - slope * np.maximum(c.ec - thr, 0) / 100, 0, 1),
        band(c.ph, 6.0, 7.5, 1.5), band(c.clay_pct, 15, 35, 15), band(c.temp_c, *t, 8)])
    c["score"] = 100 * S @ w * (c.slope_pct <= p["max_slope"])
    c["suitability_class"] = np.select([c.score >= p["s1"], c.score >= p["s2"], c.score >= p["s3"]], ["S1","S2","S3"], "N")
    c["limiting_factor"] = np.where(c.slope_pct > p["max_slope"], "slope", np.array(NAMES)[((1 - S) * w).argmax(1)])
    c.loc[c.score >= 99.9, "limiting_factor"] = "none"
    area = c.groupby("suitability_class").area_ha.sum()
    mean = float(np.average(c.score, weights=c.area_ha))
    overall = "S1" if mean >= p["s1"] else "S2" if mean >= p["s2"] else "S3" if mean >= p["s3"] else "N"
    rec = dict(field_id="STUDY-AREA", crop_type=p["crop"], overall_suitability_score=round(mean, 1),
        suitability_class=overall, limiting_factors=c.limiting_factor.value_counts().index[:2].tolist(),
        zones_summary=[{"class": k, "area_percentage": round(100*v/area.sum(), 1)} for k, v in area.items()],
        expert_review_required=True, status="DRAFT_PENDING_REVIEW")
    return dict(cells=c, layers=["suitability_class", "score", "ec", "ph", "slope_pct"],
        metrics={"Mean score": mean, "S1+S2 (ha)": area.get("S1", 0) + area.get("S2", 0), "Not suitable (ha)": area.get("N", 0), "AHP consistency ratio": cr},
        tables={"AHP weights": pd.DataFrame({"criterion": NAMES, "weight": w.round(3)}), "Class areas (ha)": area.round(0).reset_index()},
        files={"lsa_recommendation.json": json.dumps(rec, indent=2), "lsa_pixels.csv": c.to_csv(index=False)},
        note="Weights are inconsistent (CR above 0.10): revise the AHP sliders." if cr > 0.1 else "")

TITLE = "Land suitability"
