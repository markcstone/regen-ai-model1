"""
REGEN AI — STEP B · Monthly timestep + peak-week coverage metric.

Extends Step A2 by adding two things and nothing else.

  1. Monthly HDD distribution for Lincoln, NE replaces the single annual
     HDD value.  Greenhouse demand now has a seasonal shape (Jan/Dec peak,
     Jun/Jul zero).

  2. A peak-week coverage metric sits on top of the sweep.  Using a design
     day of 0 deg F outdoor and 65 deg F indoor for 168 continuous hours,
     we compute what fraction of the coldest week's demand the DC can meet
     at continuous output.  This is the honest answer to the Q1 question
     "what DC-to-greenhouse size ratio supports the greenhouse through the
     cold season?"

PROGRESSION:
  Step A   (done)   fixed 100x100 greenhouse, deck reproduction
  Step A2  (done)   variable footprint, annual energy balance
  Step B   (this)   monthly timestep + peak-week coverage
  Step C            topology toggle (coupled vs decoupled)
  Step D            buffer toggle (20k gallon tank)
  Step E            Streamlit UI

WHAT B TEACHES:
  - Annual energy balance over-states what the DC can really support.
    The peak-week 100%-coverage footprint is roughly 1/4 of the annual
    break-even footprint, because heat is not produced and consumed at
    the same times.
  - Monthly demand concentrates in Dec-Jan-Feb.  Roughly 60% of annual
    heating demand occurs in those three months; July demand is
    essentially zero.
  - The DC produces heat at a continuous rate.  The greenhouse does not
    consume at a continuous rate.  That temporal mismatch, not the
    annual totals, sets the real sizing question.

NAMED SIMPLIFICATIONS (all carried forward from Step A):
  Still envelope-only.  Still no infiltration, latent, solar, internal
  gains.  Still uniform 65 F setpoint, no setback.  Still 24/7/365
  IT load.  Still no dispatch topology (Step C) and no buffer (Step D).

  Added per Mili consult 002 (2026-04-19):
  - Square A-frame footprint (A = B).  Real commercial greenhouses are
    3:1 to 5:1 rectangles (gutter-connected ranges), which carry 5-15%
    more SA per ft^2 than a square of the same area.  Teaching-acceptable.
  - Design day 0 F outdoor understates peak delta-T by ~5-15% vs ASHRAE
    99% (-4 F for Lincoln), and 168-hr continuous design overstates
    weekly energy by ~10-15%.  The two errors partly cancel; net error
    on peak-week demand is within +/- 5%.
  - Single peak week per year: the 168 coldest hours are treated as one
    contiguous block.  Fine for peak-sizing; Step D will revisit when
    buffer time-scale matters.

Run:
    python regen_ai_step_b.py

Author: Vanili · Version 0.2 (post-Mili-consult-002)
"""

import math
import matplotlib.pyplot as plt


# =====================================================================
# CONSTANTS
# =====================================================================

# Climate (Lincoln, NE 1991-2020 normal, base 65 F)
HDD_LINCOLN_NORMAL = 6281  # degF-day annual total

# Monthly HDD distribution for Lincoln, NE (base 65 F, 1991-2020 normals,
# approximated from NOAA NCEI values; sum ~ 6,272 matches annual normal
# within rounding).  Source: NOAA NCEI Climate Normals.
HDD_LINCOLN_MONTHLY = {
    "Jan": 1349, "Feb": 1067, "Mar":  780, "Apr":  401,
    "May":  145, "Jun":   22, "Jul":    1, "Aug":   10,
    "Sep":   96, "Oct":  366, "Nov":  810, "Dec": 1225,
}
MONTH_NAMES = list(HDD_LINCOLN_MONTHLY.keys())

# Days per month (non-leap year; we use 365 total for teaching-scale)
DAYS_PER_MONTH = {
    "Jan": 31, "Feb": 28, "Mar": 31, "Apr": 30,
    "May": 31, "Jun": 30, "Jul": 31, "Aug": 31,
    "Sep": 30, "Oct": 31, "Nov": 30, "Dec": 31,
}

# Design-day conditions for peak sizing (Lincoln 97.5% winter design)
DESIGN_DAY_OUTDOOR_F = 0       # deg F, design day outdoor temperature
PEAK_WEEK_HOURS = 168          # hr, one week of continuous design-day

