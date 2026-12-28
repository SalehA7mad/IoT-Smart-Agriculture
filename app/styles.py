"""Theme CSS and lightweight HTML fragments for the Smart Agriculture Portal."""
import html
import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap');

:root {
    --agri-primary: #17698A;
    --agri-primary-dark: #104E68;
    --agri-emerald: #1E7A55;
    --agri-bg: #F4F7F5;
    --agri-surface: #FFFFFF;
    --agri-surface-alt: #EAF0EC;
    --agri-border: #D7E2DC;
    --agri-ink: #13211C;
    --agri-muted: #52665E;
    --agri-amber-bg: #FEF7E8;
    --agri-amber-border: #F2D399;
    --agri-amber-ink: #8A5300;
}

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--agri-ink);
}

.stApp {
    background-color: var(--agri-bg);
}

/* Main workspace spacing */
.main .block-container {
    padding-top: 2.2rem;
    padding-bottom: 2.5rem;
    max-width: 1320px;
}

/* Keep top bar subtle */
header[data-testid="stHeader"] {
    background: #F4F7F5;
    border-bottom: 1px solid rgba(215, 226, 220, 0.7);
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background-color: #EDF2EF;
    border-right: 1px solid var(--agri-border);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.25rem;
}

.agri-brand {
    background: linear-gradient(135deg, #134E5E 0%, #17698A 55%, #1E7A55 100%);
    color: #FFFFFF;
    border-radius: 14px;
    padding: 1rem 1.1rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 14px rgba(19, 78, 94, 0.16);
}

.agri-brand-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    margin-bottom: 0.35rem;
}

.agri-brand-title {
    font-size: 1.02rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: #FFFFFF;
    margin: 0;
}

.agri-version {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    background: rgba(255, 255, 255, 0.18);
    color: #FFFFFF;
    padding: 0.14rem 0.48rem;
    border-radius: 6px;
}

.agri-brand-sub {
    font-size: 0.78rem;
    color: rgba(255, 255, 255, 0.86);
    margin: 0;
    line-height: 1.35;
}

/* Radio service selector in sidebar */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 0.4rem;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: var(--agri-surface);
    border: 1px solid var(--agri-border);
    border-radius: 10px;
    padding: 0.5rem 0.7rem;
    transition: border-color 0.15s ease, box-shadow 0.15s ease, background-color 0.15s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    border-color: var(--agri-primary);
    background: #F9FCFA;
}

/* Professional workspace layout */
.main .block-container {
    max-width: 1380px;
    padding: 1.25rem 2rem 2.5rem;
}

section[data-testid="stSidebar"] {
    min-width: 290px;
    max-width: 320px;
    background: linear-gradient(180deg, #F7FAF8 0%, #EDF3EF 100%);
}

.agri-hero {
    border-left: 4px solid #17698A;
    background: linear-gradient(135deg, #FFFFFF 0%, #F7FAF8 100%);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.35rem;
    background: #EEF3F0;
    border-radius: 12px;
    padding: 0.35rem;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    padding: 0.65rem 1rem;
}

.stTabs [aria-selected="true"] {
    background: #FFFFFF;
    color: #104E68;
    box-shadow: 0 2px 8px rgba(19,33,28,.08);
}

button[kind="secondary"] {
    border-radius: 10px;
    border: 1px solid #C9D8D1;
}

/* Bilingual display support */
[data-testid="stAppViewContainer"]:has(.portal-ar) { direction: rtl; }

.stAlert { border-radius: 14px; }
div[data-testid="stNotification"] { border-radius: 14px; }

/* Sidebar form submit button */
section[data-testid="stSidebar"] button[kind="primaryFormSubmit"],
section[data-testid="stSidebar"] .stFormSubmitButton button {
    width: 100%;
    border-radius: 10px;
    font-weight: 600;
    padding: 0.55rem 1rem;
    box-shadow: 0 2px 8px rgba(23, 105, 138, 0.2);
}

/* Expanders */
details[data-testid="stExpander"] {
    background: var(--agri-surface);
    border: 1px solid var(--agri-border);
    border-radius: 10px;
    margin-bottom: 0.45rem;
}

/* Hero header */
.agri-hero {
    background: var(--agri-surface);
    border: 1px solid var(--agri-border);
    border-radius: 16px;
    padding: 1.25rem 1.45rem;
    margin-bottom: 0.9rem;
    box-shadow: 0 1px 4px rgba(19, 33, 28, 0.04);
}

.agri-eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--agri-emerald);
    margin-bottom: 0.3rem;
}

.agri-hero h1 {
    font-size: 1.75rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--agri-ink);
    margin: 0 0 0.3rem 0;
    line-height: 1.2;
}

