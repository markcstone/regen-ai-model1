"""
REGEN AI — Streamlit app.  Student-facing interactive explorer.

Run locally:
    pip install streamlit plotly
    streamlit run regen_ai_app.py

Then open the URL Streamlit prints (usually http://localhost:8501).

The app wraps Steps A2 through D in a live-updating UI.  Students drag
sliders and toggle radio buttons; every metric and plot refreshes
immediately.  All calculation logic lives in regen_ai_model.py; this
file is pure presentation.

Author: Vanili · Version 0.1
"""

import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import regen_ai_model as m


# =====================================================================
# PAGE CONFIG
# =====================================================================

st.set_page_config(
    page_title="Regenerative AI at NIC · teaching model",
    page_icon="♨️",
    layout="wide",
)

# Custom CSS for a slightly tighter dark theme
st.markdown("""
<style>
  .stMetric {
    background-color: #111;
    border: 1px solid #222;
    border-radius: 8px;
    padding: 14px 16px;
  }
  .stMetric label { color: #888 !important; }
  .stMetric [data-testid="stMetricValue"] { color: #fff !important; }
  .stMetric [data-testid="stMetricDelta"] { color: #ccc !important; }
  div.block-container { padding-top: 2rem; }
</style>
""", unsafe_allow_html=True)


# =====================================================================
# SIDEBAR · STUDENT CONTROLS
# =====================================================================

st.sidebar.markdown("## Regenerative AI at NIC")
st.sidebar.markdown("**Teaching model · v0.1**")
st.sidebar.markdown("---")
st.sidebar.markdown("### Student controls")

# --- 1. DC size first (drives the adaptive footprint range below) ---
dc_options = {label: (it, fc, note) for label, it, fc, note in m.REFERENCE_DCS}
dc_options["Custom IT load..."] = (None, None, "Choose any IT load with a slider")

dc_choice = st.sidebar.selectbox(
    "Data center (IT load)",
    options=list(dc_options.keys()),
    index=0,
)

if dc_choice == "Custom IT load...":
    it_kw = st.sidebar.slider(
        "Custom DC IT load (kW)",
        min_value=100, max_value=15_000, value=500, step=100,
    )
    facility_class = None  # will use size-fallback bucket
else:
    it_kw, facility_class, _ = dc_options[dc_choice]

# --- 2. Cooling topology (also affects matched footprint) ---
cooling = st.sidebar.radio(
    "DC cooling topology",
    ("Liquid-cooled (ERF = 0.75, ambitious)",
     "Air-cooled (ERF = 0.50, HCC-as-is)"),
    index=0,
    help="Liquid cooling captures more waste heat at higher quality. "
         "Air cooling is the HCC-as-is realistic case.",
)
erf = m.ERF_LIQUID_COOLED if "Liquid" in cooling else m.ERF_AIR_COOLED

