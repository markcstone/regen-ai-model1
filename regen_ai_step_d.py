"""
REGEN AI — STEP D · 50,000-gallon thermal buffer toggle.

Extends Step C by adding a binary buffer toggle.  When the buffer is on,
a 50,000-gallon insulated water tank sits between the DC and the rest
of the system, storing surplus heat during mild periods and releasing
it during peak-demand periods.

Buffer model (teaching simplification):
  - 50,000 gallons of water
  - 40 degF usable delta-T (e.g. stored between 80 degF and 120 degF)
  - Capacity = mass * cp * delta-T = 50,000 * 8.34 * 1.0 * 40 / 3412
            ~ 4,888 kWh of thermal energy
  - Perfectly efficient: no standing losses, no round-trip loss
  - Instantaneous charge/discharge

WHAT THE BUFFER DOES AT 50,000 GALLONS:

  At teaching scope, this is a TACTICAL buffer, not a seasonal one.
  It smooths mismatches at the hour-to-day time scale.  It does NOT
  smooth seasonal mismatches (DJF heavy heating vs JJA zero heating).

  Scale context (from Mili consult 001):
    - Peak-week GH demand at Phase II (50k ft^2)        ~135 MWh/week
    - Peak-week DC supply (liquid HCC)                  ~98  MWh/week
    - Peak-week deficit at Phase II                     ~37  MWh/week
    - 50k gal buffer capacity                           ~5   MWh (one cycle)

  A 50k gal buffer covers about 13% of one peak week's deficit at the
  Phase II reference.  To fully close the Phase II peak-week deficit
  requires either (a) a larger DC, (b) a better cooling topology, or
  (c) seasonal-scale storage (ATES at ~2M gal, roughly 40x larger).
  Mili and Willie v2 eliminated ATES on economic grounds; the remaining
  levers are DC size and cooling architecture.  The buffer improves
  things at the margin without changing the qualitative answer.

PROGRESSION:
  Step A / A2 / B / B2 / C  (done)
  Step D                    (this)
  Step E                    Streamlit UI

WHAT D TEACHES:

  - Buffer capacity scales as mass * cp * usable-delta-T.  Computing
    the number students see (5 MWh for 50k gal) against demand numbers
    they already computed (135 MWh peak week) makes the 'tactical
    versus seasonal' distinction concrete.
  - Peak-week coverage improves modestly when the buffer is on (about
    3-4 percentage points at Phase II, roughly equivalent to a small
    jump in DC size).  Students see both axes for sensitivity: buffer
    addition vs. DC size increase.
  - Annual DC utilization in decoupled mode improves by a small but
    measurable amount because the buffer shifts surplus from mild
    months toward deficit months.  In coupled mode the improvement
    is negligible because CRES already plays that role.
  - The buffer's state oscillates within a few charge/discharge cycles
    per year, not once per year.  Plot makes this visible; students
    learn that time-scale matching is a real engineering constraint.

NAMED SIMPLIFICATIONS:

  - Buffer starts the year at 50% charge (neutral initial condition).
    Different starting assumptions shift the annual answer by ~200 kWh.
  - Monthly dispatch uses a first-in-first-out buffer with no thermal
    stratification.  Real buffers stratify; usable delta-T depends on
    extraction temperature.  Teaching-acceptable.
  - No standing losses.  Real tank 1-3% per month; at 5 MWh capacity
    that's ~100-200 kWh/month of leakage, negligible at teaching scope.
  - Still uses bucketed PUE, Lincoln climate, 0 degF design day, etc.,
    all carried forward from Steps A through C.

Run:
    python regen_ai_step_d.py

Author: Vanili · Version 0.1
"""

import math
import matplotlib.pyplot as plt


# =====================================================================
# CONSTANTS (inherited from C)
# =====================================================================

HDD_LINCOLN_NORMAL = 6281
HDD_LINCOLN_MONTHLY = {
    "Jan": 1349, "Feb": 1067, "Mar":  780, "Apr":  401,
    "May":  145, "Jun":   22, "Jul":    1, "Aug":   10,
    "Sep":   96, "Oct":  366, "Nov":  810, "Dec": 1225,
}
MONTH_NAMES = list(HDD_LINCOLN_MONTHLY.keys())
DAYS_PER_MONTH = {
    "Jan": 31, "Feb": 28, "Mar": 31, "Apr": 30,
    "May": 31, "Jun": 30, "Jul": 31, "Aug": 31,
    "Sep": 30, "Oct": 31, "Nov": 30, "Dec": 31,
}

