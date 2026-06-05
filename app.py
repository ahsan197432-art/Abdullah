"""
app.py — Main Streamlit Dashboard
Lahman Baseball Database (1871–2015)
EDA Course Project | Instructor: Ali Hassan Sherazi
"""
import streamlit as st
import pandas as pd

from filters import load_data, apply_filters, get_kpis
import charts

st.set_page_config(
    page_title="Baseball Analytics Dashboard",
    page_icon="⚾",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@400;600;700&family=Inter:wght@300;400;500&display=swap');
html,body,[class*="css"]{ font-family:'Inter',sans-serif; background:#0A1628; color:#CDD6F4; }
.main,.block-container{ background:#0A1628; padding-top:1.2rem; }
h1,h2,h3{ font-family:'Oswald',sans-serif; color:#F5A623; letter-spacing:1px; }
.kpi-card{
    background:linear-gradient(135deg,#112240,#0A1628);
    border:1px solid #1E3A5F; border-radius:10px;
    padding:14px 16px; text-align:center;
    box-shadow:0 4px 20px rgba(245,166,35,0.08);
}
.kpi-lbl{ font-size:10px; color:#90B4CE; text-transform:uppercase; letter-spacing:1.5px; }
.kpi-val{ font-size:22px; font-family:'Oswald',sans-serif; color:#F5A623; font-weight:600; }
.kpi-sub{ font-size:10px; color:#6A94B4; }
.sec-hdr{
    background:linear-gradient(90deg,#1C3A60,transparent);
    padding:6px 14px; border-radius:4px; margin:20px 0 10px 0;
    font-family:'Oswald',sans-serif; font-size:13px;
    color:#CDD6F4; text-transform:uppercase; letter-spacing:2px;
}
[data-testid="stSidebar"]{ background:#071020; border-right:1px solid #1A3050; }
[data-testid="stSidebar"] label{ color:#90B4CE !important; font-size:11px; }
</style>
""", unsafe_allow_html=True)

# ── Load ──────────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading Lahman Baseball Database…")
def get_data():
    return load_data()

dfs_full = get_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚾ Baseball Dashboard")
    st.markdown("*Lahman Database 1871–2015*")
    st.divider()
    st.markdown("### 🔍 Filters")

    # 1. Year range
    yr_min, yr_max = 1871, 2015
    year_range = st.slider("📅 Year Range", yr_min, yr_max, (1985, 2015))

    # 2. League multi-select
    leagues = st.multiselect("🏟️ League", ["AL","NL","AA","FL","PL","UA"],
                             default=["AL","NL"])

    # 3. Salary range slider
    sal_min, sal_max = 0, 33_000_000
    salary_range = st.slider("💰 Salary Range ($)", sal_min, sal_max,
                             (sal_min, sal_max), step=100_000,
                             format="$%d")

    # 4. Search text
    search_text = st.text_input("🔎 Search Player / Team", "")

    # 5. Reset
    if st.button("🔄 Reset All Filters"):
        st.rerun()

    st.divider()
    st.markdown("<small style='color:#2A5070'>Data: Lahman 1871–2015<br>Tables: batting, pitching, team, salary, HoF</small>",
                unsafe_allow_html=True)

# ── Filter ────────────────────────────────────────────────────────────────────
dfs = apply_filters(dfs_full, year_range, leagues, [], salary_range, search_text)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# ⚾ Lahman Baseball Analytics Dashboard")
st.markdown("<p style='color:#90B4CE;font-size:12px'>Lahman Baseball Database | 1871–2015 | Batting · Pitching · Teams · Salaries · Hall of Fame</p>",
            unsafe_allow_html=True)

if dfs["batting"].empty:
    st.warning("No records match the current filters. Adjust the sidebar.")
    st.stop()

# ── KPI Cards ─────────────────────────────────────────────────────────────────
k = get_kpis(dfs)
c1,c2,c3,c4,c5,c6 = st.columns(6)
def kcard(lbl, val, sub=""):
    return f"<div class='kpi-card'><div class='kpi-lbl'>{lbl}</div><div class='kpi-val'>{val}</div><div class='kpi-sub'>{sub}</div></div>"

c1.markdown(kcard("Players",    k["players"],   "unique"), unsafe_allow_html=True)
c2.markdown(kcard("Avg HR",     k["avg_hr"],    "per player/year"), unsafe_allow_html=True)
c3.markdown(kcard("Top Team",   k["top_team"][:16], "most wins"), unsafe_allow_html=True)
c4.markdown(kcard("Avg Salary", k["avg_sal"],   "per player"), unsafe_allow_html=True)
c5.markdown(kcard("HoF Members",k["hof_count"], "inducted"), unsafe_allow_html=True)
c6.markdown(kcard("Seasons",    k["seasons"],   "year range"), unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Section 1: Trends ─────────────────────────────────────────────────────────
st.markdown("<div class='sec-hdr'>📈 Section 1 — Historical Trends</div>", unsafe_allow_html=True)
st.pyplot(charts.line_chart(dfs))
col1, col2 = st.columns(2)
with col1: st.pyplot(charts.area_chart(dfs))
with col2: st.pyplot(charts.bonus_salary_trend(dfs))

# ── Section 2: Team & Player Stats ────────────────────────────────────────────
st.markdown("<div class='sec-hdr'>🏆 Section 2 — Team & Player Performance</div>", unsafe_allow_html=True)
col3, col4 = st.columns(2)
with col3: st.pyplot(charts.bar_chart(dfs))
with col4: st.pyplot(charts.scatter_plot(dfs))

# ── Section 3: Distributions ──────────────────────────────────────────────────
st.markdown("<div class='sec-hdr'>📊 Section 3 — Statistical Distributions</div>", unsafe_allow_html=True)
col5, col6 = st.columns(2)
with col5: st.pyplot(charts.histogram(dfs))
with col6: st.pyplot(charts.violin_plot(dfs))

col7, col8 = st.columns(2)
with col7: st.pyplot(charts.box_plot(dfs))
with col8: st.pyplot(charts.pie_chart(dfs))

# ── Section 4: Correlations & Awards ──────────────────────────────────────────
st.markdown("<div class='sec-hdr'>🔗 Section 4 — Correlations & Awards</div>", unsafe_allow_html=True)
st.pyplot(charts.heatmap(dfs))
st.pyplot(charts.count_plot(dfs))

# ── Footer ────────────────────────────────────────────────────────────────────
st.divider()
st.markdown("""<p style='text-align:center;color:#1E3A5F;font-size:11px'>
Baseball Analytics Dashboard | EDA Project | Instructor: Ali Hassan Sherazi |
Lahman Baseball Database (1871–2015)</p>""", unsafe_allow_html=True)