# --- 3. Compute the adaptive footprint range for the current DC + cooling ---
# The "interesting regime" spans from DC-oversized (coverage = 100%) through
# the 100%-coverage crossover (where the curve falls below 100%) out to the
# DC-undersized tail.  We size the slider max at 3x the crossover footprint
# so students can see the whole arc — and at least 200,000 ft² so small DCs
# still have a generous exploration range.
_pue_tmp = m.pue_for_facility(it_kw, facility_class)
_fp_100 = m.find_footprint_at_coverage(
    1.0, it_kw, _pue_tmp, erf, m.U_DOUBLE_POLYETHYLENE
)
_raw_max = max(200_000, int(_fp_100 * 3))
# Round up to nearest 50k for clean slider ticks
MAX_FOOTPRINT = min(3_000_000, ((_raw_max + 49_999) // 50_000) * 50_000)
# Step scales so the slider always has roughly 200 positions
if   MAX_FOOTPRINT <= 200_000:    SLIDER_STEP = 1_000
elif MAX_FOOTPRINT <= 500_000:    SLIDER_STEP = 2_500
elif MAX_FOOTPRINT <= 1_000_000:  SLIDER_STEP = 5_000
elif MAX_FOOTPRINT <= 2_000_000:  SLIDER_STEP = 10_000
else:                             SLIDER_STEP = 25_000
# Default value scales modestly with range (pick something near the transition)
_default = min(max(50_000, int(_fp_100 * 0.8)), MAX_FOOTPRINT)
DEFAULT_FOOTPRINT = ((_default + SLIDER_STEP // 2) // SLIDER_STEP) * SLIDER_STEP

# --- 4. Greenhouse footprint slider (adaptive to DC size) ---
footprint = st.sidebar.slider(
    "Greenhouse footprint (ft²)",
    min_value=5_000, max_value=MAX_FOOTPRINT,
    value=DEFAULT_FOOTPRINT, step=SLIDER_STEP,
    help="Square A-frame footprint.  Range auto-scales to the DC you selected so "
         "the coverage curve always shows the interesting regime.",
)
st.sidebar.caption(
    f"Slider range auto-scaled to {MAX_FOOTPRINT:,} ft²  "
    f"(matched footprint ≈ {int(_fp_100):,} ft² at this DC + cooling)."
)

# Dispatch topology (coupled vs decoupled)
dispatch_choice = st.sidebar.radio(
    "Dispatch topology",
    ("Coupled to CRES (Topology D)",
     "Decoupled standalone (Topology B variant)"),
    index=0,
    help="Coupled: DC surplus feeds NIC via CRES, deficit pulled from wastewater. "
         "Decoupled: DC serves greenhouse only; surplus wasted, deficit unserved.",
)
topology = "coupled" if "Coupled" in dispatch_choice else "decoupled"

# Buffer toggle
buffer_choice = st.sidebar.radio(
    "Thermal buffer",
    ("No buffer", "50,000 gal tank (≈ 4,889 kWh)"),
    index=0,
    help="Tactical thermal storage.  At 50k gal it smooths diurnal mismatches "
         "but does not solve seasonal peaks.",
)
buffer_on = "50,000" in buffer_choice

# Fixed parameters panel
st.sidebar.markdown("---")
with st.sidebar.expander("Fixed parameters (click to view)"):
    st.markdown(f"""
    **Data center (always):**
    - PUE bucketed by facility class (Mili consult 002):
      academic HPC 1.55, enterprise colo 1.40, hyperscale 1.15
    - IT load runs at nameplate 24/7/365

    **Greenhouse:**
    - Square A-frame, 10 ft eave, 5 ft ridge rise
    - Cover: double polyethylene, U = 0.7 BTU/(ft²·°F·hr)
    - Indoor setpoint: 65 °F year-round

    **Climate:**
    - Lincoln, NE, 1991-2020 normal
    - Annual HDD 6,281; design day 0 °F outdoor
    - Monthly HDD distributed from NOAA normals

    **Buffer (when on):**
    - 50,000 gallons water
    - Usable ΔT 40 °F
    - Capacity ≈ 4,889 kWh
    - Perfectly efficient (no standing losses)

    **Simplifications worth knowing:**
    - Envelope-only heat loss (no infiltration, latent, solar, internal gains)
    - Coupled mode treats CRES as infinite reservoir
    - Nameplate IT load (real colos average 60-70%)
    - Square aspect ratio (real ranges are 3:1 to 5:1)
    """)

# Session footer
st.sidebar.markdown("---")
st.sidebar.caption("Reviewed by Mili consult 001 + 002 · 2026-04-19")


# =====================================================================
# MAIN · HEADER + LIVE METRICS
# =====================================================================

# Evaluate current scenario
result = m.evaluate_scenario(
    footprint_sqft=footprint,
    it_load_kw=it_kw,
    facility_class=facility_class,
    erf=erf,
    topology=topology,
    buffer_on=buffer_on,
)

# Header
st.title("Regenerative AI at NIC · teaching explorer")
st.markdown(
    f"**Current scenario:** {footprint:,} ft² greenhouse "
    f"({result['footprint_acres']:.2f} ac) · "
    f"{it_kw:,} kW DC · "
    f"PUE {result['pue']:.2f} · "
    f"ERF {erf:.2f} ({'liquid' if erf == 0.75 else 'air'}-cooled) · "
    f"{topology.capitalize()} · "
    f"Buffer {'ON (50k gal)' if buffer_on else 'OFF'}"
)

# Metric cards
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Peak-week coverage",
        f"{result['peak_week_coverage']*100:.1f} %",
        delta=("100% at any size (CRES backfills)" if topology == "coupled"
               else f"{(result['peak_week_coverage']*100 - 100):+.1f} pp vs 100%"),
        delta_color="off",
    )

with col2:
    st.metric(
        "Annual DC utilization",
        f"{result['dc_utilization']*100:.1f} %",
        delta=("100% (all heat used: GH + NIC)" if topology == "coupled"
               else f"{result['annual_surplus']/1000:,.0f} MWh wasted"),
        delta_color="off",
    )

with col3:
    st.metric(
        "Annual GH coverage",
        f"{result['gh_coverage']*100:.1f} %",
        delta=(f"{result['dc_direct_share']*100:.0f}% direct from DC"
               if topology == "coupled"
               else f"{result['annual_deficit']/1000:,.0f} MWh shortfall"),
        delta_color="off",
    )

with col4:
    st.metric(
        "100% peak-coverage footprint",
        f"{result['fp_100_sqft']:,.0f} ft²",
        delta=f"{result['fp_100_acres']:.2f} acres",
        delta_color="off",
    )

st.markdown("")  # spacer

# =====================================================================
# TABS · DETAILED VIEWS
# =====================================================================

tab_cov, tab_monthly, tab_buffer, tab_scenario, tab_help = st.tabs([
    "📈 Coverage curve",
    "📊 Monthly balance",
    "🛢️ Buffer state",
    "📋 Scenario detail",
    "❓ Teaching notes",
])


# ---------------------------------------------------------------------
# Coverage curve across footprints
# ---------------------------------------------------------------------
with tab_cov:
    st.markdown("**Peak-week coverage vs greenhouse footprint**")
    st.caption("Current footprint is highlighted.  Range adapts to the DC "
               "you selected so the whole interesting regime stays in view.")

    # Sweep footprint at current settings, using the adaptive MAX_FOOTPRINT
    # computed in the sidebar.  Target ~200 points for a smooth curve.
    sweep_step = max(1_000, MAX_FOOTPRINT // 200)
    footprints = list(range(sweep_step, MAX_FOOTPRINT + 1, sweep_step))
    pue = m.pue_for_facility(it_kw, facility_class)
    buffer_kwh = m.buffer_capacity_kwh() if buffer_on else 0.0

    cov_dec_nobuf, cov_dec_buf, cov_cpl = [], [], []
    for fp in footprints:
        SA = m.a_frame_surface_area(fp)
        cov_dec_nobuf.append(min(1.0, m.peak_week_coverage_raw(
            m.U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf, 0.0)) * 100)
        cov_dec_buf.append(min(1.0, m.peak_week_coverage_raw(
            m.U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf, buffer_kwh)) * 100)
        cov_cpl.append(100)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=footprints, y=cov_dec_nobuf,
        mode="lines", line=dict(color="#ef4444", width=2.5),
        name="Decoupled · no buffer",
    ))
    if buffer_on:
        fig.add_trace(go.Scatter(
            x=footprints, y=cov_dec_buf,
            mode="lines", line=dict(color="#f5a623", width=2.5),
            name=f"Decoupled · with buffer",
        ))
    fig.add_trace(go.Scatter(
        x=footprints, y=cov_cpl,
        mode="lines", line=dict(color="#22c55e", width=2.5),
        name="Coupled (CRES backfills)",
    ))
    # 100%-coverage reference line
    fig.add_vline(x=_fp_100, line=dict(color="#888", width=1, dash="dot"),
                  annotation_text=f"100% cov: {int(_fp_100):,} ft²",
                  annotation_position="bottom right",
                  annotation_font_color="#888")
    # Current footprint marker
    fig.add_vline(x=footprint, line=dict(color="#4a9eff", width=2, dash="dash"),
                  annotation_text=f"Current: {footprint:,} ft²",
                  annotation_position="top right",
                  annotation_font_color="#4a9eff")
    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="#0a0a0a",
        paper_bgcolor="#0a0a0a",
        height=420,
        xaxis=dict(title="Greenhouse footprint (ft²)", tickformat=",",
                   range=[0, MAX_FOOTPRINT]),
        yaxis=dict(title="Peak-week coverage (%)", range=[0, 110]),
        legend=dict(bgcolor="#111", bordercolor="#333", borderwidth=1, font=dict(color="#ccc")),
        margin=dict(l=50, r=30, t=30, b=50),
    )
    st.plotly_chart(fig, width="stretch")

    # Compute current-footprint coverage directly (no index lookup needed)
    _SA = m.a_frame_surface_area(footprint)
    _cur_cov = min(1.0, m.peak_week_coverage_raw(
        m.U_DOUBLE_POLYETHYLENE, _SA, it_kw, pue, erf, buffer_kwh)) * 100
    st.caption(f"At the current footprint of **{footprint:,} ft²**, decoupled "
               f"peak-week coverage is **{_cur_cov:.1f}%** "
               f"({'with' if buffer_on else 'without'} buffer).  "
               f"Coupled coverage is always 100%.")


# ---------------------------------------------------------------------
# Monthly balance
# ---------------------------------------------------------------------
with tab_monthly:
    st.markdown("**Monthly heat demand and supply at current footprint**")
    st.caption("Winter demand concentrates in Dec-Jan-Feb.  "
               "DC monthly supply is constant across months.")

    gh_m = result["monthly_gh"]
    dc_m = result["monthly_dc"]
    dispatch = result["dispatch"]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=m.MONTH_NAMES, y=gh_m,
        name="GH demand",
        marker_color="#4a9eff",
    ))
    fig.add_trace(go.Scatter(
        x=m.MONTH_NAMES, y=dc_m,
        mode="lines+markers",
        name=f"DC supply ({result['dc_rate_kw']:.0f} kW continuous)",
        line=dict(color="#ff8c4a", width=2.5, dash="dash"),
    ))

    # Annotate topology-specific breakdown
    if topology == "decoupled":
        fig.add_trace(go.Bar(
            x=m.MONTH_NAMES, y=dispatch["monthly_surplus"],
            name="DC surplus wasted",
            marker_color="#666", opacity=0.5,
            base=dispatch["monthly_absorbed"],
        ))
        fig.add_trace(go.Bar(
            x=m.MONTH_NAMES, y=dispatch["monthly_deficit"],
            name="GH deficit (unserved)",
            marker_color="#ef4444", opacity=0.7,
            base=dispatch["monthly_absorbed"],
        ))
    else:
        fig.add_trace(go.Bar(
            x=m.MONTH_NAMES, y=dispatch["monthly_to_nic"],
            name="DC surplus → NIC",
            marker_color="#22c55e", opacity=0.6,
            base=dispatch["monthly_direct"],
        ))
        fig.add_trace(go.Bar(
            x=m.MONTH_NAMES, y=dispatch["monthly_imported"],
            name="GH imports from wastewater",
            marker_color="#f5a623", opacity=0.7,
            base=dispatch["monthly_direct"],
        ))

    fig.update_layout(
        template="plotly_dark",
        plot_bgcolor="#0a0a0a", paper_bgcolor="#0a0a0a",
        barmode="overlay",
        height=440,
        xaxis=dict(title="Month"),
        yaxis=dict(title="Heat (kWh per month)", tickformat=","),
        legend=dict(bgcolor="#111", bordercolor="#333", borderwidth=1, font=dict(color="#ccc")),
        margin=dict(l=50, r=30, t=30, b=50),
    )
    st.plotly_chart(fig, width="stretch")


