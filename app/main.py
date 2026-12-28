import importlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd, streamlit as st, yaml
from app import components as ui
from app.i18n import ABOUT, ARABIC, ENGINEERING, SERVICES, SIMPLE, T, TEAM
from app.styles import bars, html, inject_css
from core import data, weather
from core.geo import pivots

st.set_page_config("Smart Agriculture Portal", page_icon="🌱", layout="wide")
S = st.session_state
for k, v in dict(page="services", svc="lsa", ar=True, dark=False, expert=False, menu=False).items():
    S.setdefault(k, v)
i = 0 if S.ar else 1
tr = lambda k: T[k][i]
inject_css(S.dark, S.ar)

def put(**kw): S.update(kw)
def btn(where, label, key, active=False, **change):
    where.button(label, key=f"b.{key}", type="primary" if active else "secondary", on_click=put, kwargs=change, width="stretch")

@st.cache_data(show_spinner=False)
def load(): return data.load()

engines = {k: importlib.import_module(f"services.{k}.engine") for k in SERVICES}

@st.cache_data(show_spinner=False)
def run(key, site, items):
    return engines[key].view(load(), site, {k: dict(v) if k == "_live" else v for k, v in items})

# Top bar
nav = st.columns([1.6, 1, 1, 1, 3.3, 1.2, .9, 1])
nav[0].markdown(f"### {tr('brand')}")
btn(nav[1], tr("about"), "about", S.page == "about", page="about", menu=False)
btn(nav[2], tr("services") + " ▾", "services", S.page == "services", page="services", menu=not S.menu)
btn(nav[3], tr("contact"), "contact", S.page == "contact", page="contact", menu=False)
if S.menu:
    for col, k in zip(nav[4].columns(3), SERVICES):
        btn(col, k.upper(), f"menu.{k}", S.svc == k, svc=k, menu=False)
btn(nav[5], tr("expert" if S.expert else "farmer"), "view", expert=not S.expert)
btn(nav[6], tr("lang"), "lang", ar=not S.ar)
btn(nav[7], tr("light" if S.dark else "dark"), "dark", dark=not S.dark)

if S.page == "about":
    html(f'<div class="page" dir="{"rtl" if S.ar else "ltr"}"><h2>{tr("brand")}</h2><p>{ABOUT[i]}</p></div>')
    st.stop()
if S.page == "contact":
    team = "".join(f'<div class="card">{n}</div>' for n in TEAM)
    html(f'<div class="page">The system designed under the supervision of<h2>Electronics Research Institute</h2><h3>Dr. Basma Mamdouh</h3><hr>Team work by Engineers<div class="cards">{team}</div></div>')
    st.stop()

key, px = S.svc, load()
engine, site, weather_result = engines[key], None, None
spec = yaml.safe_load(open(f"services/{key}/params.yaml"))
left, mid, right = st.columns([1.15, 2.9, 1.3], gap="small")

with left, st.container(key="left"):
    for k in SERVICES:
        btn(st, SERVICES[k][i], f"side.{k}", key == k, svc=k)
    st.markdown(f"**{tr('settings')}**")
    field_box = st.empty()
    mode = st.radio(tr("weather"), ["live", "manual"], index=1, format_func=tr, horizontal=True, key=f"w.{key}") if key != "lsa" else "manual"
    if S.expert:
        p = ui.params(key, spec)
    else:
        p = {k: v[4] for k, v in spec.items()}
        for k in SIMPLE[key]:
            _, label, lo, hi, default, _ = spec[k]
            text = ARABIC[k] if S.ar else label
            p[k] = st.selectbox(text, lo, key=f"s.{key}.{k}") if isinstance(lo, list) else st.slider(text, lo, hi, default, key=f"s.{key}.{k}")
    if engine.SCOPE == "field":
        sites = {s[0]: s for s in pivots(px, p["pivot_radius_m"])}
        site = sites[field_box.selectbox(tr("field"), list(sites))]
    if mode == "live":
        weather_result, error = weather.fetch_forecast()
        if error:
            st.caption(error)
        elif key == "vri":
            p["et0"], p["rain_mm"] = weather_result["et0_mm"] or p["et0"], weather_result["rain_7d_mm"]
        else:
            p["rain_mm"] = weather_result["rain_48h_mm"]
        if weather_result:
            st.caption(f"ET0 {weather_result['et0_mm']} mm · rain 48h {weather_result['rain_48h_mm']} mm")
    if key == "vri" and st.toggle(tr("sensors")):
        df, message = ui.readings(site[0])
        if message:
            st.caption(message)
        elif not df.empty:
            last = df[df.ts == df.groupby("node_id").ts.transform("max")]
            p["_live"] = tuple(sorted(last.groupby("node_id").vwc.mean().items()))
    st.button(tr("reset"), width="stretch", on_click=lambda: [S.pop(k) for k in list(S) if str(k).startswith((f"{key}.", f"s.{key}."))])