.agri-hero-desc {
    font-size: 0.93rem;
    color: var(--agri-muted);
    margin: 0;
    line-height: 1.45;
}

.agri-sim-banner {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    background: var(--agri-amber-bg);
    border: 1px solid var(--agri-amber-border);
    color: var(--agri-amber-ink);
    border-radius: 10px;
    padding: 0.55rem 0.9rem;
    font-size: 0.84rem;
    font-weight: 500;
    margin-bottom: 1rem;
}

/* KPI metric cards */
div[data-testid="stMetric"] {
    background: var(--agri-surface);
    border: 1px solid var(--agri-border);
    border-radius: 14px;
    padding: 0.95rem 1.1rem;
    box-shadow: 0 1px 4px rgba(19, 33, 28, 0.04);
    transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-1px);
    border-color: #B8CBC1;
    box-shadow: 0 4px 12px rgba(19, 33, 28, 0.07);
}

div[data-testid="stMetricLabel"] {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--agri-muted);
}

div[data-testid="stMetricValue"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-variant-numeric: tabular-nums;
    font-size: 1.65rem;
    font-weight: 700;
    color: var(--agri-ink);
}

/* Tabs */
button[data-baseweb="tab"] {
    font-weight: 600;
    font-size: 0.92rem;
    padding: 0.6rem 0.9rem;
}

/* DeckGL & Dataframe containers */
div[data-testid="stDeckGlJsonChart"],
div[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid var(--agri-border);
    background: var(--agri-surface);
}

/* Legend chips */
.agri-legend {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.85rem;
    background: var(--agri-surface);
    border: 1px solid var(--agri-border);
    border-radius: 10px;
    padding: 0.5rem 0.85rem;
    margin-bottom: 0.65rem;
    font-size: 0.82rem;
    color: var(--agri-muted);
}

.agri-legend-item {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-weight: 500;
    color: var(--agri-ink);
}

.agri-swatch {
    width: 11px;
    height: 11px;
    border-radius: 3px;
    display: inline-block;
}

/* HTML tables avoid a separate dataframe runtime dependency */
.agri-data-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    overflow: hidden;
    background: #FFFFFF;
    border: 1px solid #D7E2DC;
    border-radius: 12px;
    font-size: 0.88rem;
}
.agri-data-table th {
    background: #EDF3EF;
    color: #52665E;
    padding: 0.75rem;
    text-align: right;
    border-bottom: 1px solid #D7E2DC;
}
.agri-data-table td {
    padding: 0.7rem 0.75rem;
    border-bottom: 1px solid #EDF2EF;
}
.agri-data-table tr:last-child td { border-bottom: none; }
.agri-data-table tr:hover td { background: #F8FBF9; }

/* Download buttons */
div[data-testid="stDownloadButton"] button {
    border-radius: 10px;
    border: 1px solid var(--agri-border);
    background: var(--agri-surface);
    font-weight: 600;
    color: var(--agri-primary-dark);
}

div[data-testid="stDownloadButton"] button:hover {
    border-color: var(--agri-primary);
    background: #F0F7FA;
}
</style>
"""


def inject_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_sidebar_brand(version: str):
    v = html.escape(version.strip())
    st.markdown(
        f"""
        <div class="agri-brand">
            <div class="agri-brand-top">
                <span class="agri-brand-title">Smart Agriculture Portal</span>
                <span class="agri-version">v{v}</span>
            </div>
            <p class="agri-brand-sub">Precision Agronomy · Spatial Prescriptions &amp; IoT Telemetry</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(eyebrow: str, title: str, description: str):
    st.markdown(
        f"""
        <div class="agri-hero">
            <div class="agri-eyebrow">{html.escape(eyebrow)}</div>
            <h1>{html.escape(title)}</h1>
            <p class="agri-hero-desc">{html.escape(description)}</p>
        </div>
        <div class="agri-sim-banner">
            <span>&#9888;&#65039;</span>
            <span><strong>Simulated data notice:</strong> Soil, weather, sensors, and field sites are simulated for evaluation and demonstration — not for operational field use.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_suitability_legend():
    st.markdown(
        """
        <div class="agri-legend">
            <span>Suitability classes:</span>
            <span class="agri-legend-item"><span class="agri-swatch" style="background:#1A7A3E;"></span>S1 Highly suitable</span>
            <span class="agri-legend-item"><span class="agri-swatch" style="background:#6BB344;"></span>S2 Moderately suitable</span>
            <span class="agri-legend-item"><span class="agri-swatch" style="background:#E6A82E;"></span>S3 Marginally suitable</span>
            <span class="agri-legend-item"><span class="agri-swatch" style="background:#C2463A;"></span>N Not suitable</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
