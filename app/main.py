import importlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd, streamlit as st, yaml
from app import components as ui
from app.styles import inject_css, render_hero, render_sidebar_brand
from core import data
from core.geo import pivots

SERVICE_DESCRIPTIONS = {
    "lsa": "Multi-criteria FAO land evaluation using Saaty AHP weights across salinity, pH, clay texture, temperature, and slope constraints.",
    "vri": "Center-pivot variable rate irrigation prescription combining soil-water balance, sensor assimilation, and sector speed/duty control.",
    "vrt": "Variable rate nitrogen prescription using outlier QA, ordinary kriging, zone N-balance, budget caps, and weather timing gates.",
}

st.set_page_config("Smart Agriculture Portal", page_icon="🌱", layout="wide")
inject_css()


@st.cache_data(show_spinner=False)
def _load_pixels():
    return data.load()


@st.cache_data(show_spinner=False)
def _load_params(key: str):
    return yaml.safe_load(open(f"services/{key}/params.yaml"))


@st.cache_data(show_spinner=False)
def _load_features(key: str):
    return pd.read_csv(f"services/{key}/features.csv")


@st.cache_data(show_spinner=False)
def _load_pivots(radius_m: float):
    return pivots(_load_pixels(), radius_m)


@st.cache_data(show_spinner=False)
def _run_view(key: str, site, params_items: tuple):
    p = {k: dict(v) if isinstance(v, tuple) else v for k, v in params_items}
    return engines[key].view(_load_pixels(), site, p)


px = _load_pixels()
version = pathlib.Path("VERSION").read_text().strip() if pathlib.Path("VERSION").exists() else "1.0"
engines = {
    d.parent.name: importlib.import_module(f"services.{d.parent.name}.engine")
    for d in sorted(pathlib.Path("services").glob("*/engine.py"))
}

with st.sidebar:
    render_sidebar_brand(version)
    st.markdown("**Service module**")
    key = st.radio(
        "Service",
        list(engines),
        format_func=lambda k: engines[k].TITLE,
        label_visibility="collapsed",
    )
    engine, site, site_box = engines[key], None, st.empty()
    if engine.SCOPE == "field":
        st.markdown("**Field & telemetry**")
    p = ui.params(key, _load_params(key))
    if engine.SCOPE == "field":
        sites = {s[0]: s for s in _load_pivots(p["pivot_radius_m"])}
        site = sites[site_box.selectbox("Field (pivot)", list(sites))]
    use_live = st.toggle("Use latest sensor readings") if key == "vri" else False
    if use_live:
        df, message = ui.readings(site[0])
        if message:
            st.caption(message)
        elif df is not None and not df.empty:
            last = df[df.ts == df.groupby("node_id").ts.transform("max")]
            p["_live"] = tuple(sorted(last.groupby("node_id").vwc.mean().to_dict().items()))

eyebrow = f"AREA-WIDE ANALYSIS · {len(px):,} PIXELS" if engine.SCOPE == "area" else f"FIELD PRESCRIPTION · {site[0]}"
render_hero(eyebrow, engine.TITLE, SERVICE_DESCRIPTIONS.get(key, ""))

params_items = tuple(sorted((k, tuple(v.items()) if isinstance(v, dict) else v) for k, v in p.items()))
r = _run_view(key, site, params_items)
if r["note"]:
    st.error(r["note"])

for col, (name, v) in zip(st.columns(len(r["metrics"])), r["metrics"].items()):
    col.metric(
        name,
        v if isinstance(v, str) else f"{v:,.2f}" if abs(v) < 1 else f"{v:,.0f}",
    )

tabs = st.tabs(
    ["Map", "Tables and why", "Features"] + (["Sensor feed"] if key == "vri" else [])
)
with tabs[0]:
    top_l, top_r = st.columns([1.4, 2.6])
    with top_l:
        layer = st.selectbox("Map layer", r["layers"], key=f"{key}.layer")
    with top_r:
        if r["files"]:
            st.markdown("<div style='height: 1.75rem'></div>", unsafe_allow_html=True)
            dl_cols = st.columns(len(r["files"]))
            for dcol, (name, content) in zip(dl_cols, r["files"].items()):
                dcol.download_button(
                    f"Export {name}", content, name, use_container_width=True
                )
    ui.show_map(r, layer, 11 if engine.SCOPE == "area" else 13.5)

with tabs[1]:
    for name, table in r["tables"].items():
        st.subheader(name)
        st.dataframe(table, hide_index=True, use_container_width=True)

with tabs[2]:
    feats = _load_features(key)
    working = int(feats["status"].astype(str).str.startswith("working").sum())
    planned = int((feats["status"].astype(str).str.startswith("planned")).sum())
    fc1, fc2, fc3 = st.columns(3)
    fc1.metric("Total features", f"{len(feats)}")
    fc2.metric("Working", f"{working}")
    fc3.metric("Planned", f"{planned}")
    st.dataframe(feats, hide_index=True, use_container_width=True)

if key == "vri":
    with tabs[3]:
        st.fragment(lambda: ui.sensor_panel(*ui.readings(site[0])), run_every=10)()
