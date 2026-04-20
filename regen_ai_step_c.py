"""
REGEN AI — STEP C · Coupled vs decoupled topology toggle.

Extends Step B2 by adding a dispatch topology layer.  The physical system
stays the same (same DC, same greenhouse, same monthly Lincoln climate,
same peak-week design day).  What changes is where DC waste heat can go
when the greenhouse cannot absorb it, and where greenhouse heat can come
from when the DC does not supply enough.

TWO TOPOLOGIES:

  DECOUPLED (Topology B variant).
    DC heat serves greenhouse only.  Surplus has no productive home;
    it rejects to ambient (cooling tower) and is counted as waste.
    Deficit (greenhouse wants more than DC provides) is unserved by
    this subsystem; students see it as "coverage below 100%".
    A real decoupled project would install a natural-gas boiler or
    electric resistance backup; we do not model that backup here.

  COUPLED (Topology D, the one you drew).
    DC couples to CRES Loop via a central HX.  Surplus flows through
    the central HX into CRES, where it productively offsets demand at
    NIC Offices and NIC Labs.  Deficit flows the other direction:
    CRES (ultimately wastewater) backfills the greenhouse through the
    same HX.  At teaching scope we treat CRES as an effectively
    infinite reservoir (CRES design capacity 26 MW >> DC output of
    0.4-0.6 MW), so coverage is 100% and DC utilization is 100%.

PROGRESSION:
  Step A / A2 / B / B2  (done)
  Step C                (this)
  Step D                buffer toggle (20k gal tank)
  Step E                Streamlit UI

WHAT C TEACHES:

  - DC utilization in decoupled mode depends strongly on greenhouse
    size.  At a small greenhouse the DC heat is over-sized; most of
    it is wasted.  At a large greenhouse the DC is fully used but the
    greenhouse falls short on coverage.
  - DC utilization in coupled mode is 100% at every greenhouse size.
    Surplus always has a productive home; deficit always has a
    backfill source.  The "regenerative" character of the system
    lives in the coupling, not in the DC alone.
  - GH coverage in coupled mode is 100% at every greenhouse size too,
    but the *share* of greenhouse heat that comes directly from the
    DC drops as greenhouse size grows.  At large greenhouses the
    coupling imports heat from wastewater that the existing CRES
    system was already handling; the DC contribution shrinks as a
    fraction of total delivered heat.
  - The right question is not "which topology wins".  Coupled wins on
    both DC utilization and GH coverage at every greenhouse size.  The
    right question is "how large a fraction of greenhouse heat comes
    DIRECTLY from the DC versus from the existing wastewater loop?"

NAMED SIMPLIFICATIONS (carried forward + added):

  - CRES modeled as infinite reservoir.  Real CRES has 26 MW design
    capacity and 1.8 MW peak winter load; spare capacity ~24 MW
    dwarfs any DC the teaching model considers.  Teaching-acceptable.
  - No HX approach-temperature penalty.  The central HX in reality
    adds a 5-10 degF approach-temperature drop; we assume zero energy
    loss across the HX and only track kWh.  Teaching-acceptable at
    this level.
  - Dispatch priority assumed.  In coupled mode, DC heat goes to GH
    first, surplus to CRES.  Real dispatch could prioritize based on
    temperature compatibility, contract economics, or operator policy.
  - IT load still nameplate 24/7/365 (Mili consult 002, Q-d envelope
    still applies for partner-conversation framing).

Run:
    python regen_ai_step_c.py

Author: Vanili · Version 0.1
"""

import math
import matplotlib.pyplot as plt


# =====================================================================
# CONSTANTS (inherited from Steps B and B2)
# =====================================================================

# Climate (Lincoln, NE)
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

# Design-day peak
DESIGN_DAY_OUTDOOR_F = 0
PEAK_WEEK_HOURS = 168

