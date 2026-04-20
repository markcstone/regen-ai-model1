"""
REGEN AI CALCULATIONS — Python reproduction of the teaching deck.

This script reproduces every calculation in raw/REGEN AI Calculations.pptx
step by step. It is deliberately simple and heavily commented, written as a
starting point for the student-facing model.

Every variable name is chosen to match the deck's notation. Every intermediate
value is printed so students can verify against the slides. A cross-check at
the end compares computed values to the deck's stated answers.

Run:
    python regen_ai_calculations.py

NAMED SIMPLIFICATIONS (per Mili consult 001, 2026-04-19)

This is a teaching-grade, first-order model. It deliberately sets aside the
following real-world effects to keep the arithmetic transparent for students.
Each one would move the answer in the direction noted.

  DC side:
    - IT load held at nameplate (500 kW) 24/7/365; real HCC duty cycles
      average 60-85%.  [reduces annual recoverable heat]
    - PUE = 1.5 at full load, does not vary with outdoor conditions.
    - ERF is treated as topology-dependent (two cases in this script) rather
      than a single facility parameter.

  Greenhouse side:
    - Envelope-only heat loss (Q = U*SA*deltaT).  No infiltration, no latent
      transpiration, no solar heat gain, no internal gains from lighting or
      equipment.  Net effect: real demand is typically 1.2-1.7x this figure.
    - Uniform 65 F indoor setpoint year-round, no night setback, no
      crop-class differentiation.  [over-states demand by ~10-20%]
    - Cover U-value held at new-and-clean value; real U degrades 10-20%
      over cover life.

  Coupling framing:
    - Sizing ratio in this script is ANNUAL ENERGY BALANCE, not peak power.
      It assumes a lossless seasonal buffer.  The next build step (Q1 sweep
      with peak-week coverage metric) removes that assumption.

Author: Vanili (Mark Stone's teaching twin)
Version: 0.2 (post-Mili-consult-001)
"""

import math

# =====================================================================
# PART 1 · CONSTANTS
# =====================================================================
# All values come from the calculations deck. Source: raw/REGEN AI Calculations.pptx

# --- Climate (from deck slides 2-4, NCEI and Nebraska DEE) ---
HDD_LINCOLN_NORMAL = 6281  # °F·day, 1991-2020 normal (Nebraska DEE)
HDD_LINCOLN_2025 = 5779    # °F·day, 2025 actual (NCEI Climate at a Glance)

# --- Data center side (deck slides 5-6, UNL Holland Computing Center baseline) ---
IT_LOAD_KW = 500           # kW, HCC load capacity
PUE = 1.5                  # Power Usage Effectiveness; deck notes 1.2-1.4 is "very efficient"

# --- ERF by cooling topology (Mili consult 001, 2026-04-19) ---
# ERF is a capture-topology parameter, not a facility parameter.  The deck's
# 0.775 (cited as a "Microsoft benchmark") describes liquid-cooled facilities
# with a designed heat-reuse loop.  HCC-as-is is air-cooled with no designed
# reuse infrastructure.  Two teaching cases are run side by side so students
# see both the realistic baseline and the ambitious-best-case ceiling.
ERF_AIR_COOLED = 0.5       # HCC-as-is, no designed reuse loop
ERF_LIQUID_COOLED = 0.75   # ambitious-best-case, liquid-cooled with designed reuse

# Deck value, retained separately for arithmetic cross-check against the
# original REGEN AI Calculations.pptx only; not used in the teaching analysis.
ERF_DECK = 0.775

# --- Greenhouse geometry (deck slide 10, 100×100 A-frame) ---
FOOTPRINT_A_FT = 100       # length of footprint
FOOTPRINT_B_FT = 100       # width of footprint
EAVE_HEIGHT_C_FT = 10      # vertical sidewall height
RIDGE_RISE_D_FT = 5        # height of ridge above eave

