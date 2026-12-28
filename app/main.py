import importlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd, streamlit as st, yaml
from app import components as ui
from app.i18n import AR, EN, t
from app.styles import inject_css, render_hero, render_sidebar_brand
from core import data, weather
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
    lang = st.radio(t(AR, "language") if "lang" not in st.session_state else t(st.session_state.lang, "language"), [AR, EN], format_func=lambda x: x, horizontal=True, key="portal_language")
    st.session_state.lang = lang
    tr = lambda key_name: t(lang, key_name)
    view_mode = st.radio("واجهة العرض / View", [tr("simple"), tr("expert")], horizontal=True)
    expert = view_mode == tr("expert")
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
    if expert:
        p = ui.params(key, _load_params(key))
        weather_mode = t(lang, "weather_manual")
    else:
        spec = _load_params(key)
        p = ui.simple_params(key, spec, lang)
        weather_mode = st.radio(
            tr("weather_live") if key in ("vri", "vrt") else tr("weather_manual"),
            [tr("weather_live"), tr("weather_manual")], horizontal=True,
            key=f"{key}.weather_mode",
        )
    if engine.SCOPE == "field":
        sites = {s[0]: s for s in _load_pivots(p["pivot_radius_m"])}
        site = sites[site_box.selectbox("Field (pivot)", list(sites))]
    weather_result = None
    if key in ("vri", "vrt"):
        if weather_mode == tr("weather_live"):
            with st.spinner(tr("live_data") + "..."):
                weather_result, weather_error = weather.fetch_forecast()
            if weather_error:
                st.caption(weather_error)
            elif weather_result:
                if key == "vri":
                    p["et0"] = weather_result["et0_mm"] or p["et0"]
                    p["rain_mm"] = weather_result["rain_7d_mm"]
                else:
                    p["rain_mm"] = weather_result["rain_48h_mm"]
                st.caption(f"{tr('live_data')}: ET0={weather_result['et0_mm']} mm, rain 48h={weather_result['rain_48h_mm']} mm")
        else:
            st.caption(tr("live_unavailable"))
    use_live = st.toggle("Use latest sensor readings") if key == "vri" else False
    if use_live:
        df, message = ui.readings(site[0])
        if message:
            st.caption(message)
        elif df is not None and not df.empty:
            last = df[df.ts == df.groupby("node_id").ts.transform("max")]
            p["_live"] = tuple(sorted(last.groupby("node_id").vwc.mean().to_dict().items()))

eyebrow = f"{'تحليل مساحة المزرعة' if lang == AR else 'AREA-WIDE ANALYSIS'} · {len(px):,}" if engine.SCOPE == "area" else f"{'وصية الحقل' if lang == AR else 'FIELD PRESCRIPTION'} · {site[0]}"
render_hero(eyebrow, engine.TITLE, SERVICE_DESCRIPTIONS.get(key, "") if expert else {
    "lsa": "اعرف أقرب محاصيل مناسبة لأرضك والعائق الرئيسي بوضوح." if lang == AR else "Find the best crop for this land and the main limiting factor.",
    "vri": "احصل على كمية الري المقترحة بالحقل وبحسب حالة التربة والطقس." if lang == AR else "Get the field irrigation amount based on soil state and weather.",
    "vrt": "اعرف هل التسميد مناسب الآن أو يحتاج تأجيلًا أو تقسيم الجرعة." if lang == AR else "Know whether to apply, hold, or split the fertiliser dose.",
}[key])

params_items = tuple(sorted((k, tuple(v.items()) if isinstance(v, dict) else v) for k, v in p.items()))
r = _run_view(key, site, params_items)
if r["note"]:
    st.error(r["note"])

ui.recommendation_card(key, r, lang, weather_result)

if not expert:
    st.caption(tr("simulated_data") if key == "lsa" or key == "vrt" else tr("simulated_data"))

for col, (name, v) in zip(st.columns(len(r["metrics"]), gap="small"), r["metrics"].items()):
    col.metric(
        name,
        v if isinstance(v, str) else f"{v:,.2f}" if abs(v) < 1 else f"{v:,.0f}",
    )

tabs = st.tabs(
    [tr("map"), tr("why"), tr("features")] + ([tr("sensor_feed")] if key == "vri" else [])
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
        st.markdown(
            table.to_html(index=False, escape=True, classes="agri-data-table"),
            unsafe_allow_html=True,
        )

with tabs[2]:
    feats = _load_features(key)
    working = int(feats["status"].astype(str).str.startswith("working").sum())
    planned = int((feats["status"].astype(str).str.startswith("planned")).sum())
    fc1, fc2, fc3 = st.columns(3)
    fc1.metric("Total features", f"{len(feats)}")
    fc2.metric("Working", f"{working}")
    fc3.metric("Planned", f"{planned}")
    st.markdown(
        feats.to_html(index=False, escape=True, classes="agri-data-table"),
        unsafe_allow_html=True,
    )

if key == "vri":
    with tabs[3]:
        st.fragment(lambda: ui.sensor_panel(*ui.readings(site[0])), run_every=10)()