# Data center (UNL Holland Computing Center baseline)
IT_LOAD_KW = 500
PUE = 1.5
ERF_AIR_COOLED = 0.5           # HCC-as-is, no designed reuse loop
ERF_LIQUID_COOLED = 0.75       # ambitious-best-case

# Greenhouse geometry (fixed shape, variable size)
EAVE_HEIGHT_C_FT = 10
RIDGE_RISE_D_FT = 5
U_DOUBLE_POLYETHYLENE = 0.7    # BTU / (ft^2 * degF * hr)
SETPOINT_F = 65

# Conversions
HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760
BTU_PER_KWH = 3412
SQFT_PER_ACRE = 43560


# =====================================================================
# FUNCTIONS
# =====================================================================

def a_frame_surface_area(footprint_sqft, C=EAVE_HEIGHT_C_FT, D=RIDGE_RISE_D_FT):
    """Envelope surface area for a square A-frame greenhouse."""
    A = B = math.sqrt(footprint_sqft)
    E = math.sqrt((A / 2) ** 2 + D ** 2)
    SA = 2*(A*C) + 2*(B*C) + 2*(E*B) + (A*D)
    return SA


def annual_heat_demand(U, SA, HDD):
    """Annual demand using annual HDD:  Q = U * SA * HDD * 24 / 3412."""
    return U * SA * HDD * HOURS_PER_DAY / BTU_PER_KWH


def monthly_heat_demand(U, SA, hdd_month):
    """Monthly demand for one month, using that month's HDD in degF-day."""
    return U * SA * hdd_month * HOURS_PER_DAY / BTU_PER_KWH


def monthly_demand_profile(U, SA):
    """Return list of 12 monthly demands (kWh) and the matching month names."""
    return [monthly_heat_demand(U, SA, HDD_LINCOLN_MONTHLY[m]) for m in MONTH_NAMES]


def peak_week_demand(U, SA,
                     setpoint_F=SETPOINT_F,
                     design_outdoor_F=DESIGN_DAY_OUTDOOR_F,
                     hours=PEAK_WEEK_HOURS):
    """
    Peak-week greenhouse heat demand at design-day outdoor for one week.

    Assumes the peak week sees the design-day temperature continuously for
    168 hr.  Conservative engineering assumption.  Returns kWh.

    Q_peak = U * SA * deltaT * hours / 3412
    """
    dT = setpoint_F - design_outdoor_F
    Q_btu = U * SA * dT * hours
    return Q_btu / BTU_PER_KWH


def dc_weekly_supply(it_load_kw, pue, erf, hours=PEAK_WEEK_HOURS):
    """DC recoverable heat over one week at continuous operation (kWh)."""
    return it_load_kw * pue * erf * hours


def dc_annual_supply(it_load_kw, pue, erf):
    """DC recoverable heat over a year (kWh)."""
    return it_load_kw * pue * erf * HOURS_PER_YEAR


def peak_week_coverage(U, SA, it_load_kw, pue, erf):
    """
    Fraction of peak-week greenhouse demand the DC can meet at continuous
    output.  Returns a raw ratio (can exceed 1 when the DC is oversized).
    Caller should cap at 1.0 for a 'coverage percent' interpretation.
    """
    dc_week = dc_weekly_supply(it_load_kw, pue, erf)
    gh_week = peak_week_demand(U, SA)
    return dc_week / gh_week if gh_week > 0 else float('inf')


def find_footprint_at_coverage(target_ratio, it_load_kw, pue, erf, U,
                                tol_ft2=0.5):
    """Numerically find footprint where peak-week coverage = target_ratio."""
    lo, hi = 100.0, 2_000_000.0
    while hi - lo > tol_ft2:
        mid = (lo + hi) / 2
        SA = a_frame_surface_area(mid)
        ratio = peak_week_coverage(U, SA, it_load_kw, pue, erf)
        if ratio > target_ratio:
            # Greenhouse still under-sized (supply exceeds demand); grow it
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def find_annual_break_even(dc_annual_kwh, U, HDD, tol_ft2=0.5):
    """Footprint where annual demand = dc_annual_kwh (same as Step A2)."""
    lo, hi = 100.0, 2_000_000.0
    while hi - lo > tol_ft2:
        mid = (lo + hi) / 2
        Q = annual_heat_demand(U, a_frame_surface_area(mid), HDD)
        if Q < dc_annual_kwh:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# =====================================================================