# --- Cover material U-values (deck slide 11, BTU / ft² / °F / hr) ---
U_DOUBLE_POLYCARBONATE = 0.55
U_DOUBLE_POLYETHYLENE = 0.7   # deck's baseline for the worked example
U_SINGLE_POLYETHYLENE = 1.2

# --- Indoor setpoint (deck slide 9) ---
SETPOINT_F = 65

# --- Unit conversions ---
HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760
BTU_PER_KWH = 3412          # approximate; deck uses this value
SQFT_PER_ACRE = 43560


# =====================================================================
# PART 2 · FUNCTIONS
# =====================================================================
# Each function implements one step from the deck.

def dc_side(it_load_kw, pue, erf):
    """
    Compute data center annual energy and annual recoverable heat.

    Follows deck slide 6 exactly:
        Total Facility Power = IT Load × PUE
        Annual Energy        = Facility Power × 8,760 hr/yr
        Recoverable Heat     = ERF × Annual Energy
    """
    facility_power_kw = it_load_kw * pue
    annual_energy_kwh = facility_power_kw * HOURS_PER_YEAR
    recoverable_heat_kwh = erf * annual_energy_kwh
    return facility_power_kw, annual_energy_kwh, recoverable_heat_kwh


def a_frame_surface_area(A, B, C, D):
    """
    Compute the envelope surface area of an A-frame (gable-roof) greenhouse.

    Follows deck slide 10 exactly:
        SA = 2(A·C) + 2(B·C) + 2(E·B) + (A·D)

    Where:
        2(A·C) = two long sidewalls (footprint length × eave height)
        2(B·C) = two end-walls (footprint width × eave height)
        2(E·B) = two sloped roof faces (slope length × footprint width)
        (A·D)  = two end-wall gable triangles combined (== 2 × ½ × A × D)

    E (slope length) from deck slide 10:
        E = sqrt((A/2)² + D²)
    """
    E = math.sqrt((A / 2) ** 2 + D ** 2)
    sidewalls = 2 * (A * C)        # 2 long walls
    endwalls  = 2 * (B * C)        # 2 short walls (below eave)
    roof      = 2 * (E * B)        # 2 sloped roof faces
    gable     = A * D              # 2 triangular gable sections combined
    SA = sidewalls + endwalls + roof + gable
    return SA, E, (sidewalls, endwalls, roof, gable)


def annual_heat_demand(U, SA, HDD):
    """
    Compute annual greenhouse heat demand.

    Follows deck slides 7-9 and 12:
        Q = U × SA × ΔT
        ΔT (annual, °F·hr) = HDD × 24 hr/day
        Q converts from BTU to kWh by dividing by 3,412.
    """
    delta_T_Fhr = HDD * HOURS_PER_DAY     # °F·hr for the whole year
    Q_btu = U * SA * delta_T_Fhr          # BTU/yr
    Q_kwh = Q_btu / BTU_PER_KWH           # kWh/yr
    return Q_btu, Q_kwh, delta_T_Fhr


def sizing_ratio(dc_recoverable_kwh, gh_demand_kwh):
    """How many such greenhouses can one DC heat, annually?"""
    return dc_recoverable_kwh / gh_demand_kwh


# =====================================================================
# PART 3 · WALK THROUGH THE DECK
# =====================================================================

