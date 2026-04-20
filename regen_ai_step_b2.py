"""
REGEN AI — STEP B2 · Variable DC size on top of Step B.

Extends Step B by making the DC IT load a variable.  Same monthly +
peak-week framework, now applied across a range of realistic DC sizes
from a campus HPC (~500 kW) up to a regional commercial facility
(Scott Data Center, Omaha, ~12 MW).

PROGRESSION:
  Step A    (done)   fixed 100x100 greenhouse, deck reproduction
  Step A2   (done)   variable footprint, annual energy balance
  Step B    (done)   monthly timestep + peak-week coverage
  Step B2   (this)   variable DC IT load on top of Step B
  Step C             topology toggle (coupled vs decoupled)
  Step D             buffer toggle (20k gallon tank)
  Step E             Streamlit UI

WHAT B2 TEACHES:
  - DC size is a real design variable.  The "one 500 kW DC heats 21,500 ft^2
    at peak" number from Step B was specific to that DC.  At 12 MW IT load,
    peak-coverage footprint scales to hundreds of thousands of ft^2.
  - For Phase II scope (greenhouse ~ 50,000 ft^2), a 500 kW DC only covers
    about 47% (air) or 70% (liquid) of peak-week demand.  Scott Data class
    (~12 MW) covers multiple times that demand.
  - Real-world DC size brackets give students a sense of what is plausible
    at NIC.  A dedicated-tenant DC at 2-5 MW IT is the realistic Phase II
    range, not the hypothetical 12 MW or the teaching 500 kW.

REFERENCE DC SIZES (2026-04 search):
  Name                               IT load (kW)   Notes
  --------------------------------   ------------   ---------------------
  UNL Holland Computing Center            500        Academic HPC, baseline
  Small colocation / enterprise         1,000        "1 MW" typical class
  Medium enterprise                     3,000        Tier II-III regional
  Large regional (FNTS-class)           8,000        Multi-tenant colo
  Scott Data Center, Omaha             12,000        Tier III, ~60k ft^2
                                                     compute floor at
                                                     200 W/ft^2 design
                                                     max (~20 MW facility)

  For scale: Meta Papillion (Omaha metro) is ~250 MW IT, hyperscale.
  Google Council Bluffs is 500+ MW.  Those are out of teaching scope.

NAMED SIMPLIFICATIONS (carried forward from A/A2/B):

  - PUE is now bucketed by facility class (per Mili consult 002), NOT held
    at a single value.  Real PUE is a facility-class property, not a size-
    continuous function.  Three buckets: academic_hpc 1.55, enterprise_colo
    1.40, hyperscale 1.15.  See pue_for_facility() below.

  - IT load held at nameplate 24/7/365 across all five reference DCs.  Real
    Tier III colos average 60-70% of nameplate annualized; N+1 redundancy
    takes another 15-25% off real delivered peak.  This means a "2 MW
    matched DC" may under-deliver on peak-week coverage by 20-30% on days
    when contracted load is low.  Teaching call: the 1-3 MW matched-range
    is a NAMEPLATE figure for partner-recruitment framing.  A real partner
    conversation should start from "what is the contracted minimum load".

  - Square A-frame footprint (carries from Step B).  Real commercial ranges
    are 3:1 to 5:1 rectangles, carrying 5-15% more SA/ft² than a square.

  - All other Step A/A2/B simplifications (envelope-only, no setback, etc.)
    still apply.

Run:
    python regen_ai_step_b2.py

Author: Vanili · Version 0.2 (post-Mili-consult-002)
"""

import math
import matplotlib.pyplot as plt


# =====================================================================
# CONSTANTS (same as Step B, except IT_LOAD_KW is now a variable)
# =====================================================================

# Climate
HDD_LINCOLN_NORMAL = 6281
HDD_LINCOLN_MONTHLY = {
    "Jan": 1349, "Feb": 1067, "Mar":  780, "Apr":  401,
    "May":  145, "Jun":   22, "Jul":    1, "Aug":   10,
    "Sep":   96, "Oct":  366, "Nov":  810, "Dec": 1225,
}
MONTH_NAMES = list(HDD_LINCOLN_MONTHLY.keys())

# Design-day
DESIGN_DAY_OUTDOOR_F = 0
PEAK_WEEK_HOURS = 168

# DC (IT load varies; PUE now varies by facility class, see pue_for_facility)
ERF_AIR_COOLED = 0.5
ERF_LIQUID_COOLED = 0.75

