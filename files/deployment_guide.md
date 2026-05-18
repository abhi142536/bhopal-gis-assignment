# 🚀 Deployment Guide — Bhopal GIS Dashboard

## Prerequisites
- A free GitHub account (github.com)
- A free Streamlit Cloud account (share.streamlit.io)

---

## Step 1 — Create GitHub Repository

1. Go to github.com → click "New repository"
2. Name it: `bhopal-gis-assessment`
3. Make it **Public**
4. Click "Create repository"

---

## Step 2 — Upload Your Files

Upload ALL of the following to your GitHub repo (drag and drop works):

```
bhopal-gis-assessment/
├── streamlit_app.py          ← the dashboard
├── requirements.txt          ← dependencies (create this — see below)
├── pop_grid.geojson          ← from Colab download
├── facilities.geojson        ← from Colab download
├── proposed_facilities.geojson ← from Colab download
├── city_boundary.geojson     ← from Colab download
├── summary_stats.json        ← from Colab download
└── bhopal_gis_analysis.ipynb ← the Colab notebook
```

---

## Step 3 — Create requirements.txt

Create a new file called `requirements.txt` in your repo with exactly this content:

```
streamlit==1.35.0
folium==0.16.0
streamlit-folium==0.20.0
geopandas==0.14.4
pandas==2.2.2
numpy==1.26.4
```

---

## Step 4 — Deploy on Streamlit Cloud

1. Go to **share.streamlit.io**
2. Sign in with GitHub
3. Click **"New app"**
4. Fill in:
   - Repository: `your-username/bhopal-gis-assessment`
   - Branch: `main`
   - Main file path: `streamlit_app.py`
5. Click **"Deploy"**

⏳ Takes 3–5 minutes to build. You'll get a live URL like:
`https://your-username-bhopal-gis-assessment-streamlit-app-xxxx.streamlit.app`

**That URL goes in your submission.**

---

## Step 5 — Verify Everything Works

Check that the dashboard shows:
- [ ] KPI cards (population, facilities, underserved %)
- [ ] Interactive map with coloured access zones
- [ ] Blue markers for existing facilities
- [ ] Red star markers for proposed facilities
- [ ] Coverage circles around proposed locations
- [ ] Facility load table at the bottom
- [ ] Sidebar controls working (layer toggles, slider)

---

## Troubleshooting

**Map is blank / no data showing:**
- Check that all 5 GeoJSON files are in the repo root (same folder as streamlit_app.py)
- Re-download from Colab if files are 0 bytes

**"ModuleNotFoundError":**
- Make sure requirements.txt exists and has no typos

**App crashes on startup:**
- Check Streamlit Cloud logs (click "Manage app" → "Logs")
- Most common cause: missing GeoJSON file

---

## What to Submit

1. ✅ **Live dashboard URL** (Streamlit Cloud)
2. ✅ **GitHub repo URL** (contains notebook + dashboard + data)
3. ✅ **Report** (2–4 pages, fill in the template)
