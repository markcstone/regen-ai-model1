"""
REGEN AI — STEP A2 · Variable greenhouse footprint, annual energy balance.

Extends Step A by making greenhouse footprint a variable.  Still annual
timestep, same Q = U*SA*HDD*24 framing as the deck.  No monthly breakdown,
no peak-week metric, no dispatch logic, no buffer.  One new concept only:
the footprint itself is now a variable.

PROGRESSION:
  Step A   (done)      fixed 100x100 greenhouse, deck reproduction
  Step A2  (this)      variable footprint, same annual framing
  Step B   (next)      monthly timestep + peak-week coverage metric
  Step C               topology toggle (coupled vs decoupled)
  Step D               buffer toggle (20k gallon tank)
  Step E               Streamlit UI

WHAT A2 TEACHES:
  - The sizing answer is a CURVE across footprints, not a single number.
  - The break-even footprint (where DC annual supply equals GH annual
    demand) depends on cooling topology; air-cooled and liquid-cooled
    break-even at substantially different footprints.
  - Still assumes perfect annual energy balance (lossless seasonal buffer,
    zero rejection).  Step B will surface why this is misleading.

NAMED SIMPLIFICATIONS FROM STEP A (all still in effect):
  - IT load at nameplate 24/7/365
  - Envelope-only greenhouse load (no infiltration/latent/solar/internal)
  - Uniform 65 F setpoint, no night setback
  - Square footprint (A = B), A-frame geometry with C=10, D=5 fixed
  - ERF treated as topology-dependent (air-cooled 0.5, liquid-cooled 0.75)
  - Annual energy balance, not peak power (Mili consult 001 caveat retained)

Run:
    python regen_ai_step_a2.py

Author: Vanili · Version 0.1
"""

import math
import matplotlib.pyplot as plt


# =====================================================================
# CONSTANTS (same as Step A; cooling topology per Mili consult 001)
# =====================================================================

# Climate
HDD_LINCOLN_NORMAL = 6281  # degF-day, 1991-2020 normal

# Data center (UNL Holland Computing Center baseline)
IT_LOAD_KW = 500
PUE = 1.5
ERF_AIR_COOLED = 0.5       # HCC-as-is, no designed reuse loop
ERF_LIQUID_COOLED = 0.75   # ambitious-best-case, liquid-cooled + reuse loop

# Greenhouse geometry (fixed shape, variable size)
EAVE_HEIGHT_C_FT = 10
RIDGE_RISE_D_FT = 5
U_DOUBLE_POLYETHYLENE = 0.7   # BTU / (ft^2 * degF * hr)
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
    """
    Envelope surface area of a SQUARE A-frame (A = B = sqrt(footprint)).

    For a square footprint with fixed eave height C and ridge rise D:
        A = B = sqrt(footprint)
        E = sqrt((A/2)^2 + D^2)          (slope length)
        SA = 2(A*C) + 2(B*C) + 2(E*B) + (A*D)

    Returns (SA, A, E).

    Note: SA does NOT scale linearly with footprint.  The wall terms scale
    as sqrt(footprint) while the roof term scales approximately as
    footprint itself.  Large greenhouses have proportionally less envelope
    per square foot of floor space.  This is geometry, not an assumption.
    """
    A = B = math.sqrt(footprint_sqft)
    E = math.sqrt((A / 2) ** 2 + D ** 2)
    SA = 2*(A*C) + 2*(B*C) + 2*(E*B) + (A*D)
    return SA, A, E


def annual_heat_demand(U, SA, HDD):
    """Annual greenhouse heat demand in kWh.  Q = U * SA * HDD * 24 / 3412."""
    Q_btu = U * SA * HDD * HOURS_PER_DAY
    Q_kwh = Q_btu / BTU_PER_KWH
    return Q_kwh


def dc_annual_recoverable(it_load_kw, pue, erf):
    """Annual DC recoverable heat in kWh."""
    return it_load_kw * pue * HOURS_PER_YEAR * erf


def find_break_even_footprint(dc_recoverable_kwh, U, HDD,
                              C=EAVE_HEIGHT_C_FT, D=RIDGE_RISE_D_FT,
                              tol_ft2=1.0):
    """
    Find the greenhouse footprint where annual demand = DC recoverable.

    Binary search on footprint.  Returns footprint in ft^2.

    There is no closed form because SA(footprint) has both a sqrt(footprint)
    term (walls) and a ~footprint term (roof), so we solve numerically.
    """
    lo, hi = 100.0, 1_000_000.0   # 100 ft^2 to 1 million ft^2
    while hi - lo > tol_ft2:
        mid = (lo + hi) / 2
        SA, _, _ = a_frame_surface_area(mid, C, D)
        Q = annual_heat_demand(U, SA, HDD)
        if Q < dc_recoverable_kwh:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# =====================================================================