r = run(key, site, tuple(sorted(p.items())))
c, m = r["cells"], r["metrics"]

with mid, st.container(key="mid"):
    fmt = lambda v: v if isinstance(v, str) else f"{v:,.2f}" if abs(v) < 1 else f"{v:,.0f}"
    html('<div class="cards">' + "".join(f'<div class="card"><small>{n}</small><b>{fmt(v)}</b></div>' for n, v in m.items()) + "</div>")
    tabs = st.tabs([tr("map"), tr("tables")] + ([tr("feed")] if key == "vri" else []) + [tr("status")])
    with tabs[0]:
        layer = st.selectbox(tr("layer"), r["layers"], key=f"layer.{key}", format_func=lambda x: x.replace("_", " "))
        ui.show_map(r, layer, 11 if engine.SCOPE == "area" else 13.5)
        st.markdown(f"**{tr('area')}**")
        groups = c[layer] if c[layer].dtype.kind not in "fiu" else pd.cut(c[layer], 4)
        bars({str(k): v for k, v in c.groupby(groups, observed=True).area_ha.sum().items()})
    with tabs[1]:
        for name, table in r["tables"].items():
            st.markdown(f"**{name}**")
            html(table.to_html(index=False, escape=True))
    if key == "vri":
        with tabs[2]:
            st.fragment(lambda: ui.sensor_panel(*ui.readings(site[0])), run_every=10)()
    with tabs[-1]:
        html(pd.read_csv(f"services/{key}/features.csv").to_html(index=False, escape=True))

with right, st.container(key="right"):
    if key == "lsa":
        good = c.suitability_class.isin(["S1", "S2"]).mean()
        title = f"{m['Mean score']:.0f}/100"
        text = ("أغلب الأرض مناسبة؛ ابدأ بمناطق S1." if good > .5 else "الملاءمة محدودة؛ راجع العوامل المؤثرة.", "Most land is suitable; start with S1 areas." if good > .5 else "Suitability is limited; review the factors.")[i]
        factors = c.limiting_factor.value_counts().to_dict()
    elif key == "vrt":
        title = f"{m['Timing gate']} · {m['Total N (kg)']:,.0f} kg N"
        text = {"HOLD": ("أجّل التسميد بسبب المطر.", "Hold: rain is forecast."), "SPLIT": ("قسّم الجرعة على دفعتين.", "Split the dose into two passes."), "GO": ("يمكن التسميد الآن.", "Apply now.")}[m["Timing gate"]][i]
        factors = c.binding_term.value_counts().to_dict()
    else:
        water = m["Water (m3)"]
        title = f"{water:,.0f} m³"
        text = ("اروِ حسب خريطة القطاعات." if water else "لا حاجة للري الآن.", "Irrigate by the sector map." if water else "No irrigation needed now.")[i]
        factors = pd.Series(np.select([c.required_mm >= p["max_depth_mm"] - .01, c.required_mm > 0], ["infiltration limit", "water need"], "no irrigation")).value_counts().to_dict()
    st.markdown(f"**{tr('rec')}**")
    html(f'<div class="card" style="border-color:var(--acc)"><b>{title}</b>{text}</div>')
    if r["note"]:
        st.error(r["note"])
    a, b = st.tabs([tr("factors"), tr("eng")])
    with a:
        bars(factors)
    with b:
        formula, method = ENGINEERING[key]
        st.code(formula, language=None)
        st.caption(method[i])
    for name, content in r["files"].items():
        st.download_button(name, content, name, width="stretch")
    st.caption(tr("sim"))
