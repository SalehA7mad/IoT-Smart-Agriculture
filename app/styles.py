import streamlit as st

def inject_css(dark, ar):
    bg, card, ink, mut, line, acc, on = ("#0b1513","#12211d","#e8f1ed","#9bb2a9","#24403a","#4fd1a5","#06231b") if dark else ("#f2f5f1","#ffffff","#14241f","#54665f","#dde5df","#0f766e","#ffffff")
    st.markdown(f"""<style>
.stApp {{--card:{card};--ink:{ink};--mut:{mut};--line:{line};--acc:{acc};background:{bg}}}
[data-testid="stHeader"], [data-testid="stSidebar"] {{display:none}}
.block-container {{padding:.7rem 1rem 0;max-width:100%}}
.stApp p,.stApp label,.stApp h1,.stApp h2,.stApp h3,.stApp li,.stApp summary,[data-testid="stMetricValue"] {{color:var(--ink)}}
.stApp button {{border-radius:10px;font-weight:600}}
[data-testid^="stBaseButton-secondary"] {{background:var(--card);border:1px solid var(--line);color:var(--ink)}}
[data-testid^="stBaseButton-secondary"]:hover {{border-color:var(--acc)}}
[data-testid^="stBaseButton-primary"] {{background:var(--acc);border-color:var(--acc)}}
.stApp [data-testid^="stBaseButton-primary"] p {{color:{on}}}
[data-baseweb="select"]>div,[data-baseweb="popover"] ul,[data-testid="stExpander"] details,.stApp pre {{background:var(--card);color:var(--ink);border-color:var(--line)}}
[data-baseweb="select"] *,[data-baseweb="popover"] li,.stApp pre code {{color:var(--ink)}}
.st-key-left,.st-key-mid,.st-key-right {{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:12px;direction:{"rtl" if ar else "ltr"}}}
[data-testid="stSlider"],[data-testid="stDeckGlJsonChart"] {{direction:ltr}}
@media (min-width:1000px) {{.st-key-left,.st-key-mid,.st-key-right {{height:calc(100vh - 78px);overflow-y:auto;flex-wrap:nowrap}} .st-key-left>div,.st-key-mid>div,.st-key-right>div {{flex-shrink:0}}}}
.cards {{display:flex;gap:8px}} .card {{flex:1;border:1px solid var(--line);border-radius:12px;padding:8px 12px;color:var(--ink)}}
.card small {{color:var(--mut)}} .card b {{display:block;font-size:1.4rem}}
.page {{max-width:720px;margin:6vh auto;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:32px;color:var(--ink);text-align:center;line-height:1.8}}
.page .cards {{flex-wrap:wrap}} .page .card {{min-width:45%}}
.bar {{height:7px;border-radius:9px;background:var(--line);margin-bottom:8px}} .bar i {{display:block;height:100%;border-radius:9px;background:var(--acc)}}
.row {{display:flex;justify-content:space-between;color:var(--ink);font-size:.85rem}}
table {{width:100%;color:var(--ink);font-size:.8rem}} td,th {{border-color:var(--line)!important;padding:4px 8px}}
</style>""", unsafe_allow_html=True)

def html(x):
    st.markdown(x, unsafe_allow_html=True)

def bars(items, total=None):
    """items: {name: value}. Bars are shares of total (default: the sum)."""
    total = total or sum(items.values()) or 1
    html("".join(f'<div class="row"><span>{k}</span><b>{v/total:.0%}</b></div><div class="bar"><i style="width:{v/total:.0%}"></i></div>' for k, v in items.items()))

def render_suitability_legend():
    html('<div class="row">' + "".join(f'<span><span style="color:{c}">■</span> {k}</span>' for k, c in
        [("S1", "#1a7a3e"), ("S2", "#82b446"), ("S3", "#e6b432"), ("N", "#b44632")]) + "</div>")