# Step B's fixed PUE value, retained for cross-check reproduction only.
PUE_STEP_B = 1.5

# Greenhouse
EAVE_HEIGHT_C_FT = 10
RIDGE_RISE_D_FT = 5
U_DOUBLE_POLYETHYLENE = 0.7
SETPOINT_F = 65

# Conversions
HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760
BTU_PER_KWH = 3412
SQFT_PER_ACRE = 43560

# Reference DC sizes for the class.  Each row: (name, IT_load_kW, facility_class, note).
# Facility class drives PUE via pue_for_facility() below.
REFERENCE_DCS = [
    ("UNL Holland Computing Center",    500, "academic_hpc",          "Academic HPC · teaching baseline"),
    ("Small colocation (1 MW-class)", 1_000, "enterprise_colo_tier3", "Typical small enterprise / edge"),
    ("Medium enterprise (3 MW)",      3_000, "enterprise_colo_tier3", "Tier II-III regional"),
    ("Large regional (8 MW)",         8_000, "enterprise_colo_tier3", "Multi-tenant commercial colo"),
    ("Scott Data Center, Omaha",     12_000, "enterprise_colo_tier3", "Tier III, 60,000 ft² compute floor"),
]

# Phase II reference greenhouse footprint for coverage snapshot
PHASE_II_REFERENCE_FOOTPRINT = 50_000  # ft^2


# =====================================================================
# FUNCTIONS (copied from Step B so this script runs standalone)
# =====================================================================

def pue_for_facility(it_load_kw, facility_class=None):
    """
    Teaching-grade PUE bucket, per Mili consult 002.

    Real PUE varies by facility class, vintage, climate, and cooling
    topology more than by raw IT load.  Use the class name when known;
    fall back to a size bucket when facility_class is None.

    Buckets:
        academic_hpc           1.55   (older cooling plant, mixed utilization)
        enterprise_colo_tier3  1.40   (1-10 MW commercial Tier III colo)
        hyperscale             1.15   (out of Phase II scope, flagged for
                                        students when they ask)

    Size fallback (only used when facility_class is None):
        < 1 MW IT         -> 1.55  (small/older assumed)
        1 MW - 10 MW IT   -> 1.40  (Tier III-like)
        >= 10 MW IT       -> 1.20  (approaching hyperscale)
    """
    if facility_class == "academic_hpc":
        return 1.55
    if facility_class == "enterprise_colo_tier3":
        return 1.40
    if facility_class == "hyperscale":
        return 1.15
    # Fallback by size
    if it_load_kw < 1_000:
        return 1.55
    if it_load_kw < 10_000:
        return 1.40
    return 1.20


def a_frame_surface_area(footprint_sqft, C=EAVE_HEIGHT_C_FT, D=RIDGE_RISE_D_FT):
    A = B = math.sqrt(footprint_sqft)
    E = math.sqrt((A / 2) ** 2 + D ** 2)
    return 2*(A*C) + 2*(B*C) + 2*(E*B) + (A*D)


def peak_week_demand(U, SA,
                     setpoint_F=SETPOINT_F,
                     design_outdoor_F=DESIGN_DAY_OUTDOOR_F,
                     hours=PEAK_WEEK_HOURS):
    dT = setpoint_F - design_outdoor_F
    return U * SA * dT * hours / BTU_PER_KWH


def dc_weekly_supply(it_load_kw, pue, erf, hours=PEAK_WEEK_HOURS):
    return it_load_kw * pue * erf * hours


def dc_annual_supply(it_load_kw, pue, erf):
    return it_load_kw * pue * erf * HOURS_PER_YEAR


def peak_week_coverage(U, SA, it_load_kw, pue, erf):
    dc_week = dc_weekly_supply(it_load_kw, pue, erf)
    gh_week = peak_week_demand(U, SA)
    return dc_week / gh_week if gh_week > 0 else float('inf')


def find_footprint_at_coverage(target_ratio, it_load_kw, pue, erf, U,
                                tol_ft2=0.5):
    """Footprint where peak-week coverage = target_ratio."""
    lo, hi = 100.0, 50_000_000.0     # upper bound raised for big DCs
    while hi - lo > tol_ft2:
        mid = (lo + hi) / 2
        SA = a_frame_surface_area(mid)
        ratio = peak_week_coverage(U, SA, it_load_kw, pue, erf)
        if ratio > target_ratio:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# =====================================================================
