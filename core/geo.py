import numpy as np

def pivots(px, radius, n=4):
    """Simulated pivot sites fully inside the area."""
    full = px[px.inside_fraction == 1]
    out = []
    for r in full.iloc[::97].itertuples():
        d = np.hypot(px.center_e_m - r.center_e_m, px.center_n_m - r.center_n_m)
        far = all(np.hypot(r.center_e_m - e, r.center_n_m - m) > 2500 for _, e, m in out)
        if far and (px[d <= radius + 100].inside_fraction == 1).all() and (d <= radius).sum() > 10:
            out.append((f"PV-{len(out)+1:03d}", r.center_e_m, r.center_n_m))
        if len(out) == n: break
    return out

def kmeans1d(x, k):
    c = np.quantile(x, (np.arange(k) + .5) / k)
    for _ in range(30):
        z = np.abs(x[:, None] - c).argmin(1)
        c = np.array([x[z == i].mean() if (z == i).any() else c[i] for i in range(k)])
    return z