# ---------------------------------------------------------------------
# Buffer state
# ---------------------------------------------------------------------
with tab_buffer:
    if not buffer_on:
        st.info("Buffer is OFF.  Turn it on in the sidebar to see buffer dynamics.")
    else:
        st.markdown("**Monthly buffer state through the year**")
        buf_kwh = m.buffer_capacity_kwh()
        st.caption(f"Buffer capacity: **{buf_kwh:,.0f} kWh** (50,000 gal × 8.34 lb/gal "
                   f"× 1 BTU/(lb·°F) × 40 °F ÷ 3412).  Starts the year at 50% "
                   f"(neutral initial condition).")

        buffer_states = result["dispatch"].get("monthly_buffer_state", [])
        if topology == "coupled":
            st.warning("Coupled mode does not use the buffer (CRES plays that role). "
                       "Plot below shows the static 50% state for reference.")

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=m.MONTH_NAMES, y=buffer_states,
            mode="lines+markers",
            line=dict(color="#f5a623", width=3),
            marker=dict(size=10, color="#f5a623"),
            fill="tozeroy", fillcolor="rgba(245, 166, 35, 0.2)",
            name="Buffer state",
        ))
        fig.add_hline(y=buf_kwh, line=dict(color="#444", dash="dash"),
                      annotation_text=f"Full ({buf_kwh:,.0f} kWh)",
                      annotation_font_color="#888")
        fig.add_hline(y=0, line=dict(color="#444", dash="dash"),
                      annotation_text="Empty",
                      annotation_font_color="#888")
        fig.update_layout(
            template="plotly_dark",
            plot_bgcolor="#0a0a0a", paper_bgcolor="#0a0a0a",
            height=380,
            xaxis=dict(title="Month"),
            yaxis=dict(title="Buffer state (kWh)",
                       range=[-buf_kwh*0.1, buf_kwh * 1.15],
                       tickformat=","),
            showlegend=False,
            margin=dict(l=50, r=30, t=30, b=50),
        )
        st.plotly_chart(fig, width="stretch")


