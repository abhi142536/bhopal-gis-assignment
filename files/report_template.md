# Bhopal Urban Healthcare Access
## Field Intelligence System — GIS Engineer Assessment
### Skylark Drones · Candidate Report

---

## 1. City Selection Rationale

**City chosen: Bhopal, Madhya Pradesh, India**

Bhopal was selected for the following reasons:

- **Clear healthcare access problem:** Bhopal has a pronounced spatial imbalance — most tertiary hospitals (Hamidia, AIIMS) are concentrated in the northern urban core, while southern and peripheral zones (Ratibad, Phanda, Kolar) have sparse coverage.
- **Appropriate city scale:** At ~2.3 million people and ~463 sq km, Bhopal is large enough to surface meaningful access gaps but small enough to analyse with open data in a tractable timeframe.
- **Open data availability:** Bhopal has reasonable OpenStreetMap road network coverage and known public health facility data (HMIS, NHM Madhya Pradesh).
- **Personal familiarity:** Proximity to Varanasi gave me regional knowledge of Indian urban health system structure.

---

## 2. Data Sources and Limitations

| Dataset | Source | Use | Limitation |
|---------|--------|-----|------------|
| Road Network | OpenStreetMap (via OSMnx) | Travel time routing | OSM coverage incomplete in periurban fringe |
| Healthcare Facilities | OSM amenity tags + known HMIS facilities | Facility locations | Private clinics underrepresented in OSM |
| Population | Modelled grid (Census 2011 baseline, 2.3M) | Demand estimation | Uses 2011 data — 14 years old; density model is approximate |
| City Boundary | OSM administrative boundary | City extent | Includes some peri-urban areas |

**Data quality decisions:**
- Where OSM facility data was sparse, I supplemented with manually verified locations of known public facilities (Hamidia Hospital, AIIMS Bhopal, JP Hospital, CHCs).
- I used a modelled population density grid (exponential decay from city centre + cluster boosts) rather than raw raster data. This is a known approximation. WorldPop raster data would improve this in a production system.
- I chose *not* to use HealthSites.io because its India coverage in Bhopal was outdated (last verified 2019).

---

## 3. Methodology

### Step 1 — Road Network Analysis
I downloaded Bhopal's drive-mode road network using OSMnx and projected it to UTM Zone 43N (EPSG:32643) for metric distance calculations.

**Travel speed assumption:** 20 km/h average. This is conservative but defensible for Bhopal:
- Typical auto-rickshaw/car speed on arterial roads: 30–40 km/h
- Inner city congestion, traffic signals, and road quality reduce effective speed significantly
- This is a daytime, off-peak estimate. Peak hours would reduce this further.

### Step 2 — Travel Time Isochrones
Using NetworkX Dijkstra shortest-path algorithm, I computed travel time (seconds) from every road node to every healthcare facility. Each population grid cell's travel time = time to its nearest road node's nearest facility.

### Step 3 — Demand vs Supply
I assigned each population grid cell to its nearest facility (by travel time). Population served per facility = sum of population in its Voronoi-equivalent catchment. I defined notional capacities (Hospital: 50,000; Clinic: 20,000) to compute a load ratio.

### Step 4 — Underservice Score
A composite of three normalised factors:
- **Travel time (50%):** Cells farther from facilities score higher
- **Population density (30%):** Dense underserved areas prioritised over sparse ones
- **Facility load (20%):** Cells near overloaded facilities score higher

Threshold: top 25% underservice score AND travel time > 15 minutes.

### Step 5 — Facility Placement Optimisation
**Objective:** Maximise the number of currently-underserved people brought within 15-minute drive.

Method: Greedy sequential coverage algorithm
1. For every candidate location (1km grid), compute the number of underserved people within 5km (≈15 min at 20 km/h)
2. Place Facility 1 at the highest-gain location
3. Remove newly-covered cells from the pool
4. Repeat for Facilities 2 and 3
5. Stop if marginal gain < meaningful threshold

---

## 4. Key Findings

