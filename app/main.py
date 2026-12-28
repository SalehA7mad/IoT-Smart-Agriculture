import importlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd, streamlit as st, yaml
from app import components as ui
from core import data
from core.geo import pivots

st.set_page_config("Smart Agriculture Portal", layout="wide")
px = st.cache_data(data.load)()
engines = {d.parent.name: importlib.import_module(f"services.{d.parent.name}.engine") for d in sorted(pathlib.Path("services").glob("*/engine.py"))}
with st.sidebar:
    key = st.radio("Service", list(engines), format_func=lambda k: engines[k].TITLE)
    engine, site, site_box = engines[key], None, st.empty()
    p = ui.params(key, yaml.safe_load(open(f"services/{key}/params.yaml")))
    if engine.SCOPE == "field":
        sites = {s[0]: s for s in pivots(px, p["pivot_radius_m"])}
        site = sites[site_box.selectbox("Field (pivot)", list(sites))]
    df, message = ui.readings(site[0]) if key == "vri" else (None, None)
    if df is not None and not df.empty and st.toggle("Use latest sensor readings"):
        last = df[df.ts == df.groupby("node_id").ts.transform("max")]
        p["_live"] = last.groupby("node_id").vwc.mean().to_dict()

st.title(engine.TITLE)
st.warning("Soil, weather, sensors and field sites are simulated. Not for field use.")
r = engine.view(px, site, p)
if r["note"]: st.error(r["note"])
for col, (name, v) in zip(st.columns(len(r["metrics"])), r["metrics"].items()):
    col.metric(name, v if isinstance(v, str) else f"{v:,.2f}" if abs(v) < 1 else f"{v:,.0f}")
tabs = st.tabs(["Map", "Tables and why", "Features"] + (["Sensor feed"] if key == "vri" else []))
with tabs[0]:
    ui.show_map(r, st.selectbox("Map layer", r["layers"], key=f"{key}.layer"), 11 if engine.SCOPE == "area" else 13.5)
    for name, content in r["files"].items():
        st.download_button(f"Download {name}", content, name)
with tabs[1]:
    for name, table in r["tables"].items():
        st.subheader(name); st.dataframe(table, hide_index=True)
with tabs[2]:
    st.dataframe(pd.read_csv(f"services/{key}/features.csv"), hide_index=True)
if key == "vri":
    with tabs[3]: st.fragment(lambda: ui.sensor_panel(*ui.readings(site[0])), run_every=10)()