# ---------------------------------------------------------------------
# Scenario detail table
# ---------------------------------------------------------------------
with tab_scenario:
    st.markdown("**Numeric summary of the current scenario**")

    colA, colB = st.columns(2)
    with colA:
        st.markdown("**Inputs**")
        st.markdown(f"""
        | Parameter | Value |
        |---|---|
        | Greenhouse footprint | {footprint:,} ft² ({result['footprint_acres']:.2f} ac) |
        | Surface area | {result['surface_area']:,.0f} ft² |
        | DC IT load | {it_kw:,} kW |
        | PUE | {result['pue']:.2f} |
        | ERF | {erf:.2f} |
        | Cooling topology | {cooling.split(' (')[0]} |
        | Dispatch | {dispatch_choice.split(' (')[0]} |
        | Buffer | {'50,000 gal' if buffer_on else 'none'} |
        """)

    with colB:
        st.markdown("**Supply and demand**")
        st.markdown(f"""
        | Quantity | Value |
        |---|---|
        | DC continuous rate | {result['dc_rate_kw']:.0f} kW |
        | DC annual recoverable | {result['dc_annual_kwh']:,.0f} kWh/yr |
        | DC peak-week supply | {result['dc_week_kwh']:,.0f} kWh/week |
        | GH annual demand | {result['gh_annual_kwh']:,.0f} kWh/yr |
        | GH peak-week demand | {result['gh_week_kwh']:,.0f} kWh/week |
        """)

    st.markdown("---")
    st.markdown("**Headline metrics**")
    st.markdown(f"""
    | Metric | Value |
    |---|---|
    | Peak-week coverage | **{result['peak_week_coverage']*100:.2f} %** |
    | Annual DC utilization | **{result['dc_utilization']*100:.2f} %** |
    | Annual GH coverage | **{result['gh_coverage']*100:.2f} %** |
    | DC direct share of GH heat | {result['dc_direct_share']*100:.2f} % |
    | Annual surplus | {result['annual_surplus']:,.0f} kWh |
    | Annual deficit | {result['annual_deficit']:,.0f} kWh |
    | 100%-coverage footprint (decoupled) | {result['fp_100_sqft']:,.0f} ft² ({result['fp_100_acres']:.2f} ac) |
    """)