def main():
    hr = "=" * 72

    print(hr)
    print("  REGEN AI CALCULATIONS — Python reproduction")
    print("  Source: raw/REGEN AI Calculations.pptx (teaching deck)")
    print(hr)

    # ----- DATA CENTER SIDE -----
    print("\n[ Slide 6 · DATA CENTER (UNL Holland Computing Center baseline) ]\n")
    # Facility power and annual electrical energy are the same for both topologies;
    # only recoverable heat differs because ERF differs.
    facility_kw = IT_LOAD_KW * PUE
    annual_kwh  = facility_kw * HOURS_PER_YEAR
    recoverable_air    = ERF_AIR_COOLED    * annual_kwh
    recoverable_liquid = ERF_LIQUID_COOLED * annual_kwh
    print(f"  IT load                       {IT_LOAD_KW:>12,.0f} kW")
    print(f"  PUE                           {PUE:>12.2f}")
    print(f"  Total facility power          {facility_kw:>12,.0f} kW   = IT × PUE")
    print(f"  Hours per year                {HOURS_PER_YEAR:>12,.0f} hr")
    print(f"  Annual facility energy        {annual_kwh:>12,.0f} kWh  = facility × hours")
    print()
    print(f"  Recoverable heat depends on cooling topology (Mili consult 001):")
    print(f"    Air-cooled (HCC-as-is)      ERF = {ERF_AIR_COOLED:.2f}   "
          f"→ {recoverable_air:>12,.0f} kWh/yr")
    print(f"    Liquid-cooled (ambitious)   ERF = {ERF_LIQUID_COOLED:.2f}   "
          f"→ {recoverable_liquid:>12,.0f} kWh/yr")

    # ----- GREENHOUSE GEOMETRY -----
    print("\n[ Slide 10 · GREENHOUSE GEOMETRY (100 × 100 ft A-frame) ]\n")
    SA, E, (sides, ends, roof, gable) = a_frame_surface_area(
        FOOTPRINT_A_FT, FOOTPRINT_B_FT, EAVE_HEIGHT_C_FT, RIDGE_RISE_D_FT
    )
    print(f"  Footprint (A × B)             {FOOTPRINT_A_FT} × {FOOTPRINT_B_FT} ft")
    print(f"  Eave height (C)               {EAVE_HEIGHT_C_FT} ft")
    print(f"  Ridge rise (D)                {RIDGE_RISE_D_FT} ft")
    print(f"  Slope length (E)              {E:>12.4f} ft  = sqrt((A/2)² + D²)")
    print(f"    Sidewalls   2·A·C           {sides:>12,.0f} ft²")
    print(f"    End-walls   2·B·C           {ends:>12,.0f} ft²")
    print(f"    Roof faces  2·E·B           {roof:>12,.0f} ft²")
    print(f"    Gables      A·D             {gable:>12,.0f} ft²")
    print(f"  Total surface area (SA)       {SA:>12,.2f} ft²")

    # ----- ANNUAL HEAT DEMAND: THREE COVER MATERIALS -----
    print("\n[ Slides 11-12 · GREENHOUSE ANNUAL HEAT DEMAND, 3 cover materials ]\n")
    print(f"  HDD (Lincoln, NE, 1991-2020 normal) : {HDD_LINCOLN_NORMAL:,} °F·day")
    print(f"  Annualized ΔT  (= HDD × 24 hr)       : {HDD_LINCOLN_NORMAL * HOURS_PER_DAY:,} °F·hr\n")

    print(f"  {'Cover material':<26s} {'U':>5s}   {'Q (BTU/yr)':>18s}   {'Q (kWh/yr)':>14s}")
    print(f"  {'-'*26} {'-'*5}   {'-'*18}   {'-'*14}")
    for label, U in [
        ("Double polycarbonate", U_DOUBLE_POLYCARBONATE),
        ("Double polyethylene", U_DOUBLE_POLYETHYLENE),
        ("Single polyethylene", U_SINGLE_POLYETHYLENE),
    ]:
        Q_btu, Q_kwh, _ = annual_heat_demand(U, SA, HDD_LINCOLN_NORMAL)
        print(f"  {label:<26s} {U:>5.2f}   {Q_btu:>18,.0f}   {Q_kwh:>14,.1f}")

    # ----- SIZING RATIO -----
    print("\n[ Slide 12 · SIZING — DC waste heat versus greenhouse demand ]\n")
    Q_btu_07, Q_kwh_07, _ = annual_heat_demand(U_DOUBLE_POLYETHYLENE, SA, HDD_LINCOLN_NORMAL)
    print(f"  Using double polyethylene (U = 0.7) as the baseline cover.")
    print(f"  One 100 × 100 ft greenhouse annual demand  :  {Q_kwh_07:>12,.1f} kWh/yr\n")

    print(f"  {'Cooling topology':<28s}{'DC recoverable':>18s}  {'Ratio':>8s}  {'Equivalent single GH':>22s}")
    print(f"  {'-'*28}{'-'*18}  {'-'*8}  {'-'*22}")
    for label, recoverable in [
        ("Air-cooled (HCC-as-is)", recoverable_air),
        ("Liquid-cooled (ambitious)", recoverable_liquid),
    ]:
        ratio = sizing_ratio(recoverable, Q_kwh_07)
        sqft_equivalent = ratio * (FOOTPRINT_A_FT * FOOTPRINT_B_FT)
        acres_equivalent = sqft_equivalent / SQFT_PER_ACRE
        print(f"  {label:<28s}{recoverable:>14,.0f} kWh  {ratio:>8.2f}  "
              f"{sqft_equivalent:>10,.0f} ft² ({acres_equivalent:.2f} ac)")

    # Caveat per Mili consult 001, Q-c: the ratio is annual-energy, not peak power.
    print()
    print(f"  ⚠  IMPORTANT — this is an ANNUAL ENERGY ratio, not a PEAK POWER ratio.")
    print(f"     It assumes a perfect seasonal buffer and zero rejection.")
    print(f"     On a design-day morning at -5 °F, one 500 kW DC covers only")
    print(f"     about 2-3 greenhouses of 10,000 ft² at peak, not 11.")
    print(f"     The next model step (Q1 sweep with peak-week coverage) removes")
    print(f"     the seasonal-buffer assumption and surfaces the real answer.")

    # ----- CROSS-CHECK AGAINST DECK -----
    print()
    print(hr)
    print("  CROSS-CHECK · computed values vs deck's stated answers")
    print("  Note: cross-check uses ERF_DECK = 0.775 (the deck's literal value).")
    print("  The teaching analysis above uses ERF 0.5 and 0.75 per Mili consult 001.")
    print(hr)

    recoverable_deck = ERF_DECK * annual_kwh
    deck_ratio = sizing_ratio(recoverable_deck, Q_kwh_07)
    deck_sqft = deck_ratio * (FOOTPRINT_A_FT * FOOTPRINT_B_FT)

    checks = [
        ("DC annual recoverable heat  (deck: 5,091,750 kWh/yr)",
         recoverable_deck, 5_091_750, "kWh/yr"),
        ("Slope length E              (deck: 50.25 ft)",
         E, 50.25, "ft"),
        ("Surface area SA             (deck: 14,550 ft²)",
         SA, 14_550, "ft²"),
        ("GH annual demand @ U=0.7    (deck: 449,978.8 kWh/yr)",
         Q_kwh_07, 449_978.8, "kWh/yr"),
        ("Sizing ratio                (deck: ~11 greenhouses)",
         deck_ratio, 11.0, "units"),
        ("Single equivalent greenhouse (deck: 110,000 ft² ≈ 2.5 acres)",
         deck_sqft, 110_000, "ft²"),
    ]

    for label, computed, deck, unit in checks:
        diff = computed - deck
        pct = (abs(diff) / deck * 100) if deck != 0 else 0
        status = "OK" if pct < 1.0 else "CHECK"
        print(f"  [{status:5s}] {label}")
        print(f"          computed: {computed:>12,.2f} {unit}   Δ = {diff:>+10,.2f} ({pct:.2f}%)")

    print()
    print(hr)
    print("  Done. Next: turn greenhouse footprint into a variable (the Q1 sweep).")
    print(hr)


if __name__ == "__main__":
    main()