# MAIN · sweep, table, break-even, plot
# =====================================================================

def main():
    hr = "=" * 72
    print(hr)
    print("  REGEN AI — STEP A2 · Variable footprint, annual energy balance")
    print(hr)
    print("  Extends Step A by making greenhouse footprint a variable.")
    print("  Still annual timestep, same Q = U*SA*HDD*24 framing as the deck.")

    # --- DC recoverable heat for both cooling topologies ---
    dc_air    = dc_annual_recoverable(IT_LOAD_KW, PUE, ERF_AIR_COOLED)
    dc_liquid = dc_annual_recoverable(IT_LOAD_KW, PUE, ERF_LIQUID_COOLED)

    print("\n[ DC annual recoverable heat ]\n")
    print(f"  Air-cooled (HCC-as-is,     ERF = {ERF_AIR_COOLED:.2f}) : {dc_air:>12,.0f} kWh/yr")
    print(f"  Liquid-cooled (ambitious,  ERF = {ERF_LIQUID_COOLED:.2f}) : {dc_liquid:>12,.0f} kWh/yr")

    # --- Sweep greenhouse footprint ---
    footprints = [5_000, 10_000, 20_000, 50_000, 75_000, 100_000, 150_000, 200_000]

    print("\n[ SWEEP · annual heating demand across greenhouse footprints ]\n")
    print(f"  Fixed inputs:")
    print(f"    Cover material U          = {U_DOUBLE_POLYETHYLENE:.2f} BTU/(ft^2 * degF * hr)")
    print(f"    Eave height C             = {EAVE_HEIGHT_C_FT} ft")
    print(f"    Ridge rise D              = {RIDGE_RISE_D_FT} ft")
    print(f"    HDD Lincoln normal        = {HDD_LINCOLN_NORMAL:,} degF * day")
    print(f"    Indoor setpoint           = {SETPOINT_F} degF\n")
    print(f"  {'Footprint (ft^2)':>18s}  {'Side A (ft)':>12s}  {'SA (ft^2)':>12s}  {'Q_annual (kWh/yr)':>20s}")
    print(f"  {'-'*18}  {'-'*12}  {'-'*12}  {'-'*20}")
    for fp in footprints:
        SA, A, E = a_frame_surface_area(fp)
        Q = annual_heat_demand(U_DOUBLE_POLYETHYLENE, SA, HDD_LINCOLN_NORMAL)
        print(f"  {fp:>18,d}  {A:>12,.2f}  {SA:>12,.0f}  {Q:>20,.0f}")

    # --- Break-even analysis ---
    print("\n[ BREAK-EVEN · footprint where DC annual supply = GH annual demand ]\n")
    be_air    = find_break_even_footprint(dc_air,    U_DOUBLE_POLYETHYLENE, HDD_LINCOLN_NORMAL)
    be_liquid = find_break_even_footprint(dc_liquid, U_DOUBLE_POLYETHYLENE, HDD_LINCOLN_NORMAL)
    print(f"  Cooling topology            DC recoverable         Break-even footprint")
    print(f"  {'-'*28}  {'-'*18}  {'-'*28}")
    print(f"  Air-cooled (ERF={ERF_AIR_COOLED:.2f})           {dc_air:>12,.0f} kWh   "
          f"{be_air:>10,.0f} ft^2  ({be_air/SQFT_PER_ACRE:.2f} ac)")
    print(f"  Liquid-cooled (ERF={ERF_LIQUID_COOLED:.2f})     {dc_liquid:>12,.0f} kWh   "
          f"{be_liquid:>10,.0f} ft^2  ({be_liquid/SQFT_PER_ACRE:.2f} ac)")

    # --- Caveat (same as Step A, reiterated here) ---
    print()
    print(f"  !  IMPORTANT — this is an ANNUAL ENERGY break-even, not peak power.")
    print(f"     A greenhouse AT the break-even footprint is undersupplied in deep")
    print(f"     winter and oversupplied in shoulder seasons.  The break-even number")
    print(f"     is only honest if you assume a lossless seasonal buffer and zero")
    print(f"     heat rejection.  Step B surfaces the real peak-power answer.")

    # --- Cross-check against Step A at 10,000 ft^2 ---
    print()
    print(hr)
    print("  CROSS-CHECK vs Step A at 10,000 ft^2 (100 x 100 greenhouse)")
    print(hr)
    SA_10k, A_10k, _ = a_frame_surface_area(10_000)
    Q_10k = annual_heat_demand(U_DOUBLE_POLYETHYLENE, SA_10k, HDD_LINCOLN_NORMAL)
    checks = [
        ("Side A (Step A: 100 ft)",              A_10k,  100.0,     "ft"),
        ("Surface area (Step A: 14,549.88 ft^2)", SA_10k, 14_549.88, "ft^2"),
        ("Annual demand (Step A: 449,975 kWh)",   Q_10k,  449_974.95, "kWh/yr"),
    ]
    for label, computed, expected, unit in checks:
        pct = abs(computed - expected) / expected * 100 if expected else 0
        status = "OK" if pct < 0.1 else "CHECK"
        print(f"  [{status:5s}] {label}")
        print(f"          computed: {computed:>14,.2f} {unit}   delta = {computed-expected:+,.3f}")

    # --- Plot ---
    make_plot(dc_air, dc_liquid, be_air, be_liquid)
    print()
    print(hr)
    print("  Plot saved to: step_a2_sweep.png")
    print("  Done.  Next: Step B (monthly timestep + peak-week coverage metric).")
    print(hr)