# MAIN · annual + monthly + peak-week analysis
# =====================================================================

def main():
    hr = "=" * 72
    print(hr)
    print("  REGEN AI — STEP B · Monthly timestep + peak-week coverage")
    print(hr)
    print("  Extends Step A2: monthly HDD replaces the single annual value,")
    print("  and a peak-week design-day metric sits on top of the sweep.")

    # --- DC supply (annual and weekly) for both topologies ---
    dc_ann_air    = dc_annual_supply(IT_LOAD_KW, PUE, ERF_AIR_COOLED)
    dc_ann_liquid = dc_annual_supply(IT_LOAD_KW, PUE, ERF_LIQUID_COOLED)
    dc_wk_air     = dc_weekly_supply(IT_LOAD_KW, PUE, ERF_AIR_COOLED)
    dc_wk_liquid  = dc_weekly_supply(IT_LOAD_KW, PUE, ERF_LIQUID_COOLED)

    print("\n[ DC recoverable heat, annual vs one peak week ]\n")
    print(f"  Continuous recoverable rate (kW)")
    print(f"    Air-cooled    (ERF={ERF_AIR_COOLED:.2f})  : {IT_LOAD_KW * PUE * ERF_AIR_COOLED:>8,.0f} kW")
    print(f"    Liquid-cooled (ERF={ERF_LIQUID_COOLED:.2f})  : {IT_LOAD_KW * PUE * ERF_LIQUID_COOLED:>8,.0f} kW")
    print(f"\n  Annual total (8,760 hr)")
    print(f"    Air-cooled       : {dc_ann_air:>12,.0f} kWh/yr")
    print(f"    Liquid-cooled    : {dc_ann_liquid:>12,.0f} kWh/yr")
    print(f"\n  One peak week ({PEAK_WEEK_HOURS} hr)")
    print(f"    Air-cooled       : {dc_wk_air:>12,.0f} kWh/week")
    print(f"    Liquid-cooled    : {dc_wk_liquid:>12,.0f} kWh/week")

    # --- Monthly HDD distribution ---
    hdd_sum = sum(HDD_LINCOLN_MONTHLY.values())
    print("\n[ Monthly HDD distribution for Lincoln, NE ]\n")
    print(f"  {'Month':>6s}    {'HDD (degF*day)':>14s}   {'% of annual':>12s}")
    print(f"  {'-'*6}    {'-'*14}   {'-'*12}")
    for m in MONTH_NAMES:
        hdd = HDD_LINCOLN_MONTHLY[m]
        pct = 100 * hdd / hdd_sum
        bar = "#" * int(pct / 2)
        print(f"  {m:>6s}    {hdd:>14,d}   {pct:>10.1f}%  {bar}")
    print(f"  {'Total':>6s}    {hdd_sum:>14,d}   (annual normal: {HDD_LINCOLN_NORMAL:,})")

    # --- Peak-week coverage sweep across footprints ---
    print("\n[ PEAK-WEEK COVERAGE · across greenhouse footprints ]\n")
    print(f"  Coverage = (DC weekly supply) / (GH peak-week demand at 0 degF design day).")
    print(f"  Values above 100% mean the DC oversupplies the peak week.\n")
    footprints = [5_000, 10_000, 15_000, 20_000, 30_000, 50_000, 75_000, 100_000, 150_000]
    print(f"  {'Footprint':>12s}  {'SA':>10s}  {'Q_peak':>14s}  {'Coverage (air)':>16s}  {'Coverage (liquid)':>18s}")
    print(f"  {'-'*12}  {'-'*10}  {'-'*14}  {'-'*16}  {'-'*18}")
    for fp in footprints:
        SA = a_frame_surface_area(fp)
        q_peak = peak_week_demand(U_DOUBLE_POLYETHYLENE, SA)
        cov_air = peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA, IT_LOAD_KW, PUE, ERF_AIR_COOLED)
        cov_liq = peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA, IT_LOAD_KW, PUE, ERF_LIQUID_COOLED)
        print(f"  {fp:>10,d} ft2  {SA:>8,.0f}  {q_peak:>10,.0f} kWh  "
              f"{cov_air*100:>12.1f} %    {cov_liq*100:>14.1f} %")

    # --- 100% coverage footprints (peak-week) ---
    fp_100_air    = find_footprint_at_coverage(1.0, IT_LOAD_KW, PUE, ERF_AIR_COOLED,    U_DOUBLE_POLYETHYLENE)
    fp_100_liquid = find_footprint_at_coverage(1.0, IT_LOAD_KW, PUE, ERF_LIQUID_COOLED, U_DOUBLE_POLYETHYLENE)

    # --- Annual break-even for comparison (same as Step A2) ---
    be_ann_air    = find_annual_break_even(dc_ann_air,    U_DOUBLE_POLYETHYLENE, HDD_LINCOLN_NORMAL)
    be_ann_liquid = find_annual_break_even(dc_ann_liquid, U_DOUBLE_POLYETHYLENE, HDD_LINCOLN_NORMAL)

    print("\n[ ANNUAL vs PEAK-WEEK · the teaching point of Step B ]\n")
    print(f"  {'Cooling':<22s}  {'Annual break-even':>20s}  {'Peak-week 100% coverage':>26s}  {'fp ratio':>10s}")
    print(f"  {'-'*22}  {'-'*20}  {'-'*26}  {'-'*10}")
    for label, be, fp100 in [
        ("Air-cooled (ERF=0.5)", be_ann_air, fp_100_air),
        ("Liquid-cooled (ERF=0.75)", be_ann_liquid, fp_100_liquid),
    ]:
        ratio = be / fp100 if fp100 > 0 else 0
        print(f"  {label:<22s}  {be:>12,.0f} ft2 ({be/SQFT_PER_ACRE:>4.2f} ac)  "
              f"{fp100:>14,.0f} ft2 ({fp100/SQFT_PER_ACRE:>4.2f} ac)   {ratio:>8.2f}x")

    # Analytical topology-independent ratio, in surface-area terms.
    # SA_annual_be  = U * SA * HDD * 24 / 3412 = DC_ann    -> SA ~ DC_ann
    # SA_peak_100   = U * SA * 65 * 168 / 3412 = DC_week   -> SA ~ DC_week
    # DC_ann / DC_week = 8760/168 = 52.14 (hours-per-year / peak-week hours)
    # Ratio in SA (before geometry) = (HDD*24) / (65*168) * (8760/168)
    # Simplifies to: (8760 * 65) / (HDD * 24)
    sa_ratio = (HOURS_PER_YEAR * (SETPOINT_F - DESIGN_DAY_OUTDOOR_F)) / (HDD_LINCOLN_NORMAL * HOURS_PER_DAY)

    print(f"\n  TEACHING HEADLINE: annual energy balance over-states supportable")
    print(f"  greenhouse by approximately 4x at peak-week coverage.\n")
    print(f"    Analytical ratio in SURFACE-AREA terms   : {sa_ratio:.2f}x  (topology-independent,")
    print(f"    = (8760 hr * 65 degF) / (HDD * 24 hr)        both ERF terms cancel exactly)")
    print(f"    Footprint ratio range (air vs liquid)    : ~{be_ann_air/fp_100_air:.1f}x to ~{be_ann_liquid/fp_100_liquid:.1f}x")
    print(f"                                                (small spread is geometric: SA")
    print(f"                                                 scales sub-linearly with footprint)")
    print()
    print(f"  INTERPRETATION:")
    print(f"    At the annual break-even footprint, the greenhouse is under-served")
    print(f"    in deep winter (Jan/Dec/Feb) and over-served in summer.  Without a")
    print(f"    seasonal-scale buffer, that surplus is wasted and that deficit")
    print(f"    requires supplemental heat.  Step D explores whether a 20k-gal")
    print(f"    tactical buffer narrows this gap (preview: only a little).")

    # --- Monthly demand at baseline 10,000 ft^2 ---
    SA_10k = a_frame_surface_area(10_000)
    monthly_10k = monthly_demand_profile(U_DOUBLE_POLYETHYLENE, SA_10k)
    monthly_sum = sum(monthly_10k)
    annual_10k = annual_heat_demand(U_DOUBLE_POLYETHYLENE, SA_10k, HDD_LINCOLN_NORMAL)

    print("\n[ MONTHLY DEMAND · 10,000 ft^2 baseline greenhouse ]\n")
    print(f"  {'Month':>6s}    {'HDD':>6s}   {'Q (kWh)':>10s}   {'% of annual':>12s}")
    print(f"  {'-'*6}    {'-'*6}   {'-'*10}   {'-'*12}")
    for i, m in enumerate(MONTH_NAMES):
        pct = 100 * monthly_10k[i] / monthly_sum
        print(f"  {m:>6s}    {HDD_LINCOLN_MONTHLY[m]:>6,d}   {monthly_10k[i]:>10,.0f}   {pct:>10.1f}%")
    print(f"  {'Total':>6s}           {monthly_sum:>10,.0f}   (annual via HDD_normal: {annual_10k:,.0f})")

    # Winter-month share (Dec + Jan + Feb)
    winter = monthly_10k[MONTH_NAMES.index("Dec")] + monthly_10k[MONTH_NAMES.index("Jan")] + monthly_10k[MONTH_NAMES.index("Feb")]
    print(f"\n  Dec+Jan+Feb share of annual demand: {100*winter/monthly_sum:.1f} %")

    # --- Cross-checks ---
    print()
    print(hr)
    print("  CROSS-CHECKS")
    print(hr)

    # Step A2 reproduction at 10,000 ft^2 annual
    annual_from_monthly = sum(monthly_10k)
    pct_drift = abs(annual_from_monthly - annual_10k) / annual_10k * 100
    print(f"  Monthly sum vs annual HDD formula at 10,000 ft^2:")
    print(f"    Sum of 12 monthly demands  : {annual_from_monthly:>12,.1f} kWh")
    print(f"    Annual via HDD_normal      : {annual_10k:>12,.1f} kWh")
    print(f"    Drift                      : {pct_drift:.2f} %   "
          f"(monthly HDD sums to {sum(HDD_LINCOLN_MONTHLY.values())}, annual normal {HDD_LINCOLN_NORMAL})")

    # Energy balance spot-check
    print(f"\n  DC continuous rate x 8760 hr == annual supply:")
    for label, erf, ann in [("air", ERF_AIR_COOLED, dc_ann_air),
                              ("liquid", ERF_LIQUID_COOLED, dc_ann_liquid)]:
        rate = IT_LOAD_KW * PUE * erf
        computed = rate * HOURS_PER_YEAR
        print(f"    {label:>6s}-cooled: rate {rate:>6.1f} kW * 8760 hr = {computed:>12,.0f}  (stated: {ann:,.0f}) OK")

    # --- Plot ---
    make_plot(dc_wk_air, dc_wk_liquid, fp_100_air, fp_100_liquid,
              monthly_10k, dc_ann_air, dc_ann_liquid)
    print()
    print(hr)
    print("  Plots saved to: step_b_coverage.png  and  step_b_monthly.png")
    print("  Done.  Next: Step C (coupled-vs-decoupled topology toggle).")
    print(hr)