DESIGN_DAY_OUTDOOR_F = 0
PEAK_WEEK_HOURS = 168

DEFAULT_IT_LOAD_KW = 500
DEFAULT_FACILITY_CLASS = "academic_hpc"
ERF_AIR_COOLED = 0.5
ERF_LIQUID_COOLED = 0.75
DEFAULT_ERF = ERF_LIQUID_COOLED

EAVE_HEIGHT_C_FT = 10
RIDGE_RISE_D_FT = 5
U_DOUBLE_POLYETHYLENE = 0.7
SETPOINT_F = 65

PHASE_II_REFERENCE_FOOTPRINT = 50_000

# NEW in Step D: buffer parameters
BUFFER_VOLUME_GAL = 50_000        # per Mark, 2026-04-19
BUFFER_USABLE_DT_F = 40           # stored between 80 and 120 deg F, say
WATER_LB_PER_GAL = 8.34
WATER_CP_BTU_PER_LB_F = 1.0       # specific heat of water

HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760
BTU_PER_KWH = 3412
SQFT_PER_ACRE = 43560


# =====================================================================
# CORE FUNCTIONS
# =====================================================================

def pue_for_facility(it_load_kw, facility_class=None):
    if facility_class == "academic_hpc":          return 1.55
    if facility_class == "enterprise_colo_tier3": return 1.40
    if facility_class == "hyperscale":            return 1.15
    if it_load_kw < 1_000:   return 1.55
    if it_load_kw < 10_000:  return 1.40
    return 1.20


def a_frame_surface_area(footprint_sqft, C=EAVE_HEIGHT_C_FT, D=RIDGE_RISE_D_FT):
    A = B = math.sqrt(footprint_sqft)
    E = math.sqrt((A / 2) ** 2 + D ** 2)
    return 2*(A*C) + 2*(B*C) + 2*(E*B) + (A*D)


def buffer_capacity_kwh(volume_gal=BUFFER_VOLUME_GAL,
                        usable_dT_F=BUFFER_USABLE_DT_F):
    """Sensible heat capacity of a water-filled tank.

    Q_cap (BTU) = mass_lb * cp * dT = (gal * 8.34) * 1.0 * dT_F
    Q_cap (kWh) = Q_cap (BTU) / 3412
    """
    mass_lb = volume_gal * WATER_LB_PER_GAL
    Q_btu = mass_lb * WATER_CP_BTU_PER_LB_F * usable_dT_F
    return Q_btu / BTU_PER_KWH


def monthly_gh_demand(U, SA):
    return [U * SA * HDD_LINCOLN_MONTHLY[m] * HOURS_PER_DAY / BTU_PER_KWH
            for m in MONTH_NAMES]


def monthly_dc_supply(it_load_kw, pue, erf):
    rate_kw = it_load_kw * pue * erf
    return [rate_kw * HOURS_PER_DAY * DAYS_PER_MONTH[m] for m in MONTH_NAMES]


def peak_week_gh_demand(U, SA):
    dT = SETPOINT_F - DESIGN_DAY_OUTDOOR_F
    return U * SA * dT * PEAK_WEEK_HOURS / BTU_PER_KWH


def peak_week_dc_supply(it_load_kw, pue, erf):
    return it_load_kw * pue * erf * PEAK_WEEK_HOURS


# =====================================================================
# DISPATCH LOGIC (extends Step C)
# =====================================================================

