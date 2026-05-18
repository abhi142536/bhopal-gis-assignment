import streamlit as st
import json
import folium
from streamlit_folium import st_folium
import geopandas as gpd
import pandas as pd
import os

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Bhopal Healthcare Access · Skylark Drones",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Styling ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Mono&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

.metric-card {
    background: #0f1117;
    border: 1px solid #2a2d3a;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
}
.metric-card .label { color: #6b7280; font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; }
.metric-card .value { color: #f9fafb; font-size: 32px; font-weight: 700; line-height: 1.1; }
.metric-card .sub   { color: #9ca3af; font-size: 13px; margin-top: 4px; }

.badge-good   { background:#065f46; color:#6ee7b7; padding:2px 10px; border-radius:99px; font-size:12px; }
.badge-warn   { background:#78350f; color:#fde68a; padding:2px 10px; border-radius:99px; font-size:12px; }
.badge-bad    { background:#7f1d1d; color:#fca5a5; padding:2px 10px; border-radius:99px; font-size:12px; }

.section-header {
    font-size: 18px; font-weight: 700; color: #f9fafb;
    border-bottom: 2px solid #374151; padding-bottom: 8px; margin-bottom: 16px;
}
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    data = {}
    for fname in ['pop_grid.geojson', 'facilities.geojson',
                  'proposed_facilities.geojson', 'city_boundary.geojson',
                  'summary_stats.json']:
        if os.path.exists(fname):
            if fname.endswith('.json'):
                with open(fname) as f:
                    data[fname] = json.load(f)
            else:
                data[fname] = gpd.read_file(fname)
        else:
            data[fname] = None
    return data

data = load_data()
pop_grid      = data['pop_grid.geojson']
facilities    = data['facilities.geojson']
proposed      = data['proposed_facilities.geojson']
city_boundary = data['city_boundary.geojson']
stats         = data['summary_stats.json']

FILES_READY = all(v is not None for v in data.values())

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 Bhopal Healthcare Access")
    st.markdown("*Field Intelligence System · Skylark Drones Assessment*")
    st.divider()

    if not FILES_READY:
        st.error("⚠️ GeoJSON files not found.\nUpload the 5 output files from the Colab notebook to this folder.")
        st.code("pop_grid.geojson\nfacilities.geojson\nproposed_facilities.geojson\ncity_boundary.geojson\nsummary_stats.json")
        st.stop()

    st.markdown("### Map Layers")
    show_pop      = st.checkbox("Population Access Zones", value=True)
    show_fac      = st.checkbox("Existing Facilities", value=True)
    show_proposed = st.checkbox("Proposed Facilities", value=True)
    show_underserved = st.checkbox("Underserved Areas Only", value=False)

    st.divider()
    st.markdown("### Access Threshold")
    threshold = st.slider("Travel time (minutes)", 5, 45, 15, step=5)

    st.divider()
    st.caption("Data: OpenStreetMap · WorldPop (modelled)\nAnalysis: OSMnx · NetworkX\nBuilt for Skylark Drones GIS Assessment")

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("# Bhopal Urban Healthcare Access")
st.markdown("*Spatial analysis of healthcare access gaps and proposed facility locations · Ananya's Decision Dashboard*")
st.divider()

# ── KPI Row ───────────────────────────────────────────────────────────────────
if stats:
    c1, c2, c3, c4, c5 = st.columns(5)
    kpis = [
        (c1, "Total Population",      f"{stats['total_population']:,}",      "Bhopal Municipal Area"),
        (c2, "Healthcare Facilities", f"{stats['total_facilities']}",          "Hospitals, Clinics, PHCs"),
        (c3, "Within 15-min Access",  f"{stats['pop_within_15min_pct']}%",    f"{stats['pop_within_15min']:,} people"),
        (c4, "Underserved",           f"{stats['underserved_pct']}%",          f"{stats['underserved_population']:,} people"),
        (c5, "Proposed Facilities",   f"{len(stats['proposed_facilities'])}",  "New locations optimised"),
    ]
    for col, label, val, sub in kpis:
        with col:
            st.markdown(f"""<div class="metric-card">
                <div class="label">{label}</div>
                <div class="value">{val}</div>
                <div class="sub">{sub}</div>
            </div>""", unsafe_allow_html=True)

st.divider()

# ── Main map + sidebar panel ──────────────────────────────────────────────────
map_col, panel_col = st.columns([3, 1])

with map_col:
    st.markdown('<div class="section-header">Interactive Access Map</div>', unsafe_allow_html=True)

    m = folium.Map(location=[23.2599, 77.4126], zoom_start=11,
                   tiles='CartoDB positron')

    # Color config
    access_colors = {
        'Good (≤10 min)':        '#10b981',
        'Moderate (10-20 min)':  '#f59e0b',
        'Poor (20-30 min)':      '#ef4444',
        'Very Poor (>30 min)':   '#7c3aed',
        'No Access':             '#374151'
    }

    # Population access layer
    if show_pop and pop_grid is not None:
        plot_df = pop_grid.copy()
        if show_underserved:
            plot_df = plot_df[plot_df['is_underserved'] == True]

        # Dynamic threshold filter
        plot_df['within_threshold'] = plot_df['min_travel_time_min'] <= threshold

        for _, row in plot_df.iterrows():
            color = access_colors.get(row.get('access_category', 'No Access'), '#999')
            opacity = 0.75 if row.get('is_underserved') else 0.45
            folium.CircleMarker(
                location=[row.geometry.y, row.geometry.x],
                radius=5,
                color=color, fill=True, fill_color=color,
                fill_opacity=opacity, weight=0,
                popup=folium.Popup(
                    f"<b>Access:</b> {row.get('access_category','?')}<br>"
                    f"<b>Travel time:</b> {row.get('min_travel_time_min', '?'):.1f} min<br>"
                    f"<b>Population:</b> {int(row.get('population', 0)):,}<br>"
                    f"<b>Underserved:</b> {'Yes ⚠️' if row.get('is_underserved') else 'No'}",
                    max_width=200
                )
            ).add_to(m)

    # Existing facilities
    if show_fac and facilities is not None:
        load_colors = {
            'Underutilised': 'green', 'Normal': 'blue',
            'Overloaded': 'orange', 'Critically Overloaded': 'red'
        }
        for _, row in facilities.iterrows():
            lc = load_colors.get(row.get('load_status', 'Normal'), 'blue')
            folium.Marker(
                location=[row.geometry.y, row.geometry.x],
                popup=folium.Popup(
                    f"<b>{row.get('name','Facility')}</b><br>"
                    f"Type: {row.get('amenity','?')}<br>"
                    f"Load: {row.get('load_status','?')}<br>"
                    f"Demand: {int(row.get('demand_population', 0)):,} people<br>"
                    f"Load ratio: {row.get('load_ratio', 0):.1f}x",
                    max_width=220
                ),
                icon=folium.Icon(color=lc, icon='plus-sign', prefix='glyphicon')
            ).add_to(m)

    # Proposed facilities
    if show_proposed and proposed is not None:
        for _, row in proposed.iterrows():
            folium.Marker(
                location=[row.geometry.y, row.geometry.x],
                popup=folium.Popup(
                    f"<b>⭐ {row.get('name','Proposed')}</b><br>"
                    f"New coverage: {int(row.get('marginal_gain', 0)):,} people<br>"
                    f"% of underserved: {row.get('pct_of_underserved', 0):.1f}%",
                    max_width=220
                ),
                icon=folium.Icon(color='red', icon='star', prefix='glyphicon')
            ).add_to(m)

            # Coverage circle
            folium.Circle(
                location=[row.geometry.y, row.geometry.x],
                radius=5000,  # 5km ≈ 15 min at 20km/h
                color='#ef4444', fill=True, fill_color='#ef4444',
                fill_opacity=0.08, weight=2, dash_array='6'
            ).add_to(m)

    # Legend
    legend_html = """
    <div style="position:fixed;bottom:30px;left:30px;z-index:1000;
                background:rgba(15,17,23,0.92);border:1px solid #374151;
                border-radius:10px;padding:14px 18px;font-family:'DM Sans',sans-serif;">
      <div style="color:#f9fafb;font-weight:700;margin-bottom:8px;font-size:13px;">Access Quality</div>
      <div style="display:flex;align-items:center;gap:8px;margin:4px 0;color:#d1fae5;font-size:12px;">
        <div style="width:12px;height:12px;border-radius:50%;background:#10b981"></div> ≤10 min</div>
      <div style="display:flex;align-items:center;gap:8px;margin:4px 0;color:#fde68a;font-size:12px;">
        <div style="width:12px;height:12px;border-radius:50%;background:#f59e0b"></div> 10–20 min</div>
      <div style="display:flex;align-items:center;gap:8px;margin:4px 0;color:#fca5a5;font-size:12px;">
        <div style="width:12px;height:12px;border-radius:50%;background:#ef4444"></div> 20–30 min</div>
      <div style="display:flex;align-items:center;gap:8px;margin:4px 0;color:#c4b5fd;font-size:12px;">
        <div style="width:12px;height:12px;border-radius:50%;background:#7c3aed"></div> &gt;30 min</div>
      <hr style="border-color:#374151;margin:8px 0">
      <div style="display:flex;align-items:center;gap:8px;margin:4px 0;color:#f9fafb;font-size:12px;">
        ⭐ Proposed facility (5km ring)</div>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))

    st_folium(m, width=None, height=600, returned_objects=[])

with panel_col:
    st.markdown('<div class="section-header">Facility Tradeoff</div>', unsafe_allow_html=True)

    if stats and stats.get('proposed_facilities'):
        for fac in stats['proposed_facilities']:
            st.markdown(f"""
            <div class="metric-card">
              <div class="label">Facility {fac['num']}</div>
              <div class="value" style="font-size:22px">+{fac['marginal_gain']:,}</div>
              <div class="sub">people newly covered</div>
              <div class="sub" style="margin-top:6px">{fac['pct']}% of underserved</div>
            </div>""", unsafe_allow_html=True)

        # Diminishing returns note
        if len(stats['proposed_facilities']) >= 2:
            f1 = stats['proposed_facilities'][0]['marginal_gain']
            f2 = stats['proposed_facilities'][1]['marginal_gain']
            drop = round(100 * (f1 - f2) / f1, 0)
            st.info(f"📉 Facility 2 covers {drop:.0f}% fewer new people than Facility 1 — diminishing returns visible.")

    st.divider()
    st.markdown('<div class="section-header">Access Breakdown</div>', unsafe_allow_html=True)

    if pop_grid is not None:
        cats = pop_grid.groupby('access_category')['population'].sum().reset_index()
        total = cats['population'].sum()
        cats['pct'] = (100 * cats['population'] / total).round(1)
        badge_map = {
            'Good (≤10 min)': 'badge-good',
            'Moderate (10-20 min)': 'badge-warn',
            'Poor (20-30 min)': 'badge-bad',
            'Very Poor (>30 min)': 'badge-bad',
            'No Access': 'badge-bad'
        }
        for _, row in cats.sort_values('pct', ascending=False).iterrows():
            badge = badge_map.get(row['access_category'], 'badge-warn')
            st.markdown(
                f'<span class="{badge}">{row["pct"]}%</span> '
                f'<small style="color:#9ca3af"> {row["access_category"]}'
                f' — {int(row["population"]):,}</small>',
                unsafe_allow_html=True
            )
            st.markdown("")

# ── Facility load table ───────────────────────────────────────────────────────
st.divider()
st.markdown('<div class="section-header">Facility Demand vs Capacity</div>', unsafe_allow_html=True)

if facilities is not None:
    fac_df = facilities[['name', 'amenity', 'demand_population', 'capacity', 'load_ratio', 'load_status']].copy()
    fac_df = fac_df.sort_values('load_ratio', ascending=False)
    fac_df.columns = ['Name', 'Type', 'Demand (people)', 'Capacity', 'Load Ratio', 'Status']
    fac_df['Demand (people)'] = fac_df['Demand (people)'].apply(lambda x: f"{int(x):,}")
    fac_df['Capacity'] = fac_df['Capacity'].apply(lambda x: f"{int(x):,}")
    fac_df['Load Ratio'] = fac_df['Load Ratio'].apply(lambda x: f"{x:.2f}x")
    st.dataframe(fac_df, use_container_width=True, hide_index=True)

# ── Methodology note ──────────────────────────────────────────────────────────
with st.expander("📋 Methodology & Assumptions"):
    st.markdown("""
**City:** Bhopal, Madhya Pradesh (population ~2.3 million, Census 2011 + estimates)

**Road Network:** OpenStreetMap via OSMnx (`drive` network type)

**Travel Speed:** 20 km/h average — conservative estimate accounting for:
- Bhopal's mixed urban-rural topology
- Traffic congestion in old city (Hamidia Road area)
- Mode: private vehicle / auto-rickshaw (primary urban transport)

**Healthcare Facilities:** OpenStreetMap amenity tags: `hospital`, `clinic`, `doctors`, `health_centre`
- Cross-referenced with known Bhopal public health facilities (HMIS data)
- Capacity model: Hospital = 50,000 catchment; Clinic = 20,000; PHC = 20,000

**Population Grid:** 500m × 500m cells, modelled density from city centre gradient
- Total scaled to 2.3M (Census 2011 baseline)
- *Limitation: Uses modelled density, not ward-level census data*

**Underservice Score:** Weighted composite of 3 factors:
- Travel time to nearest facility (50% weight)
- Local population density (30%)
- Nearest facility load ratio (20%)

**Facility Optimisation:** Greedy coverage algorithm
- Objective: Maximise population covered within 15-min drive
- Candidate grid: 1km spacing within city boundary
- Constraint: Budget for maximum 3 facilities
    """)
