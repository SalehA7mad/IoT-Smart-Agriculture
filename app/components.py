import json, pathlib, pandas as pd, pydeck as pdk, streamlit as st
PALETTE = {"S1": [26,122,62,200], "S2": [130,180,70,200], "S3": [230,180,50,200], "N": [180,70,50,200]}

def params(key, spec):
    p = {}
    with st.form(key):
        for group in dict.fromkeys(v[0] for v in spec.values()):
            with st.expander(group):
                for k, (g, label, lo, hi, dflt, status) in spec.items():
                    if g != group: continue
                    kw = dict(key=f"{key}.{k}", help=f"Value status: {status}")
                    p[k] = st.selectbox(label, lo, **kw) if isinstance(lo, list) else st.slider(label, lo, hi, dflt, **kw)
        st.form_submit_button("Run analysis", type="primary")
    return p

def show_map(r, layer, zoom):
    c = r["cells"]
    if c[layer].dtype.kind in "fiu":
        lo, span = c[layer].min(), (c[layer].max() - c[layer].min()) or 1
        color = [[int(225-200*t), int(235-130*t), 220, 190] for t in (c[layer]-lo)/span]
    else:
        color = [PALETTE[v] for v in c[layer]]
        st.caption("Dark green S1, light green S2, amber S3, red N.")
    d = c[["pixel_id", "tile_id", layer]].assign(color=color, polygon=[[[x-.00052,y-.00045],[x+.00052,y-.00045],[x+.00052,y+.00045],[x-.00052,y+.00045]] for x, y in zip(c.lon, c.lat)])
    layers = [pdk.Layer("GeoJsonLayer", json.loads(pathlib.Path("data/area_tiles_1km.geojson").read_text()), filled=False, get_line_color=[110]*3, line_width_min_pixels=1),
              pdk.Layer("PolygonLayer", d, get_polygon="polygon", get_fill_color="color", stroked=False, pickable=True)]
    if "points" in r:
        layers.append(pdk.Layer("ScatterplotLayer", r["points"], get_position="[lon, lat]", get_radius=25, get_fill_color=[30]*3))
    st.pydeck_chart(pdk.Deck(layers=layers, map_style="light", tooltip={"text": "{pixel_id}\n{tile_id}\n" + layer + ": {" + layer + "}"},
        initial_view_state=pdk.ViewState(latitude=c.lat.mean(), longitude=c.lon.mean(), zoom=zoom)))

def readings(field_id):
    """Return (frame, error). Frame is None without a database."""
    from core import db
    if not db.URL: return None, "Set DATABASE_URL to see sensor data."
    try:
        return pd.DataFrame(db.recent(field_id), columns=["node_id", "ts", "depth_cm", "vwc"]), None
    except Exception:
        return None, "Cannot reach the database. Check DATABASE_URL and that the Supabase project is not paused."

def sensor_panel(df, message):
    if message or df.empty: return st.info(message or "No readings yet. Run the simulator.")
    age = (pd.Timestamp.now(tz="UTC") - df.ts.max()).total_seconds() / 60
    st.metric("Feed status (simulated)", "Live" if age < 2 else "Stale" if age < 120 else "Offline", f"last reading {age:.0f} min ago", delta_color="off")
    st.line_chart(df.pivot_table(index="ts", columns="node_id", values="vwc"))