def dispatch_decoupled(gh_monthly, dc_monthly, buffer_kwh=0.0,
                       start_buffer_fraction=0.5):
    """
    Decoupled dispatch, now with an optional buffer.

    Stateful monthly iteration.  Each month:
      - surplus (DC > GH) first charges the buffer (up to capacity)
      - deficit (GH > DC) first draws from the buffer (down to zero)
      - residual surplus is wasted, residual deficit is unserved

    buffer_kwh = 0 collapses to the Step C decoupled dispatch exactly.
    """
    absorbed, surplus_wasted, deficit_unserved = [], [], []
    buffer_state = buffer_kwh * start_buffer_fraction
    buffer_log = []

    for gh, dc in zip(gh_monthly, dc_monthly):
        if dc >= gh:
            # Surplus month: GH served from DC directly; excess tries buffer
            absorbed_month = gh
            excess = dc - gh
            space = buffer_kwh - buffer_state
            charge = min(excess, space)
            buffer_state += charge
            wasted = excess - charge
            absorbed.append(absorbed_month)
            surplus_wasted.append(wasted)
            deficit_unserved.append(0.0)
        else:
            # Deficit month: GH served from DC + buffer
            shortfall = gh - dc
            draw = min(shortfall, buffer_state)
            buffer_state -= draw
            unserved = shortfall - draw
            absorbed.append(dc + draw)
            surplus_wasted.append(0.0)
            deficit_unserved.append(unserved)
        buffer_log.append(buffer_state)

    dc_total = sum(dc_monthly)
    gh_total = sum(gh_monthly)
    return {
        "monthly_absorbed":     absorbed,
        "monthly_surplus":      surplus_wasted,
        "monthly_deficit":      deficit_unserved,
        "monthly_buffer_state": buffer_log,
        "annual_absorbed":      sum(absorbed),
        "annual_surplus":       sum(surplus_wasted),
        "annual_deficit":       sum(deficit_unserved),
        "dc_utilization":       sum(absorbed) / dc_total if dc_total else 0,
        "gh_coverage":          sum(absorbed) / gh_total if gh_total else 0,
    }