# MAIN · sweep DC size across reference facilities
# =====================================================================

def main():
    hr = "=" * 80
    print(hr)
    print("  REGEN AI — STEP B2 · Variable DC IT load")
    print(hr)
    print("  Extends Step B by sweeping DC size across 5 reference facilities.")
    print("  Answers: 'what greenhouse can each real-world DC size support at peak?'")

    # --- Reference DC supply table ---
    print("\n[ REFERENCE DATA CENTERS · supply profiles ]\n")
    print(f"  PUE bucketed by facility class (per Mili consult 002).")
    print(f"  Recoverable rate and annual/weekly heat computed at both cooling topologies.\n")
    print(f"  {'Facility':<32s}  {'IT':>7s}  {'PUE':>5s}  {'Facility':>10s}  "
          f"{'Rec rate (air/liquid)':>24s}  {'Week (air/liquid)':>22s}")
    print(f"  {'-'*32}  {'-'*7}  {'-'*5}  {'-'*10}  {'-'*24}  {'-'*22}")
    for name, it_kw, fclass, _ in REFERENCE_DCS:
        pue = pue_for_facility(it_kw, fclass)
        facility_kw = it_kw * pue
        rate_air = facility_kw * ERF_AIR_COOLED
        rate_liq = facility_kw * ERF_LIQUID_COOLED
        wk_air = rate_air * PEAK_WEEK_HOURS
        wk_liq = rate_liq * PEAK_WEEK_HOURS
        print(f"  {name:<32s}  {it_kw:>5,d} kW  {pue:>5.2f}  {facility_kw:>8,.0f} kW  "
              f"{rate_air:>7,.0f} / {rate_liq:>7,.0f} kW   "
              f"{wk_air/1000:>8,.1f} / {wk_liq/1000:>8,.1f} MWh")

    # --- 100% peak-coverage footprint for each DC size ---
    print("\n[ 100% PEAK-COVERAGE GREENHOUSE FOOTPRINT · for each DC size ]\n")
    print(f"  Footprint where DC weekly supply = GH peak-week demand at 0 degF design day.\n")
    print(f"  {'Facility':<32s}  {'Air-cooled (ERF=0.5)':>28s}  {'Liquid-cooled (ERF=0.75)':>30s}")
    print(f"  {'-'*32}  {'-'*28}  {'-'*30}")
    results = []
    for name, it_kw, fclass, _ in REFERENCE_DCS:
        pue = pue_for_facility(it_kw, fclass)
        fp_air    = find_footprint_at_coverage(1.0, it_kw, pue, ERF_AIR_COOLED,    U_DOUBLE_POLYETHYLENE)
        fp_liquid = find_footprint_at_coverage(1.0, it_kw, pue, ERF_LIQUID_COOLED, U_DOUBLE_POLYETHYLENE)
        results.append((name, it_kw, fclass, pue, fp_air, fp_liquid))
        print(f"  {name:<32s}  {fp_air:>12,.0f} ft² ({fp_air/SQFT_PER_ACRE:>5.2f} ac)   "
              f"{fp_liquid:>12,.0f} ft² ({fp_liquid/SQFT_PER_ACRE:>5.2f} ac)")

    # --- Coverage snapshot at the Phase II reference GH ---
    SA_phase_ii = a_frame_surface_area(PHASE_II_REFERENCE_FOOTPRINT)
    q_phase_ii = peak_week_demand(U_DOUBLE_POLYETHYLENE, SA_phase_ii)
    print(f"\n[ COVERAGE AT A {PHASE_II_REFERENCE_FOOTPRINT:,} ft² PHASE II REFERENCE GREENHOUSE ]\n")
    print(f"  Peak-week demand at this footprint: {q_phase_ii:,.0f} kWh/week")
    print(f"  Surface area: {SA_phase_ii:,.0f} ft²\n")
    print(f"  {'Facility':<32s}  {'Air-cooled':>14s}  {'Liquid-cooled':>16s}  {'Verdict':<24s}")
    print(f"  {'-'*32}  {'-'*14}  {'-'*16}  {'-'*24}")
    for name, it_kw, fclass, _ in REFERENCE_DCS:
        pue = pue_for_facility(it_kw, fclass)
        cov_air = peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA_phase_ii, it_kw, pue, ERF_AIR_COOLED)
        cov_liq = peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA_phase_ii, it_kw, pue, ERF_LIQUID_COOLED)
        # Verdict based on liquid-cooled coverage
        if cov_liq >= 1.0 and cov_air >= 1.0:
            verdict = "Over-sized (both)"
        elif cov_liq >= 1.0 and cov_air < 1.0:
            verdict = "Matched (liquid only)"
        elif cov_liq < 1.0 and cov_liq >= 0.5:
            verdict = "Under-sized"
        else:
            verdict = "Way under-sized"
        print(f"  {name:<32s}  {cov_air*100:>10.1f} %   {cov_liq*100:>12.1f} %     {verdict:<24s}")

    # --- Teaching interpretation ---
    print(f"\n  INTERPRETATION:")
    print(f"    At Phase II scale (50,000 ft² greenhouse):")
    print(f"    - 500 kW HCC-scale DC: too small; covers roughly 48-73% of peak demand")
    print(f"    - 1 MW small commercial: approaches parity at liquid-cooled (~131%)")
    print(f"    - 3-12 MW regional: dramatically oversized; 99% of heat is wasted")
    print(f"      unless it feeds OTHER campus consumers (Step C will address that).")
    print(f"    A dedicated-tenant DC at 1-3 MW NAMEPLATE is the realistic 'matched'")
    print(f"    range for Phase II NIC if the goal is peak-week coverage of one")
    print(f"    50k ft² greenhouse WITHOUT a seasonal buffer.")
    print(f"\n    NAMEPLATE-VS-AVERAGE ENVELOPE (Mili consult 002, Q-d):")
    print(f"      The 1-3 MW range above is nameplate-matched.  Real annualized")
    print(f"      delivery at Tier III colos is 60-70% of nameplate, and N+1")
    print(f"      redundancy takes another 15-25% off real peak.  A real partner")
    print(f"      conversation starts from 'what is the contracted minimum load',")
    print(f"      not 'what is the nameplate'.  Size against 1-3 MW nameplate;")
    print(f"      expect the contracted minimum to set real coverage.")

    # --- Cross-check against Step B at 500 kW ---
    print()
    print(hr)
    print("  CROSS-CHECK vs Step B at 500 kW (HCC)")
    print("  Note: Step B uses constant PUE = 1.5; Step B2 now uses facility-class PUE.")
    print("  HCC's academic_hpc bucket is 1.55, so B2's HCC numbers shift by ~3%.")
    print(hr)

    # Verify Step B's math at PUE=1.5 still reproduces exactly (sanity)
    fp_air_pue15    = find_footprint_at_coverage(1.0, 500, PUE_STEP_B, ERF_AIR_COOLED,    U_DOUBLE_POLYETHYLENE)
    fp_liquid_pue15 = find_footprint_at_coverage(1.0, 500, PUE_STEP_B, ERF_LIQUID_COOLED, U_DOUBLE_POLYETHYLENE)
    step_b_expected = [("air-cooled",    fp_air_pue15,    21_476),
                       ("liquid-cooled", fp_liquid_pue15, 33_852)]
    for label, computed, expected in step_b_expected:
        diff = computed - expected
        pct = abs(diff) / expected * 100 if expected else 0
        status = "OK" if pct < 1.0 else "CHECK"
        print(f"  [{status:5s}] Step B reproduction at PUE=1.5, 100% coverage {label}")
        print(f"          computed : {computed:>12,.0f} ft²")
        print(f"          Step B   : {expected:>12,.0f} ft²")
        print(f"          delta    : {diff:+,.0f} ft² ({pct:.2f} %)")

    # Show the PUE-1.55 shift for transparency
    print(f"\n  FACILITY-CLASS PUE SHIFT AT HCC (500 kW):")
    hcc_pue = pue_for_facility(500, "academic_hpc")
    hcc_air    = results[0][4]
    hcc_liquid = results[0][5]
    print(f"    At PUE=1.5 (Step B):    air {fp_air_pue15:,.0f} ft² / liquid {fp_liquid_pue15:,.0f} ft²")
    print(f"    At PUE={hcc_pue:.2f} (Step B2 bucket): air {hcc_air:,.0f} ft² / liquid {hcc_liquid:,.0f} ft²")
    print(f"    Shift: {(hcc_air - fp_air_pue15)/fp_air_pue15*100:+.1f}% air, "
          f"{(hcc_liquid - fp_liquid_pue15)/fp_liquid_pue15*100:+.1f}% liquid")

    # --- Plot ---
    make_plot(results)
    print()
    print(hr)
    print(f"  Plot saved to: step_b2_dc_sweep.png")
    print(f"  Done.  Next: Step C (coupled vs decoupled topology toggle).")
    print(hr)