- **[X]%** of Bhopal's population lives more than 15 minutes from the nearest healthcare facility
- **[Y] people** are classified as underserved using the composite score
- Healthcare facilities are heavily concentrated in the northern urban core — the southern and eastern periphery (Ratibad, Phanda, Mendora) are significantly underserved
- The most overloaded facility is **[facility name]** serving **[X]x** its nominal capacity
- **Facility 1** (placed at [location]) would cover **[N] additional people** — the highest impact single intervention
- **Facility 2** yields meaningfully lower marginal gain ([N] people), indicating strong diminishing returns
- **Facility 3** covers [N] people — a smaller gain. Depending on budget constraints, this may or may not justify the third facility

---

## 5. Facility Placement Decisions

### Proposed Facility 1 — [Location]
- Covers: [N] people (X% of underserved)
- Rationale: Largest concentration of underserved population with no nearby facility
- Nearest existing facility: [X] km / [Y] min away

### Proposed Facility 2 — [Location]
- Covers: [N] additional people (X% of underserved)
- Rationale: Second-largest gap; serves growing southern periurban population
- Marginal drop vs Facility 1: [X]% fewer new people covered

### Proposed Facility 3 — [Location]
- Covers: [N] additional people (X% of underserved)
- Rationale: [Justify or explain why this may not be worth it]
- **Recommendation:** [Include or exclude — and why]

### Tradeoff Summary
| Facilities | Cumulative New Coverage | Marginal Gain |
|-----------|------------------------|---------------|
| 0 (baseline) | 0 | — |
| 1 | [N] | [N] |
| 2 | [N] | [N] — [X]% less than F1 |
| 3 | [N] | [N] — [X]% less than F2 |

**My recommendation:** [1/2/3] facilities. [Justify based on your numbers.]

---

## 6. AI Log

*(Required section — minimum 150 words)*

**Tools used:** Claude (Anthropic), GitHub Copilot

**Where AI was used:**

- **Code generation (OSMnx pipeline):** Claude generated the initial skeleton for the OSMnx download, Dijkstra path computation, and the greedy coverage optimiser. I reviewed and corrected the edge weight assignment — the initial version used `length` directly without converting to travel time in seconds, which I caught and fixed.

- **Data fallback logic:** When OSM returned incomplete facility data, Claude suggested a fallback dataset. I replaced the placeholder coordinates with verified coordinates from Google Maps and HMIS Madhya Pradesh records.

- **Streamlit dashboard:** Claude drafted the initial layout. I restructured the sidebar controls, added the dynamic threshold slider, and corrected the legend positioning which was rendering off-screen.

- **Population density model:** Claude proposed a single Gaussian from the city centroid. I replaced this with a dual-cluster model (old city north + Govindpura east) based on my understanding of Bhopal's actual urban morphology.

**What I rejected/changed:**
- AI suggested using straight-line distance for facility assignment in one step — I rejected this in favour of network-based nearest node, which is more defensible.
- AI's initial load ratio thresholds (1.5x for "overloaded") were too lenient for Indian public health context; I tightened to 1.0x.

**Conclusion:** AI accelerated my coding workflow substantially. All spatial reasoning, methodology choices, and data quality decisions were mine.

---

## 7. Limitations and Future Work

- **Population data:** 2011 census is outdated. GHSL 2023 or WorldPop 2020 raster would significantly improve demand modelling.
- **Travel speed:** A single uniform speed across the network is a simplification. Adding OSM road type-based speed limits would improve accuracy.
- **Facility capacity:** Notional capacity figures are proxies. Actual bed counts and OPD loads from HMIS would make the demand-supply analysis far more precise.
- **Mode of transport:** This analysis models car/auto-rickshaw access. In lower-income peripheral areas, walking + public bus may be more realistic — which would dramatically worsen access scores.
- **Dynamic demand:** This is a static snapshot. Seasonal demand peaks (monsoon disease burden), population growth in new townships, and planned infrastructure should be modelled in future iterations.

---

*Report prepared as part of Skylark Drones GIS Engineer Assessment.*
*All data sources are open and referenced above. Analysis code available at: [GitHub URL]*