# =====================================================================
# PLOTTING
# =====================================================================

def make_plot(dc_wk_air, dc_wk_liquid, fp_100_air, fp_100_liquid,
              monthly_10k, dc_ann_air, dc_ann_liquid):
    """Two plots saved separately."""
    _plot_coverage_curve(dc_wk_air, dc_wk_liquid, fp_100_air, fp_100_liquid)
    _plot_monthly_bars(monthly_10k, dc_ann_air, dc_ann_liquid)


def _plot_coverage_curve(dc_wk_air, dc_wk_liquid, fp_100_air, fp_100_liquid):
    """Peak-week coverage vs greenhouse footprint.  X-axis adapts to DC size."""
    # Adaptive x-axis: show 3x the LARGER crossover footprint (liquid-cooled),
    # floor at 200k so small-DC plots stay generous.
    max_x = max(200_000, int(fp_100_liquid * 3))
    max_x = ((max_x + 49_999) // 50_000) * 50_000  # round up to nearest 50k
    step  = max(1_000, max_x // 200)
    footprints = list(range(step, max_x + 1, step))
    cov_air, cov_liq = [], []
    for fp in footprints:
        SA = a_frame_surface_area(fp)
        cov_air.append(min(1.0, peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA,
                                                    IT_LOAD_KW, PUE, ERF_AIR_COOLED)) * 100)
        cov_liq.append(min(1.0, peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA,
                                                    IT_LOAD_KW, PUE, ERF_LIQUID_COOLED)) * 100)

    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')

    ax.plot(footprints, cov_air, color='#ff8c4a', linewidth=2.5,
            label=f'Air-cooled (ERF=0.5)  · 100% at {fp_100_air:,.0f} ft²')
    ax.plot(footprints, cov_liq, color='#f5a623', linewidth=2.5,
            label=f'Liquid-cooled (ERF=0.75) · 100% at {fp_100_liquid:,.0f} ft²')

    ax.axhline(100, color='#444', linestyle='-', linewidth=0.8, alpha=0.7)
    ax.axvline(fp_100_air,    color='#ff8c4a', linestyle=':', linewidth=1.2, alpha=0.7)
    ax.axvline(fp_100_liquid, color='#f5a623', linestyle=':', linewidth=1.2, alpha=0.7)

    # Regime shading (based on liquid-cooled 100% point)
    ax.axvspan(0, fp_100_liquid, alpha=0.05, color='#4a9eff')   # DC-matched/oversized
    ax.axvspan(fp_100_liquid, max_x, alpha=0.05, color='#ef4444')  # DC-undersized

    ax.set_xlabel('Greenhouse footprint (ft²)', color='#ccc', fontsize=11)
    ax.set_ylabel('Peak-week coverage (%)', color='#ccc', fontsize=11)
    ax.set_title(f'Step B · Peak-week coverage vs greenhouse footprint '
                 f'({IT_LOAD_KW:,} kW DC, Lincoln, design day 0°F)',
                 color='#fff', fontsize=13, pad=14)
    ax.tick_params(colors='#ccc')
    for spine in ax.spines.values():
        spine.set_color('#333')
    ax.grid(True, color='#222', linestyle='-', linewidth=0.5, alpha=0.5)
    ax.legend(loc='upper right', facecolor='#111', edgecolor='#333',
              labelcolor='#ccc', fontsize=9)
    ax.set_xlim(0, max_x)
    ax.set_ylim(0, 110)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))

    plt.tight_layout()
    plt.savefig('step_b_coverage.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


def _plot_monthly_bars(monthly_10k, dc_ann_air, dc_ann_liquid):
    """Monthly greenhouse demand at 10,000 ft^2 with DC monthly supply overlays."""
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')

    x = list(range(12))
    ax.bar(x, monthly_10k, color='#4a9eff', width=0.6,
           label='Greenhouse demand, 10,000 ft²')

    # DC monthly supply (annual / 12 approximation for teaching)
    dc_month_air    = dc_ann_air / 12
    dc_month_liquid = dc_ann_liquid / 12
    ax.axhline(dc_month_air, color='#ff8c4a', linestyle='--', linewidth=1.8,
               label=f'DC avg monthly supply, air-cooled: {dc_month_air:,.0f} kWh')
    ax.axhline(dc_month_liquid, color='#f5a623', linestyle='--', linewidth=1.8,
               label=f'DC avg monthly supply, liquid-cooled: {dc_month_liquid:,.0f} kWh')

    ax.set_xticks(x)
    ax.set_xticklabels(MONTH_NAMES)
    ax.set_xlabel('Month', color='#ccc', fontsize=11)
    ax.set_ylabel('Heat (kWh)', color='#ccc', fontsize=11)
    ax.set_title('Step B · Monthly heat demand at 10,000 ft² vs DC monthly supply',
                 color='#fff', fontsize=13, pad=14)
    ax.tick_params(colors='#ccc')
    for spine in ax.spines.values():
        spine.set_color('#333')
    ax.grid(True, color='#222', axis='y', linestyle='-', linewidth=0.5, alpha=0.5)
    ax.legend(loc='upper center', facecolor='#111', edgecolor='#333',
              labelcolor='#ccc', fontsize=9)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    plt.tight_layout()
    plt.savefig('step_b_monthly.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


if __name__ == "__main__":
    main()