def make_plot(results):
    """DC size (x) vs 100% peak-coverage GH footprint (y) with reference markers."""
    # Smooth curve.  For the curve, use the size-fallback bucket (no facility_class
    # available at arbitrary IT loads between reference facilities).
    dc_sizes = [100 * i for i in range(1, 201)]  # 100 kW to 20 MW
    fp_air_curve, fp_liq_curve = [], []
    for it_kw in dc_sizes:
        pue = pue_for_facility(it_kw, facility_class=None)  # size fallback
        fp_air_curve.append(find_footprint_at_coverage(
            1.0, it_kw, pue, ERF_AIR_COOLED, U_DOUBLE_POLYETHYLENE))
        fp_liq_curve.append(find_footprint_at_coverage(
            1.0, it_kw, pue, ERF_LIQUID_COOLED, U_DOUBLE_POLYETHYLENE))

    fig, ax = plt.subplots(figsize=(11, 6.5), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')

    ax.plot(dc_sizes, fp_air_curve, color='#ff8c4a', linewidth=2.5,
            label='Air-cooled (ERF=0.5)')
    ax.plot(dc_sizes, fp_liq_curve, color='#f5a623', linewidth=2.5,
            label='Liquid-cooled (ERF=0.75)')

    # Phase II reference line
    ax.axhline(PHASE_II_REFERENCE_FOOTPRINT, color='#4a9eff',
               linestyle=':', linewidth=1.5, alpha=0.8,
               label=f'Phase II reference ({PHASE_II_REFERENCE_FOOTPRINT:,} ft²)')

    # Reference DC markers (use each facility's class-specific PUE)
    for name, it_kw, fclass, _ in REFERENCE_DCS:
        pue = pue_for_facility(it_kw, fclass)
        fp_air    = find_footprint_at_coverage(1.0, it_kw, pue, ERF_AIR_COOLED,    U_DOUBLE_POLYETHYLENE)
        fp_liquid = find_footprint_at_coverage(1.0, it_kw, pue, ERF_LIQUID_COOLED, U_DOUBLE_POLYETHYLENE)
        ax.scatter([it_kw], [fp_air],    color='#ff8c4a', s=60, zorder=5,
                   edgecolor='#0a0a0a', linewidth=1.5)
        ax.scatter([it_kw], [fp_liquid], color='#f5a623', s=60, zorder=5,
                   edgecolor='#0a0a0a', linewidth=1.5)
        # Label short name
        short = name.split(',')[0] if ',' in name else name.split(' (')[0]
        if it_kw <= 500:
            short = "HCC"
        elif it_kw == 1000:
            short = "1 MW colo"
        elif it_kw == 3000:
            short = "3 MW enterprise"
        elif it_kw == 8000:
            short = "8 MW regional"
        elif it_kw == 12000:
            short = "Scott Data"
        ax.annotate(short, xy=(it_kw, fp_liquid),
                    xytext=(it_kw, fp_liquid * 1.15),
                    color='#ccc', fontsize=8.5, ha='center')

    ax.set_xlabel('Data center IT load (kW)', color='#ccc', fontsize=11)
    ax.set_ylabel('Greenhouse footprint at 100% peak-week coverage (ft²)',
                  color='#ccc', fontsize=11)
    ax.set_title('Step B2 · Peak-coverage greenhouse footprint vs DC size (Lincoln, design day 0°F)',
                 color='#fff', fontsize=13, pad=14)
    ax.tick_params(colors='#ccc')
    for spine in ax.spines.values():
        spine.set_color('#333')
    ax.grid(True, color='#222', linestyle='-', linewidth=0.5, alpha=0.5)
    ax.legend(loc='upper left', facecolor='#111', edgecolor='#333',
              labelcolor='#ccc', fontsize=9)
    ax.set_xlim(0, 14_000)
    ax.set_ylim(0, max(fp_liq_curve) * 1.15)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    plt.tight_layout()
    plt.savefig('step_b2_dc_sweep.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


if __name__ == "__main__":
    main()