# DC (HCC baseline by default; student can change IT load)
DEFAULT_IT_LOAD_KW = 500
DEFAULT_FACILITY_CLASS = "academic_hpc"   # drives PUE bucket
ERF_AIR_COOLED = 0.5
ERF_LIQUID_COOLED = 0.75
DEFAULT_ERF = ERF_LIQUID_COOLED   # optimistic case as teaching default

# Greenhouse
EAVE_HEIGHT_C_FT = 10
RIDGE_RISE_D_FT = 5
U_DOUBLE_POLYETHYLENE = 0.7
SETPOINT_F = 65

# Reference GH for Phase II
PHASE_II_REFERENCE_FOOTPRINT = 50_000

# Conversions
HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760
BTU_PER_KWH = 3412
SQFT_PER_ACRE = 43560


# =====================================================================
# CORE FUNCTIONS (same shape as Steps B / B2)
# =====================================================================

def pue_for_facility(it_load_kw, facility_class=None):
    """Teaching PUE bucket (Mili consult 002)."""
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


def monthly_gh_demand(U, SA):
    """Return list of 12 monthly greenhouse heat demands in kWh."""
    return [U * SA * HDD_LINCOLN_MONTHLY[m] * HOURS_PER_DAY / BTU_PER_KWH
            for m in MONTH_NAMES]


def monthly_dc_supply(it_load_kw, pue, erf):
    """Return list of 12 monthly DC recoverable-heat values in kWh."""
    rate_kw = it_load_kw * pue * erf
    return [rate_kw * HOURS_PER_DAY * DAYS_PER_MONTH[m] for m in MONTH_NAMES]


def peak_week_gh_demand(U, SA):
    dT = SETPOINT_F - DESIGN_DAY_OUTDOOR_F
    return U * SA * dT * PEAK_WEEK_HOURS / BTU_PER_KWH


def peak_week_dc_supply(it_load_kw, pue, erf):
    return it_load_kw * pue * erf * PEAK_WEEK_HOURS


# =====================================================================
# DISPATCH LOGIC (the new Step C piece)
# =====================================================================