def make_plot(dc_air, dc_liquid, be_air, be_liquid):
    """Save the annual-demand-vs-footprint plot."""
    # Smooth footprint array
    footprints_smooth = [500 * i for i in range(1, 501)]  # 500 to 250,000 ft^2
    Q_smooth = []
    for fp in footprints_smooth:
        SA, _, _ = a_frame_surface_area(fp)
        Q_smooth.append(annual_heat_demand(U_DOUBLE_POLYETHYLENE, SA, HDD_LINCOLN_NORMAL))

    fig, ax = plt.subplots(figsize=(10, 6), facecolor='#0a0a0a')
    ax.set_facecolor('#0a0a0a')

    # Greenhouse demand curve
    ax.plot(footprints_smooth, Q_smooth, color='#4a9eff', linewidth=2.5,
            label='Greenhouse annual demand (U=0.7, Lincoln)')

    # DC supply horizontal lines
    ax.axhline(dc_air, color='#ff8c4a', linestyle='--', linewidth=1.8,
               label=f'DC recoverable, air-cooled (ERF=0.5): {dc_air:,.0f} kWh/yr')
    ax.axhline(dc_liquid, color='#f5a623', linestyle='--', linewidth=1.8,
               label=f'DC recoverable, liquid-cooled (ERF=0.75): {dc_liquid:,.0f} kWh/yr')

    # Break-even vertical lines
    ax.axvline(be_air, color='#ff8c4a', linestyle=':', linewidth=1.5, alpha=0.7)
    ax.axvline(be_liquid, color='#f5a623', linestyle=':', linewidth=1.5, alpha=0.7)

    # Annotate break-evens
    y_ann = max(dc_liquid, dc_air) * 1.05
    ax.annotate(f'Break-even (air)\n{be_air:,.0f} ft²',
                xy=(be_air, dc_air), xytext=(be_air*0.6, y_ann),
                color='#ff8c4a', fontsize=9, ha='center',
                arrowprops=dict(arrowstyle='->', color='#ff8c4a', alpha=0.7))
    ax.annotate(f'Break-even (liquid)\n{be_liquid:,.0f} ft²',
                xy=(be_liquid, dc_liquid), xytext=(be_liquid*1.1, y_ann*1.1),
                color='#f5a623', fontsize=9, ha='center',
                arrowprops=dict(arrowstyle='->', color='#f5a623', alpha=0.7))

    # Shade the "DC oversized" and "DC undersized" regions (relative to liquid-cooled)
    ax.axvspan(0, be_liquid, alpha=0.05, color='#ff8c4a', label=None)
    ax.axvspan(be_liquid, 250_000, alpha=0.05, color='#4a9eff', label=None)

    # Cosmetics
    ax.set_xlabel('Greenhouse footprint (ft²)', color='#ccc', fontsize=11)
    ax.set_ylabel('Annual heating energy (kWh/yr)', color='#ccc', fontsize=11)
    ax.set_title('Step A2 · Annual heat demand vs. DC supply (Lincoln, NE)',
                 color='#fff', fontsize=13, pad=14)
    ax.tick_params(colors='#ccc')
    for spine in ax.spines.values():
        spine.set_color('#333')
    ax.grid(True, color='#222', linestyle='-', linewidth=0.5, alpha=0.5)
    ax.legend(loc='upper left', facecolor='#111', edgecolor='#333',
              labelcolor='#ccc', fontsize=9)
    ax.set_xlim(0, 250_000)
    ax.set_ylim(0, max(Q_smooth) * 1.15)

    # Format axes with thousand separators
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{int(x):,}'))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{int(y):,}'))

    plt.tight_layout()
    plt.savefig('step_a2_sweep.png', dpi=120, facecolor='#0a0a0a')
    plt.close()


if __name__ == "__main__":
    main()
