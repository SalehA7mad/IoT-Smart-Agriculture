import json, pathlib, pandas as pd, pydeck as pdk, streamlit as st
from app.styles import render_suitability_legend

PALETTE = {
    "S1": [26, 122, 62, 205],
    "S2": [107, 179, 68, 205],
    "S3": [230, 168, 46, 205],
    "N": [194, 70, 58, 205],
}


def params(key, spec):
    p = {}
    with st.form(key):
        groups = list(dict.fromkeys(v[0] for v in spec.values()))
        for idx, group in enumerate(groups):
            with st.expander(group, expanded=(idx == 0)):
                for k, (g, label, lo, hi, dflt, status) in spec.items():
                    if g != group:
                        continue
                    kw = dict(key=f"{key}.{k}", help=f"Value status: {status}")
                    p[k] = (
                        st.selectbox(label, lo, **kw)
                        if isinstance(lo, list)
                        else st.slider(label, lo, hi, dflt, **kw)
                    )
        st.form_submit_button("Run analysis", type="primary", use_container_width=True)
    return p


def _numeric_color(t):
    # Warm sand -> emerald -> deep hydro teal
    if t < 0.5:
        u = t * 2
        return [int(232 - 188 * u), int(238 - 88 * u), int(218 - 108 * u), 195]
    u = (t - 0.5) * 2
    return [int(44 - 25 * u), int(150 - 58 * u), int(110 + 18 * u), 215]


def show_map(r, layer, zoom):
    c = r["cells"]
    if c[layer].dtype.kind in "fiu":
        lo, hi = float(c[layer].min()), float(c[layer].max())
        span = (hi - lo) or 1.0
        color = [_numeric_color(float(v - lo) / span) for v in c[layer]]
        st.caption(
            f"Layer **{layer}** range: `{lo:,.2f}` (sand) to `{hi:,.2f}` (deep teal)."
        )
    else:
        color = [PALETTE[v] for v in c[layer]]
        render_suitability_legend()

    d = c[["pixel_id", "tile_id", layer]].assign(
        color=color,
        polygon=[
            [
                [x - 0.00052, y - 0.00045],
                [x + 0.00052, y - 0.00045],
                [x + 0.00052, y + 0.00045],
                [x - 0.00052, y + 0.00045],
            ]
            for x, y in zip(c.lon, c.lat)
        ],
    )
    layers = [
        pdk.Layer(
            "GeoJsonLayer",
            json.loads(pathlib.Path("data/area_tiles_1km.geojson").read_text()),
            filled=False,
            get_line_color=[115, 132, 124, 150],
            line_width_min_pixels=1,
        ),
        pdk.Layer(
            "PolygonLayer",
            d,
            get_polygon="polygon",
            get_fill_color="color",
            stroked=False,
            pickable=True,
        ),
    ]
    if "points" in r:
        layers.append(
            pdk.Layer(
                "ScatterplotLayer",
                r["points"],
                get_position="[lon, lat]",
                get_radius=30,
                get_fill_color=[23, 105, 138, 240],
                get_line_color=[255, 255, 255, 240],
                stroked=True,
                line_width_min_pixels=2,
            )
        )
    st.pydeck_chart(
        pdk.Deck(
            layers=layers,
            map_style="light",
            tooltip={
                "text": "{pixel_id}\n{tile_id}\n" + layer + ": {" + layer + "}",
                "style": {
                    "backgroundColor": "#13211C",
                    "color": "#F4F7F5",
                    "borderRadius": "8px",
                    "fontSize": "12px",
                },
            },
            initial_view_state=pdk.ViewState(
                latitude=c.lat.mean(), longitude=c.lon.mean(), zoom=zoom
            ),
        ),
        use_container_width=True,
    )


def readings(field_id):
    """Return (frame, error). Frame is None without a database."""
    from core import db

    if not db.URL:
        return None, "Set DATABASE_URL to see sensor data."
    try:
        return (
            pd.DataFrame(
                db.recent(field_id), columns=["node_id", "ts", "depth_cm", "vwc"]
            ),
            None,
        )
    except Exception:
        return (
            None,
            "Cannot reach the database. Check DATABASE_URL and that the Supabase project is not paused.",
        )


def sensor_panel(df, message):
    if message or df.empty:
        return st.info(message or "No readings yet. Run the simulator.")
    latest_ts = df.ts.max()
    age = (pd.Timestamp.now(tz="UTC") - latest_ts).total_seconds() / 60
    status = "Live" if age < 2 else "Stale" if age < 120 else "Offline"
    latest = df[df.ts == df.groupby("node_id").ts.transform("max")]

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Feed status (simulated)",
        status,
        f"last reading {age:.0f} min ago",
        delta_color="off",
    )
    c2.metric(
        "Active sensor nodes",
        f"{df['node_id'].nunique()}",
        f"{df['depth_cm'].nunique()} sensor depths",
        delta_color="off",
    )
    c3.metric(
        "Mean VWC (m³/m³)",
        f"{latest['vwc'].mean():.3f}",
        "latest profile average",
        delta_color="off",
    )

    st.line_chart(df.pivot_table(index="ts", columns="node_id", values="vwc"))
    with st.expander("Latest node readings (simulated)"):
        st.dataframe(
            latest.sort_values(["node_id", "depth_cm"]),
            hide_index=True,
            use_container_width=True,
        )