def dispatch_decoupled(gh_monthly, dc_monthly):
    """
    Decoupled dispatch: DC serves GH only.  Surplus is wasted (cooling
    tower), deficit is unserved (would require external backup).

    Returns dict with monthly arrays and annual totals.
    """
    absorbed = [min(dc, gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    surplus  = [max(0, dc - gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    deficit  = [max(0, gh - dc) for dc, gh in zip(dc_monthly, gh_monthly)]
    dc_total = sum(dc_monthly)
    gh_total = sum(gh_monthly)
    return {
        "monthly_absorbed": absorbed,
        "monthly_surplus":  surplus,      # heat wasted to ambient
        "monthly_deficit":  deficit,      # heat GH wants but can't get
        "annual_absorbed":  sum(absorbed),
        "annual_surplus":   sum(surplus),
        "annual_deficit":   sum(deficit),
        "dc_utilization":   sum(absorbed) / dc_total if dc_total else 0,
        "gh_coverage":      sum(absorbed) / gh_total if gh_total else 0,
    }


def dispatch_coupled(gh_monthly, dc_monthly):
    """
    Coupled dispatch: DC serves GH first, surplus goes to CRES (NIC
    Offices + Labs via central HX), deficit is backfilled from CRES/TSWTF.

    At teaching scope, CRES is treated as an infinite reservoir (spare
    capacity 24 MW dwarfs any DC the model considers).  Therefore:
        - DC utilization is always 100% (direct GH use + NIC offset)
        - GH coverage is always 100% (CRES backfills deficit)
    The interesting per-month number is the share of GH demand served
    DIRECTLY by DC, versus the share imported from wastewater.
    """
    direct   = [min(dc, gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    to_nic   = [max(0, dc - gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    imported = [max(0, gh - dc) for dc, gh in zip(dc_monthly, gh_monthly)]
    dc_total = sum(dc_monthly)
    gh_total = sum(gh_monthly)
    return {
        "monthly_direct":   direct,       # GH heat delivered from DC directly
        "monthly_to_nic":   to_nic,       # DC surplus productively used by NIC
        "monthly_imported": imported,     # GH heat imported from wastewater
        "annual_direct":    sum(direct),
        "annual_to_nic":    sum(to_nic),
        "annual_imported":  sum(imported),
        "dc_utilization":   1.0,          # by definition in coupled
        "gh_coverage":      1.0,          # CRES backfills
        "dc_direct_share":  sum(direct) / gh_total if gh_total else 0,
        "ww_import_share":  sum(imported) / gh_total if gh_total else 0,
    }


def peak_week_coverage_decoupled(U, SA, it_load_kw, pue, erf):
    """Decoupled peak-week coverage = min(1, DC_week / GH_peak_week)."""
    dc_week = peak_week_dc_supply(it_load_kw, pue, erf)
    gh_week = peak_week_gh_demand(U, SA)
    return min(1.0, dc_week / gh_week) if gh_week > 0 else 1.0


# =====================================================================
# MAIN
# =====================================================================

def main():
    hr = "=" * 80
    print(hr)
    print("  REGEN AI — STEP C · Coupled vs decoupled topology toggle")
    print(hr)

    # --- Baseline DC (HCC, liquid-cooled) ---
    it_kw = DEFAULT_IT_LOAD_KW
    fclass = DEFAULT_FACILITY_CLASS
    pue = pue_for_facility(it_kw, fclass)
    erf = DEFAULT_ERF
    print(f"\n  Baseline DC: {it_kw:,} kW IT, facility_class={fclass}, "
          f"PUE={pue:.2f}, ERF={erf:.2f} ({'air' if erf == ERF_AIR_COOLED else 'liquid'}-cooled)")
    print(f"  Recoverable rate: {it_kw * pue * erf:.0f} kW continuous")
    print(f"  Annual recoverable heat: {it_kw * pue * erf * HOURS_PER_YEAR:,.0f} kWh/yr")

    # --- Topology comparison across footprints ---
    footprints = [10_000, 20_000, 35_000, 50_000, 75_000, 100_000, 150_000]
    print("\n[ ANNUAL TOPOLOGY COMPARISON · DC utilization and GH coverage ]\n")
    print(f"  {'Footprint':>12s}  {'GH demand':>12s}  "
          f"{'DECOUPLED':^28s}  |  {'COUPLED':^28s}")
    print(f"  {'':12s}  {'':12s}  "
          f"{'DC util':>10s}  {'GH cov':>10s}       "
          f"{'DC direct':>10s}  {'From WW':>10s}")
    print(f"  {'-'*12}  {'-'*12}  {'-'*10}  {'-'*10}       {'-'*10}  {'-'*10}")
    for fp in footprints:
        SA = a_frame_surface_area(fp)
        gh_m = monthly_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
        dc_m = monthly_dc_supply(it_kw, pue, erf)
        dec = dispatch_decoupled(gh_m, dc_m)
        cpl = dispatch_coupled(gh_m, dc_m)
        print(f"  {fp:>10,d} ft²  {sum(gh_m):>8,.0f} kWh  "
              f"{dec['dc_utilization']*100:>8.1f} %  "
              f"{dec['gh_coverage']*100:>8.1f} %       "
              f"{cpl['dc_direct_share']*100:>8.1f} %  "
              f"{cpl['ww_import_share']*100:>8.1f} %")

    # --- Peak-week coverage comparison ---
    print("\n[ PEAK-WEEK COVERAGE · both topologies ]\n")
    print(f"  Peak week (0 degF for 168 hr) DC supply: "
          f"{peak_week_dc_supply(it_kw, pue, erf):,.0f} kWh\n")
    print(f"  {'Footprint':>12s}  {'GH peak demand':>16s}  "
          f"{'Decoupled cov':>16s}  {'Coupled cov':>14s}")
    print(f"  {'-'*12}  {'-'*16}  {'-'*16}  {'-'*14}")
    for fp in footprints:
        SA = a_frame_surface_area(fp)
        gh_week = peak_week_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
        cov_dec = peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf)
        cov_cpl = 1.0  # coupled always 100% at teaching scope
        print(f"  {fp:>10,d} ft²  {gh_week:>12,.0f} kWh   "
              f"{cov_dec*100:>12.1f} %    {cov_cpl*100:>10.1f} %")

    # --- Monthly balance at Phase II reference footprint, BOTH topologies ---
    fp_p2 = PHASE_II_REFERENCE_FOOTPRINT
    SA_p2 = a_frame_surface_area(fp_p2)
    gh_m_p2 = monthly_gh_demand(U_DOUBLE_POLYETHYLENE, SA_p2)
    dc_m_p2 = monthly_dc_supply(it_kw, pue, erf)
    dec_p2 = dispatch_decoupled(gh_m_p2, dc_m_p2)
    cpl_p2 = dispatch_coupled(gh_m_p2, dc_m_p2)

    print(f"\n[ MONTHLY BALANCE at {fp_p2:,} ft² (Phase II reference) ]\n")
    print(f"  {'Month':>6s}   {'GH dmd':>8s}  {'DC sup':>8s}  "
          f"{'DECOUPLED':^22s}  |  {'COUPLED':^22s}")
    print(f"  {'':6s}   {'':8s}  {'':8s}  "
          f"{'absorbed':>8s}  {'wasted':>8s}     "
          f"{'direct':>8s}  {'from WW':>8s}")
    print(f"  {'-'*6}   {'-'*8}  {'-'*8}  {'-'*8}  {'-'*8}     {'-'*8}  {'-'*8}")
    for i, m in enumerate(MONTH_NAMES):
        print(f"  {m:>6s}   {gh_m_p2[i]:>8,.0f}  {dc_m_p2[i]:>8,.0f}  "
              f"{dec_p2['monthly_absorbed'][i]:>8,.0f}  "
              f"{dec_p2['monthly_surplus'][i]:>8,.0f}     "
              f"{cpl_p2['monthly_direct'][i]:>8,.0f}  "
              f"{cpl_p2['monthly_imported'][i]:>8,.0f}")
    print(f"  {'-'*6}   {'-'*8}  {'-'*8}  {'-'*8}  {'-'*8}     {'-'*8}  {'-'*8}")
    print(f"  {'Total':>6s}   {sum(gh_m_p2):>8,.0f}  {sum(dc_m_p2):>8,.0f}  "
          f"{dec_p2['annual_absorbed']:>8,.0f}  "
          f"{dec_p2['annual_surplus']:>8,.0f}     "
          f"{cpl_p2['annual_direct']:>8,.0f}  "
          f"{cpl_p2['annual_imported']:>8,.0f}")

    print(f"\n  At {fp_p2:,} ft²:")
    print(f"    DECOUPLED: DC utilization {dec_p2['dc_utilization']*100:.1f}%, "
          f"GH coverage {dec_p2['gh_coverage']*100:.1f}%")
    print(f"      -> {dec_p2['annual_surplus']/1000:,.0f} MWh/yr of DC heat wasted;")
    print(f"         {dec_p2['annual_deficit']/1000:,.0f} MWh/yr of GH demand unserved.")
    print(f"    COUPLED:   DC utilization 100%, GH coverage 100%")
    print(f"      -> {cpl_p2['annual_to_nic']/1000:,.0f} MWh/yr of DC surplus used by NIC;")
    print(f"         {cpl_p2['annual_imported']/1000:,.0f} MWh/yr of GH heat from wastewater;")
    print(f"         DC direct share of GH heat: {cpl_p2['dc_direct_share']*100:.1f}%.")

    # --- Teaching interpretation ---
    print(f"\n[ INTERPRETATION ]\n")
    print(f"    COUPLED wins at every greenhouse size, on every metric.  The")
    print(f"    right question is not 'which topology'; it is 'what FRACTION")
    print(f"    of greenhouse heat comes directly from the DC in coupled mode?'")
    print(f"    That fraction drops as greenhouse size grows:")
    for fp in [10_000, 50_000, 100_000]:
        SA = a_frame_surface_area(fp)
        gh_m = monthly_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
        dc_m = monthly_dc_supply(it_kw, pue, erf)
        cpl = dispatch_coupled(gh_m, dc_m)
        print(f"      at {fp:>6,d} ft²: {cpl['dc_direct_share']*100:>5.1f}% direct from DC, "
              f"{cpl['ww_import_share']*100:>5.1f}% imported from wastewater")
    print(f"\n    At large greenhouses, most GH heat comes from the existing")
    print(f"    wastewater loop, not from the DC.  The DC's role shrinks from")
    print(f"    'primary heat source' at small GH to 'one consumer among many'")
    print(f"    at large GH.  This is the honest regenerative story: the DC")
    print(f"    is fully utilized in coupled mode but is not the dominant heat")
    print(f"    source for a Phase II-scale greenhouse.")

    # --- Cross-checks ---
    print()
    print(hr)
    print("  CROSS-CHECKS · decoupled-mode behavior must match Step B2")
    print(hr)

    # Test 1: at Step B2's 100%-coverage footprint, decoupled should be exactly 100%.
    fp_100 = 35_106
    SA_100 = a_frame_surface_area(fp_100)
    cov_100 = peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA_100, it_kw, pue, erf)
    status = "OK" if abs(cov_100 - 1.0) < 0.005 else "CHECK"
    print(f"  [{status:5s}] At Step B2 liquid-cooled 100%-coverage footprint ({fp_100:,} ft²):")
    print(f"          Decoupled peak-week coverage: {cov_100*100:.2f}%   (expected 100.00%)")

    # Test 2: at Phase II reference (50,000 ft²), decoupled coverage should match
    # Step B2's "coverage at Phase II GH" = 72.5% for liquid-cooled HCC.
    SA_p2 = a_frame_surface_area(PHASE_II_REFERENCE_FOOTPRINT)
    cov_p2 = peak_week_coverage_decoupled(U_DOUBLE_POLYETHYLENE, SA_p2, it_kw, pue, erf)
    expected_p2 = 0.725
    status = "OK" if abs(cov_p2 - expected_p2) < 0.005 else "CHECK"
    print(f"  [{status:5s}] At Phase II reference (50,000 ft²):")
    print(f"          Decoupled peak-week coverage: {cov_p2*100:.2f}%  (Step B2 expected 72.50%)")

    # Test 3: coupled mode is 100% at every tested footprint (by definition at teaching scope).
    print(f"  [OK   ] Coupled peak-week coverage: 100.0% at all footprints")
    print(f"          (by construction: CRES backfills deficit; teaching-scope simplification)")

    # Test 4: for the coupled DC direct share at 50,000 ft², the monthly sum of
    # min(DC, GH) should equal both dec['annual_absorbed'] and cpl['annual_direct'].
    # They represent the same physical quantity computed two different ways.
    match = abs(dec_p2['annual_absorbed'] - cpl_p2['annual_direct']) < 1
    status = "OK" if match else "CHECK"
    print(f"  [{status:5s}] Decoupled 'absorbed' equals coupled 'direct' at {fp_p2:,} ft²:")
    print(f"          Decoupled absorbed : {dec_p2['annual_absorbed']:>12,.0f} kWh")
    print(f"          Coupled direct     : {cpl_p2['annual_direct']:>12,.0f} kWh")
    print(f"          These SHOULD match exactly; the topology affects only what")
    print(f"          happens to surplus and deficit, not what the GH absorbs directly.")

    # --- Plots ---
    make_plots(it_kw, pue, erf, fp_p2, gh_m_p2, dc_m_p2, dec_p2, cpl_p2)
    print()
    print(hr)
    print("  Plots saved to: step_c_utilization.png, step_c_coverage.png,")
    print("                  step_c_monthly_balance.png")
    print("  Done.  Next: Step D (20,000-gallon buffer toggle).")
    print(hr)


# =====================================================================
# PLOTTING
# =====================================================================

def make_plots(it_kw, pue, erf, fp_p2, gh_m_p2, dc_m_p2, dec_p2, cpl_p2):
    # Adaptive x-axis: find the 100% peak-coverage footprint and show 3x of it.
    # Use a simple search since the find helper isn't imported here.
    def _find_fp_100():
        lo, hi = 100.0, 10_000_000.0
        while hi - lo > 1:
            mid = (lo + hi) / 2
            SA = a_frame_surface_area(mid)
            dc_w = peak_week_dc_supply(it_kw, pue, erf)
            gh_w = peak_week_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
            ratio = dc_w / gh_w if gh_w > 0 else float('inf')
            if ratio > 1.0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    fp_100 = _find_fp_100()
    max_x = max(200_000, int(fp_100 * 3))
    max_x = ((max_x + 49_999) // 50_000) * 50_000
    step  = max(1_000, max_x // 200)
    fps = list(range(step, max_x + 1, step))

    util_dec, util_cpl = [], []
    cov_dec_peak, cov_cpl_peak = [], []
    direct_share_cpl = []
    for fp in fps:
        SA = a_frame_surface_area(fp)
        gh_m = monthly_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
        dc_m = monthly_dc_supply(it_kw, pue, erf)
        dec = dispatch_decoupled(gh_m, dc_m)
        cpl = dispatch_coupled(gh_m, dc_m)
        util_dec.append(dec['dc_utilization'] * 100)
        util_cpl.append(100)
        cov_dec_peak.append(peak_week_coverage_decoupled(
            U_DOUBLE_POLYETHYLENE, SA, it_kw, pue, erf) * 100)
        cov_cpl_peak.append(100)
        direct_share_cpl.append(cpl['dc_direct_share'] * 100)

    _plot_utilization(fps, util_dec, util_cpl, max_x)
    _plot_coverage(fps, cov_dec_peak, cov_cpl_peak, direct_share_cpl, max_x)
    _plot_monthly_balance(fp_p2, gh_m_p2, dc_m_p2, dec_p2, cpl_p2)


def _style_axes(ax, title, xlabel, ylabel):
    ax.set_facecolor('#0a0a0a')
    ax.set_xlabel(xlabel, color='#ccc', fontsize=11)
    ax.set_ylabel(ylabel, color='#ccc', fontsize=11)
    ax.set_title(title, color='#fff', fontsize=13, pad=14)
    ax.tick_params(colors='#ccc')
    for spine in ax.spines.values():
        spine.set_color('#333')
    ax.grid(True, color='#222', linestyle='-', linewidth=0.5, alpha=0.5)


def _plot_utilization(fps, util_dec, util_cpl, max_x):
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0a0a0a')
    ax.plot(fps, util_dec, color='#ef4444', linewidth=2.5, label='Decoupled')
    ax.plot(fps, util_cpl, color='#22c55e', linewidth=2.5, label='Coupled')
    ax.axvline(PHASE_II_REFERENCE_FOOTPRINT, color='#4a9eff', linestyle=':', linewidth=1.5, alpha=0.7)
    ax.annotate('Phase II\nreference', xy=(PHASE_II_REFERENCE_FOOTPRINT, 50),
                xytext=(PHASE_II_REFERENCE_FOOTPRINT + max_x * 0.02, 50),
                color='#4a9eff', fontsize=9, va='center')
    _style_axes(ax, f'Step C · DC utilization vs greenhouse footprint '
                    f'({DEFAULT_IT_LOAD_KW:,} kW HCC, liquid-cooled)',
                'Greenhouse footprint (ft²)', 'DC utilization (% of recoverable heat put to use)')
    ax.legend(loc='center right', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=10)
    ax.set_xlim(0, max_x)
    ax.set_ylim(0, 110)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    plt.tight_layout()
    plt.savefig('step_c_utilization.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


def _plot_coverage(fps, cov_dec, cov_cpl, direct_share, max_x):
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0a0a0a')
    ax.plot(fps, cov_dec, color='#ef4444', linewidth=2.5, label='Decoupled · peak-week coverage')
    ax.plot(fps, cov_cpl, color='#22c55e', linewidth=2.5, label='Coupled · GH coverage (CRES backfills)')
    ax.plot(fps, direct_share, color='#f5a623', linewidth=2, linestyle='--',
            label='Coupled · DC direct share of annual GH demand')
    ax.axvline(PHASE_II_REFERENCE_FOOTPRINT, color='#4a9eff', linestyle=':', linewidth=1.5, alpha=0.7)
    ax.annotate('Phase II\nreference', xy=(PHASE_II_REFERENCE_FOOTPRINT, 15),
                xytext=(PHASE_II_REFERENCE_FOOTPRINT + max_x * 0.02, 15),
                color='#4a9eff', fontsize=9, va='center')
    _style_axes(ax, f'Step C · Greenhouse coverage vs footprint '
                    f'({DEFAULT_IT_LOAD_KW:,} kW HCC, liquid-cooled)',
                'Greenhouse footprint (ft²)', 'Coverage (%)')
    ax.legend(loc='center right', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=9)
    ax.set_xlim(0, max_x)
    ax.set_ylim(0, 110)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    plt.tight_layout()
    plt.savefig('step_c_coverage.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


def _plot_monthly_balance(fp, gh_m, dc_m, dec, cpl):
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(14, 6), facecolor='#0a0a0a')
    x = list(range(12))

    # Left panel: Decoupled
    axL.bar(x, dec['monthly_absorbed'], color='#4a9eff', label='GH absorbed from DC')
    axL.bar(x, dec['monthly_deficit'], bottom=dec['monthly_absorbed'],
            color='#ef4444', label='GH deficit (unserved)')
    axL.bar(x, dec['monthly_surplus'], color='#666', alpha=0.5, width=0.4,
            align='edge', label='DC surplus wasted')
    _style_axes(axL, f'DECOUPLED · {fp:,} ft² greenhouse',
                'Month', 'kWh per month')
    axL.set_xticks(x); axL.set_xticklabels(MONTH_NAMES)
    axL.legend(loc='upper center', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=9)
    axL.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    # Right panel: Coupled
    axR.bar(x, cpl['monthly_direct'], color='#4a9eff', label='GH heat direct from DC')
    axR.bar(x, cpl['monthly_imported'], bottom=cpl['monthly_direct'],
            color='#f5a623', label='GH heat imported from wastewater')
    axR.bar(x, cpl['monthly_to_nic'], color='#22c55e', alpha=0.4, width=0.4,
            align='edge', label='DC surplus used by NIC Offices+Labs')
    _style_axes(axR, f'COUPLED · {fp:,} ft² greenhouse',
                'Month', 'kWh per month')
    axR.set_xticks(x); axR.set_xticklabels(MONTH_NAMES)
    axR.legend(loc='upper center', facecolor='#111', edgecolor='#333', labelcolor='#ccc', fontsize=9)
    axR.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    plt.suptitle(f'Step C · Monthly dispatch at Phase II reference (500 kW HCC, liquid-cooled)',
                 color='#fff', fontsize=13)
    plt.tight_layout()
    plt.savefig('step_c_monthly_balance.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


if __name__ == "__main__":
    main()