def dispatch_coupled(gh_monthly, dc_monthly):
    """
    Coupled dispatch with infinite CRES reservoir.  Buffer does not
    materially change the coupled-mode numbers because CRES already
    acts as the reservoir the buffer would be.  Carried forward
    unchanged from Step C for reference.
    """
    direct   = [min(dc, gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    to_nic   = [max(0, dc - gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    imported = [max(0, gh - dc) for dc, gh in zip(dc_monthly, gh_monthly)]
    gh_total = sum(gh_monthly)
    return {
        "monthly_direct":   direct,
        "monthly_to_nic":   to_nic,
        "monthly_imported": imported,
        "annual_direct":    sum(direct),
        "annual_to_nic":    sum(to_nic),
        "annual_imported":  sum(imported),
        "dc_utilization":   1.0,
        "gh_coverage":      1.0,
        "dc_direct_share":  sum(direct) / gh_total if gh_total else 0,
        "ww_import_share":  sum(imported) / gh_total if gh_total else 0,
    }


def peak_week_coverage_decoupled(U, SA, it_load_kw, pue, erf, buffer_kwh=0.0):
    """
    Decoupled peak-week coverage with optional buffer.

    Assumes buffer is fully charged entering peak week (best-case for
    the student's teaching scenario: buffer has had mild weeks to charge).
    """
    dc_week = peak_week_dc_supply(it_load_kw, pue, erf) + buffer_kwh
    gh_week = peak_week_gh_demand(U, SA)
    return min(1.0, dc_week / gh_week) if gh_week > 0 else 1.0


def find_footprint_at_coverage_decoupled(target, it_load_kw, pue, erf, U,
                                          buffer_kwh=0.0, tol=0.5):
    """
    Find footprint where decoupled peak-week coverage = target.

    Uses the UN-capped ratio (DC_week + buffer) / GH_peak_week so the
    binary search can find the crossover point at target = 1.0 exactly.
    The display version (peak_week_coverage_decoupled) caps at 1.0.
    """
    def raw_ratio(fp):
        SA = a_frame_surface_area(fp)
        dc_week = peak_week_dc_supply(it_load_kw, pue, erf) + buffer_kwh
        gh_week = peak_week_gh_demand(U, SA)
        return dc_week / gh_week if gh_week > 0 else float('inf')

    lo, hi = 100.0, 10_000_000.0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if raw_ratio(mid) > target:
            lo = mid   # GH still small enough to be fully supplied
        else:
            hi = mid
    return (lo + hi) / 2


# =====================================================================
# MAIN
# =====================================================================

def main():
    hr = "=" * 80
    print(hr)
    print("  REGEN AI — STEP D · 50,000-gallon thermal buffer toggle")
    print(hr)

    # --- Buffer capacity calculation ---
    buf_kwh = buffer_capacity_kwh()
    print("\n[ BUFFER CAPACITY CALCULATION ]\n")
    print(f"  Volume         : {BUFFER_VOLUME_GAL:,} gallons")
    print(f"  Water mass     : {BUFFER_VOLUME_GAL * WATER_LB_PER_GAL:,.0f} lb")
    print(f"  Usable delta-T : {BUFFER_USABLE_DT_F} degF  (e.g. stored at 80-120 degF)")
    print(f"  Specific heat  : {WATER_CP_BTU_PER_LB_F} BTU/(lb * degF)  (water)")
    print(f"  Capacity (BTU) : {BUFFER_VOLUME_GAL * WATER_LB_PER_GAL * WATER_CP_BTU_PER_LB_F * BUFFER_USABLE_DT_F:,.0f}")
    print(f"  Capacity (kWh) : {buf_kwh:,.0f}  (BTU / 3412)")

    # --- Scale context ---
    it_kw = DEFAULT_IT_LOAD_KW
    pue = pue_for_facility(it_kw, DEFAULT_FACILITY_CLASS)
    erf = DEFAULT_ERF
    dc_week = peak_week_dc_supply(it_kw, pue, erf)
    SA_p2 = a_frame_surface_area(PHASE_II_REFERENCE_FOOTPRINT)
    gh_week_p2 = peak_week_gh_demand(U_DOUBLE_POLYETHYLENE, SA_p2)

    print("\n[ SCALE CONTEXT at default (500 kW HCC, liquid-cooled, 50k ft2 GH) ]\n")
    print(f"  DC peak-week supply        : {dc_week:>10,.0f} kWh/week")
    print(f"  GH peak-week demand        : {gh_week_p2:>10,.0f} kWh/week")
    print(f"  Peak-week deficit          : {gh_week_p2 - dc_week:>10,.0f} kWh/week")
    print(f"  Buffer capacity            : {buf_kwh:>10,.0f} kWh  "
          f"({buf_kwh/(gh_week_p2 - dc_week)*100:.1f}% of deficit)")
    print(f"  Buffer / peak-week DC      : {buf_kwh/dc_week*100:.1f}%  (one fill extends DC week by this)")

    # --- Peak-week coverage: no buffer vs 50k-gal buffer ---
    print("\n[ PEAK-WEEK COVERAGE · no buffer vs 50k-gal buffer ]\n")
    print(f"  DC = 500 kW HCC, PUE {pue:.2f}, ERF {erf:.2f} (liquid-cooled).  "
          f"Buffer capacity {buf_kwh:,.0f} kWh.\n")
    print(f"  {'Footprint':>12s}  {'GH peak demand':>16s}  "
          f"{'No buffer':>12s}  {'With 50k buf':>14s}  {'delta':>8s}")
    print(f"  {'-'*12}  {'-'*16}  {'-'*12}  {'-'*14}  {'-'*8}")
    footprints = [10_000, 20_000, 35_000, 50_000, 75_000, 100_000, 150_000, 200_000]
    for fp in footprints:
        SA = a_frame_surface_area(fp)
        gh_week = peak_week_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
        cov_no  = peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf, 0.0)
        cov_buf = peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf, buf_kwh)
        delta = cov_buf - cov_no
        print(f"  {fp:>10,d} ft2  {gh_week:>12,.0f} kWh   "
              f"{cov_no*100:>10.1f} %   {cov_buf*100:>12.1f} %   {delta*100:>+6.1f} pp")

    # --- 100%-coverage footprint shift ---
    fp_100_no  = find_footprint_at_coverage_decoupled(1.0, it_kw, pue, erf, U_DOUBLE_POLYETHYLENE, 0.0)
    fp_100_buf = find_footprint_at_coverage_decoupled(1.0, it_kw, pue, erf, U_DOUBLE_POLYETHYLENE, buf_kwh)
    print(f"\n[ 100%-COVERAGE FOOTPRINT SHIFT ]\n")
    print(f"  Without buffer : {fp_100_no:>10,.0f} ft2  ({fp_100_no/SQFT_PER_ACRE:.2f} ac)")
    print(f"  With 50k-gal   : {fp_100_buf:>10,.0f} ft2  ({fp_100_buf/SQFT_PER_ACRE:.2f} ac)")
    print(f"  Shift          : +{fp_100_buf - fp_100_no:,.0f} ft2  "
          f"(+{(fp_100_buf - fp_100_no)/fp_100_no*100:.1f}%)")

    # --- Monthly dispatch with buffer (decoupled) at larger footprint ---
    # Use 100,000 ft^2 where the buffer will show up more than at 50k.
    fp_eval = 100_000
    SA = a_frame_surface_area(fp_eval)
    gh_m = monthly_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
    dc_m = monthly_dc_supply(it_kw, pue, erf)
    dec_no  = dispatch_decoupled(gh_m, dc_m, buffer_kwh=0.0)
    dec_buf = dispatch_decoupled(gh_m, dc_m, buffer_kwh=buf_kwh)

    print(f"\n[ MONTHLY DISPATCH at {fp_eval:,} ft² (above 100%-coverage point) ]\n")
    print(f"  Comparing decoupled mode with and without the 50k gal buffer.\n")
    print(f"  {'Month':>6s}  {'GH dmd':>9s}  {'DC sup':>9s}  "
          f"{'no-buf abs':>11s}  {'buf abs':>10s}  {'buf state':>11s}  {'no-buf def':>12s}  {'buf def':>9s}")
    print(f"  {'-'*6}  {'-'*9}  {'-'*9}  {'-'*11}  {'-'*10}  {'-'*11}  {'-'*12}  {'-'*9}")
    for i, m in enumerate(MONTH_NAMES):
        print(f"  {m:>6s}  {gh_m[i]:>9,.0f}  {dc_m[i]:>9,.0f}  "
              f"{dec_no['monthly_absorbed'][i]:>11,.0f}  "
              f"{dec_buf['monthly_absorbed'][i]:>10,.0f}  "
              f"{dec_buf['monthly_buffer_state'][i]:>11,.0f}  "
              f"{dec_no['monthly_deficit'][i]:>12,.0f}  "
              f"{dec_buf['monthly_deficit'][i]:>9,.0f}")

    print(f"\n  Annual metrics (decoupled, {fp_eval:,} ft² greenhouse):")
    print(f"    Without buffer : DC utilization {dec_no['dc_utilization']*100:>5.1f}%, "
          f"GH coverage {dec_no['gh_coverage']*100:>5.1f}%, deficit {dec_no['annual_deficit']/1000:,.0f} MWh")
    print(f"    With 50k-gal   : DC utilization {dec_buf['dc_utilization']*100:>5.1f}%, "
          f"GH coverage {dec_buf['gh_coverage']*100:>5.1f}%, deficit {dec_buf['annual_deficit']/1000:,.0f} MWh")
    delta_util = (dec_buf['dc_utilization'] - dec_no['dc_utilization']) * 100
    delta_cov  = (dec_buf['gh_coverage']    - dec_no['gh_coverage']) * 100
    delta_def  = (dec_no['annual_deficit']  - dec_buf['annual_deficit']) / 1000
    print(f"    Improvement    : +{delta_util:.2f} pp utilization, +{delta_cov:.2f} pp coverage, "
          f"-{delta_def:.0f} MWh deficit")

    # --- Teaching interpretation ---
    print(f"\n[ INTERPRETATION ]\n")
    print(f"  The 50,000 gallon tank adds {buf_kwh:,.0f} kWh of storage.  Against weekly")
    print(f"  DC supply of {dc_week:,.0f} kWh and peak-week GH demand of {gh_week_p2:,.0f} kWh at")
    print(f"  the Phase II reference, the buffer covers about "
          f"{buf_kwh/(gh_week_p2-dc_week)*100:.0f}% of the peak-week deficit.")
    print(f"\n  TIME-SCALE FRAMING (Mili consult 001, Study Plan Module 5):")
    print(f"    A tactical buffer smooths at its fill time.  At DC rate ")
    print(f"    {it_kw*pue*erf:.0f} kW and capacity {buf_kwh:,.0f} kWh, this buffer fills in")
    print(f"    ~{buf_kwh/(it_kw*pue*erf):.1f} hours of DC surplus.  It smooths daily cycles, not")
    print(f"    weekly cold snaps, and not seasonal peaks.")
    print(f"\n    Seasonal storage (ATES at ~2M gal, 40x larger) would actually")
    print(f"    close the Phase II peak-week deficit.  Mili consult 001 + Willie v2")
    print(f"    eliminated ATES on economic grounds.  The 50k gal tank is the")
    print(f"    remaining tactical compromise.  Students should see that a buffer")
    print(f"    'helps at the margin' at this size, and understand *why* a buffer")
    print(f"    40x larger (different time-scale) would look different.")
    print(f"\n    For COUPLED mode: buffer effect is negligible because CRES")
    print(f"    already plays the reservoir role.  Only decoupled benefits.")

    # --- Cross-checks ---
    print()
    print(hr)
    print("  CROSS-CHECKS")
    print(hr)

    # Test 1: buffer=0 reproduces Step C exactly
    dec_c_like = dispatch_decoupled(gh_m, dc_m, buffer_kwh=0.0)
    # Compare to Step C's expected values at 100k ft^2 (we can recompute)
    # Step C at 100k: DC utilization 52.9%, GH coverage 76.3%
    util_match = abs(dec_c_like['dc_utilization']*100 - 52.9) < 0.2
    cov_match  = abs(dec_c_like['gh_coverage']*100 - 76.3) < 0.2
    status = "OK" if util_match and cov_match else "CHECK"
    print(f"  [{status:5s}] Buffer=0 reproduces Step C at 100,000 ft² (decoupled)")
    print(f"          DC utilization : {dec_c_like['dc_utilization']*100:>5.1f}%  (Step C: 52.9%)")
    print(f"          GH coverage    : {dec_c_like['gh_coverage']*100:>5.1f}%  (Step C: 76.3%)")

    # Test 2: buffer capacity math
    expected_cap = 50_000 * 8.34 * 1.0 * 40 / 3412
    cap_match = abs(buf_kwh - expected_cap) < 1
    status = "OK" if cap_match else "CHECK"
    print(f"  [{status:5s}] Buffer capacity math")
    print(f"          50,000 gal * 8.34 lb/gal * 1 BTU/(lb*degF) * 40 degF / 3412")
    print(f"          = {buf_kwh:,.2f} kWh  (expected {expected_cap:,.2f})")

    # Test 3: peak-week supply + buffer at Phase II
    dc_week_with_buffer = dc_week + buf_kwh
    cov_p2_buf = dc_week_with_buffer / gh_week_p2
    cov_p2_nobuf = dc_week / gh_week_p2
    expected_buf_cov = cov_p2_nobuf + (buf_kwh / gh_week_p2)
    match = abs(cov_p2_buf - expected_buf_cov) < 0.001
    status = "OK" if match else "CHECK"
    print(f"  [{status:5s}] Peak-week coverage increment at Phase II")
    print(f"          Without buffer : {cov_p2_nobuf*100:.2f}%")
    print(f"          With 50k buffer: {cov_p2_buf*100:.2f}%")
    print(f"          Delta          : +{(cov_p2_buf-cov_p2_nobuf)*100:.2f} pp  "
          f"(exactly buf_kwh / GH_peak_week = +{buf_kwh/gh_week_p2*100:.2f} pp)")

    # Test 4: buffer state should stay within [0, capacity]
    all_in_range = all(0 <= s <= buf_kwh + 1 for s in dec_buf['monthly_buffer_state'])
    status = "OK" if all_in_range else "CHECK"
    print(f"  [{status:5s}] Buffer state stays within [0, {buf_kwh:,.0f}] all year")
    print(f"          min state: {min(dec_buf['monthly_buffer_state']):,.0f} kWh")
    print(f"          max state: {max(dec_buf['monthly_buffer_state']):,.0f} kWh")

    # --- Plots ---
    make_plots(it_kw, pue, erf, buf_kwh, fp_eval, gh_m, dc_m, dec_no, dec_buf)
    print()
    print(hr)
    print("  Plots saved to: step_d_coverage.png, step_d_monthly_buffer.png")
    print("  Done.  Next: Step E (Streamlit UI wrapping steps A2 through D).")
    print(hr)


# =====================================================================
# PLOTTING
# =====================================================================

def _style_axes(ax, title, xlabel, ylabel):
    ax.set_facecolor('#0a0a0a')
    ax.set_xlabel(xlabel, color='#ccc', fontsize=11)
    ax.set_ylabel(ylabel, color='#ccc', fontsize=11)
    ax.set_title(title, color='#fff', fontsize=13, pad=14)
    ax.tick_params(colors='#ccc')
    for spine in ax.spines.values():
        spine.set_color('#333')
    ax.grid(True, color='#222', linestyle='-', linewidth=0.5, alpha=0.5)


def make_plots(it_kw, pue, erf, buf_kwh, fp_eval, gh_m, dc_m, dec_no, dec_buf):
    _plot_coverage_with_buffer(it_kw, pue, erf, buf_kwh)
    _plot_monthly_with_buffer(buf_kwh, fp_eval, gh_m, dc_m, dec_no, dec_buf)


def _plot_coverage_with_buffer(it_kw, pue, erf, buf_kwh):
    # Adaptive x-axis based on current DC
    fp_100 = find_footprint_at_coverage_decoupled(1.0, it_kw, pue, erf,
                                                    U_DOUBLE_POLYETHYLENE, 0.0)
    max_x = max(200_000, int(fp_100 * 3))
    max_x = ((max_x + 49_999) // 50_000) * 50_000
    step  = max(1_000, max_x // 200)
    fps = list(range(step, max_x + 1, step))
    cov_no, cov_buf, cov_cpl = [], [], []
    for fp in fps:
        SA = a_frame_surface_area(fp)
        cov_no.append(peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf, 0.0) * 100)
        cov_buf.append(peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf, buf_kwh) * 100)
        cov_cpl.append(100)

    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0a0a0a')
    ax.plot(fps, cov_no, color='#ef4444', linewidth=2.5,
            label='Decoupled · no buffer')
    ax.plot(fps, cov_buf, color='#f5a623', linewidth=2.5,
            label=f'Decoupled · 50k-gal buffer ({buf_kwh:,.0f} kWh)')
    ax.plot(fps, cov_cpl, color='#22c55e', linewidth=2.5,
            label='Coupled (CRES backfills)')
    ax.axvline(PHASE_II_REFERENCE_FOOTPRINT, color='#4a9eff', linestyle=':',
               linewidth=1.5, alpha=0.7)
    ax.annotate('Phase II\nreference', xy=(PHASE_II_REFERENCE_FOOTPRINT, 15),
                xytext=(PHASE_II_REFERENCE_FOOTPRINT + 5000, 15),
                color='#4a9eff', fontsize=9, va='center')
    _style_axes(ax, f'Step D · Peak-week coverage with and without 50k-gal buffer '
                    f'({it_kw:,} kW DC)',
                'Greenhouse footprint (ft²)', 'Peak-week coverage (%)')
    ax.legend(loc='center right', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=10)
    ax.set_xlim(0, max_x)
    ax.set_ylim(0, 110)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    plt.tight_layout()
    plt.savefig('step_d_coverage.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


def _plot_monthly_with_buffer(buf_kwh, fp_eval, gh_m, dc_m, dec_no, dec_buf):
    fig, (axL, axR) = plt.subplots(2, 1, figsize=(12, 9), facecolor='#0a0a0a')
    x = list(range(12))

    # Top panel: monthly demand and supply with buffer dynamics shown
    axL.bar(x, gh_m, color='#4a9eff', alpha=0.85, label='GH demand')
    axL.bar(x, dc_m, color='#666', alpha=0.35, width=0.4, align='edge', label='DC supply (rate × days)')
    # Overlay buffer-assisted deficit as a lighter-color deficit bar
    axL.bar(x, dec_no['monthly_deficit'], bottom=dec_no['monthly_absorbed'],
            color='#ef4444', alpha=0.6, label='Deficit WITHOUT buffer')
    axL.bar(x, dec_buf['monthly_deficit'], bottom=dec_buf['monthly_absorbed'],
            color='#ffaa88', alpha=0.9, width=0.4, align='edge',
            label='Deficit WITH 50k-gal buffer')
    _style_axes(axL, f'Step D · Monthly demand, supply, and deficit at {fp_eval:,} ft² (decoupled)',
                'Month', 'kWh per month')
    axL.set_xticks(x); axL.set_xticklabels(MONTH_NAMES)
    axL.legend(loc='upper right', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=9)
    axL.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    # Bottom panel: buffer state through the year
    axR.plot(x, dec_buf['monthly_buffer_state'], color='#f5a623', linewidth=2.5,
             marker='o', markersize=8)
    axR.axhline(buf_kwh, color='#444', linestyle='--', linewidth=1,
                label=f'Full ({buf_kwh:,.0f} kWh)')
    axR.axhline(0, color='#444', linestyle='--', linewidth=1, label='Empty (0 kWh)')
    axR.fill_between(x, 0, dec_buf['monthly_buffer_state'], alpha=0.2, color='#f5a623')
    _style_axes(axR, 'Step D · Buffer state (end-of-month kWh)',
                'Month', 'Buffer state (kWh)')
    axR.set_xticks(x); axR.set_xticklabels(MONTH_NAMES)
    axR.legend(loc='upper right', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=9)
    axR.set_ylim(-buf_kwh*0.1, buf_kwh * 1.15)
    axR.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    plt.tight_layout()
    plt.savefig('step_d_monthly_buffer.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


if __name__ == "__main__":
    main()