# ---------------------------------------------------------------------
# Help / teaching notes tab
# ---------------------------------------------------------------------
with tab_help:
    st.markdown("""
    ### What this model answers

    Three questions about coupling a data center to a production greenhouse
    at Nebraska Innovation Campus.

    **Q1. What DC-to-greenhouse size ratio supports the greenhouse through
    the cold season?**  Use the *Peak-week coverage* metric.  Adjust the
    greenhouse footprint slider until it reaches 100%.  That footprint is
    the largest greenhouse the current DC can cover at design-day peak.

    **Q2. Is coupling with NIC better than decoupled standalone?**  Toggle
    the dispatch topology.  Coupled always wins on both coverage and
    utilization; the interesting question is *by how much* and *what
    fraction of greenhouse heat is directly from the DC* in coupled mode.

    **Q3. Does a 50,000-gallon thermal buffer change the answer?**  Toggle
    the buffer.  Compare peak-week coverage with and without.  The buffer
    is tactical (smooths hours to days), not seasonal.

    ---

    ### Reading the metrics

    **Peak-week coverage** is the fraction of greenhouse demand during the
    coldest week (design day 0 °F for 168 hours continuous) that the DC
    can meet.  In coupled mode it is always 100% because CRES backfills.
    In decoupled mode it caps at 100% when DC oversupplies and falls
    below when greenhouse is too large.

    **DC utilization** is the fraction of DC annual recoverable heat put
    to productive use.  Coupled mode is always 100% because surplus goes
    to NIC Offices and Labs.  Decoupled mode starts low (most heat
    wasted) and rises as greenhouse grows.

    **DC direct share** (coupled mode only) is what fraction of greenhouse
    demand is delivered directly by the DC, versus imported from the
    wastewater loop via CRES.

    **100%-coverage footprint** is the greenhouse size where the current
    DC + buffer (decoupled) exactly meets peak-week demand.  A smaller
    greenhouse is DC-oversized; a larger greenhouse is DC-undersized.

    ---

    ### What this model simplifies (and why)

    - Envelope-only greenhouse heat loss.  Real greenhouses have solar
      gain, infiltration, latent transpiration, and internal gains.  Mili
      consult 002 Q-b: these partly cancel; net error on peak-week
      demand is within ±5%.
    - Nameplate IT load 24/7/365.  Real colos average 60-70% of nameplate
      (Mili consult 002 Q-d).  The 1-3 MW matched-DC range in coupled
      mode is a nameplate figure; contracted-minimum sets real coverage.
    - Coupled mode treats CRES as an infinite reservoir.  CRES design
      capacity is 26 MW, actual peak winter load ~1.8 MW; spare capacity
      of ~24 MW dwarfs any DC considered here.  Teaching-acceptable.
    - Buffer is perfectly efficient (no standing losses) and starts
      at 50% charge.
    - PUE bucketed by facility class (Mili consult 002 Q-c): academic
      HPC 1.55, enterprise colo 1.40, hyperscale 1.15.  Real PUE is a
      facility-class property, not size-continuous.

    ---

    ### Related wiki concepts

    [[Heating Degree Days]] · [[Power Usage Effectiveness]] ·
    [[Energy Reuse Factor]] · [[UNL HCC load profile]] ·
    [[Greenhouse U-value]] · [[Greenhouse heating equation]] ·
    [[A-frame greenhouse geometry]] · [[DC-to-greenhouse sizing ratio]]

    See also the four-topology comparison at `Vanili/drafts/topologies/index.html`
    and the CRES seasonal-mode note in `wiki/concepts/CRES.md`.

    ---

    *Reviewed by Mili · consult 001 (calculations deck), consult 002
    (Steps A2, B, B2).  All cross-checks pass against the step-by-step
    scripts.*
    """)
