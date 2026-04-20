"""
REGEN AI — shared calculation module.

All physics, geometry, dispatch, and buffer logic from Steps A through D,
consolidated into one importable module.  The Streamlit app imports from
here; the step-by-step scripts remain as pedagogical artifacts.

No side effects.  No I/O.  Pure functions only.

Author: Vanili · Version 0.1
"""

import math


# =====================================================================
# CONSTANTS
# =====================================================================

# Climate (Lincoln, NE, 1991-2020 normal, base 65 degF)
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
SETPOINT_F = 65

# Greenhouse geometry (square A-frame, fixed eave/ridge)
EAVE_HEIGHT_C_FT = 10
RIDGE_RISE_D_FT = 5
U_DOUBLE_POLYETHYLENE = 0.7  # BTU / (ft^2 * degF * hr)

# DC cooling topology (Mili consult 001 naming)
ERF_AIR_COOLED = 0.5
ERF_LIQUID_COOLED = 0.75

# Reference DCs (from Step B2, Mili consult 002 PUE bucketing)
REFERENCE_DCS = [
    # (display name, IT load kW, facility class, short note)
    ("UNL Holland Computing Center (500 kW)",    500, "academic_hpc",          "Academic HPC · teaching baseline"),
    ("Small colocation (1 MW)",                1_000, "enterprise_colo_tier3", "Small enterprise colo"),
    ("Medium enterprise (3 MW)",               3_000, "enterprise_colo_tier3", "Tier II-III regional"),
    ("Large regional (8 MW)",                  8_000, "enterprise_colo_tier3", "Multi-tenant commercial"),
    ("Scott Data Center (12 MW)",             12_000, "enterprise_colo_tier3", "Omaha, 60k ft^2 compute floor"),
]

# Buffer
BUFFER_VOLUME_GAL = 50_000
BUFFER_USABLE_DT_F = 40

# Water properties
WATER_LB_PER_GAL = 8.34
WATER_CP_BTU_PER_LB_F = 1.0

# Conversions
HOURS_PER_DAY = 24
HOURS_PER_YEAR = 8760
BTU_PER_KWH = 3412
SQFT_PER_ACRE = 43560


# =====================================================================
# PUE BUCKETS (Mili consult 002)
# =====================================================================

def pue_for_facility(it_load_kw, facility_class=None):
    """Teaching PUE bucket.  Real PUE is a facility-class property, not
    a size-continuous function.  See Mili consult 002 Q-c."""
    if facility_class == "academic_hpc":          return 1.55
    if facility_class == "enterprise_colo_tier3": return 1.40
    if facility_class == "hyperscale":            return 1.15
    if it_load_kw < 1_000:   return 1.55
    if it_load_kw < 10_000:  return 1.40
    return 1.20


# =====================================================================
# GEOMETRY
# =====================================================================

def a_frame_surface_area(footprint_sqft, C=EAVE_HEIGHT_C_FT, D=RIDGE_RISE_D_FT):
    """Envelope SA for a square A-frame.  A = B = sqrt(footprint)."""
    A = B = math.sqrt(footprint_sqft)
    E = math.sqrt((A / 2) ** 2 + D ** 2)
    return 2*(A*C) + 2*(B*C) + 2*(E*B) + (A*D)


# =====================================================================
# BUFFER
# =====================================================================

def buffer_capacity_kwh(volume_gal=BUFFER_VOLUME_GAL,
                        usable_dT_F=BUFFER_USABLE_DT_F):
    """Sensible heat capacity of a water-filled tank (kWh)."""
    mass_lb = volume_gal * WATER_LB_PER_GAL
    Q_btu = mass_lb * WATER_CP_BTU_PER_LB_F * usable_dT_F
    return Q_btu / BTU_PER_KWH


# =====================================================================
# DEMAND AND SUPPLY
# =====================================================================

def monthly_gh_demand(U, SA):
    """Return list of 12 monthly greenhouse heat demands in kWh."""
    return [U * SA * HDD_LINCOLN_MONTHLY[m] * HOURS_PER_DAY / BTU_PER_KWH
            for m in MONTH_NAMES]


def monthly_dc_supply(it_load_kw, pue, erf):
    """Return list of 12 monthly DC recoverable-heat values in kWh."""
    rate_kw = it_load_kw * pue * erf
    return [rate_kw * HOURS_PER_DAY * DAYS_PER_MONTH[m] for m in MONTH_NAMES]


def annual_gh_demand(U, SA):
    return U * SA * HDD_LINCOLN_NORMAL * HOURS_PER_DAY / BTU_PER_KWH


def annual_dc_supply(it_load_kw, pue, erf):
    return it_load_kw * pue * erf * HOURS_PER_YEAR


def peak_week_gh_demand(U, SA):
    """Design-day peak week (0 degF, 168 hr continuous)."""
    dT = SETPOINT_F - DESIGN_DAY_OUTDOOR_F
    return U * SA * dT * PEAK_WEEK_HOURS / BTU_PER_KWH


def peak_week_dc_supply(it_load_kw, pue, erf):
    """One peak week of DC recoverable heat at continuous operation."""
    return it_load_kw * pue * erf * PEAK_WEEK_HOURS


# =====================================================================
# DISPATCH LOGIC
# =====================================================================

def dispatch_decoupled(gh_monthly, dc_monthly, buffer_kwh=0.0,
                       start_buffer_fraction=0.5):
    """Monthly dispatch: DC serves GH only.  Optional stateful buffer.

    Returns dict with monthly arrays and annual totals:
        monthly_absorbed, monthly_surplus (wasted), monthly_deficit
        (unserved), monthly_buffer_state, annual_*, dc_utilization,
        gh_coverage.
    """
    absorbed, surplus_wasted, deficit_unserved = [], [], []
    buffer_state = buffer_kwh * start_buffer_fraction
    buffer_log = []

    for gh, dc in zip(gh_monthly, dc_monthly):
        if dc >= gh:
            # Surplus month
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
            # Deficit month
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


def dispatch_coupled(gh_monthly, dc_monthly, buffer_kwh=0.0):
    """Monthly dispatch: DC-to-GH direct, surplus to NIC via CRES,
    deficit backfilled from wastewater via CRES.  CRES treated as
    effectively infinite at teaching scope.

    Buffer has negligible effect because CRES already plays the role
    the buffer would.  We accept the buffer arg for interface symmetry
    but do not use it here; the coupled-mode answer is unchanged.
    """
    direct   = [min(dc, gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    to_nic   = [max(0, dc - gh) for dc, gh in zip(dc_monthly, gh_monthly)]
    imported = [max(0, gh - dc) for dc, gh in zip(dc_monthly, gh_monthly)]
    gh_total = sum(gh_monthly)
    return {
        "monthly_direct":     direct,
        "monthly_to_nic":     to_nic,
        "monthly_imported":   imported,
        "monthly_buffer_state": [buffer_kwh * 0.5] * 12,  # placeholder
        "annual_direct":      sum(direct),
        "annual_to_nic":      sum(to_nic),
        "annual_imported":    sum(imported),
        "dc_utilization":     1.0,
        "gh_coverage":        1.0,
        "dc_direct_share":    sum(direct) / gh_total if gh_total else 0,
        "ww_import_share":    sum(imported) / gh_total if gh_total else 0,
    }


# =====================================================================
# PEAK-WEEK METRICS
# =====================================================================

def peak_week_coverage(U, SA, it_load_kw, pue, erf,
                       buffer_kwh=0.0, topology="coupled"):
    """Peak-week coverage ratio (may exceed 1.0 when DC oversupplies).

    In coupled mode, coverage is always 1.0 at teaching scope (CRES
    backfills).  In decoupled mode, coverage = (DC_week + buffer) /
    GH_peak_week, capped at 1.0 for display purposes.
    """
    if topology == "coupled":
        return 1.0
    dc_week = peak_week_dc_supply(it_load_kw, pue, erf) + buffer_kwh
    gh_week = peak_week_gh_demand(U, SA)
    ratio = dc_week / gh_week if gh_week > 0 else 1.0
    return min(1.0, ratio)


def peak_week_coverage_raw(U, SA, it_load_kw, pue, erf, buffer_kwh=0.0):
    """Uncapped decoupled peak-week ratio for use in binary search."""
    dc_week = peak_week_dc_supply(it_load_kw, pue, erf) + buffer_kwh
    gh_week = peak_week_gh_demand(U, SA)
    return dc_week / gh_week if gh_week > 0 else float("inf")


def find_footprint_at_coverage(target, it_load_kw, pue, erf, U,
                                buffer_kwh=0.0, tol=0.5):
    """Decoupled-mode: find footprint where peak-week coverage = target."""
    lo, hi = 100.0, 10_000_000.0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        SA = a_frame_surface_area(mid)
        if peak_week_coverage_raw(U, SA, it_load_kw, pue, erf, buffer_kwh) > target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# =====================================================================
# ALL-IN-ONE SCENARIO EVALUATION
# =====================================================================

def evaluate_scenario(footprint_sqft, it_load_kw, facility_class,
                      erf, topology, buffer_on):
    """
    Compute all metrics for one scenario.  Used by the Streamlit app.

    Parameters:
        footprint_sqft : greenhouse footprint (student control)
        it_load_kw     : DC IT load (student selects from reference DCs
                         or custom value)
        facility_class : 'academic_hpc', 'enterprise_colo_tier3',
                         'hyperscale', or None (falls back to size bucket)
        erf            : 0.5 (air-cooled) or 0.75 (liquid-cooled)
        topology       : 'coupled' or 'decoupled'
        buffer_on      : True / False

    Returns:
        dict with all headline metrics, monthly arrays, and the inputs
        echoed back for display.
    """
    SA = a_frame_surface_area(footprint_sqft)
    pue = pue_for_facility(it_load_kw, facility_class)
    buffer_kwh = buffer_capacity_kwh() if buffer_on else 0.0

    # Monthly arrays
    gh_m = monthly_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
    dc_m = monthly_dc_supply(it_load_kw, pue, erf)

    # Dispatch
    if topology == "coupled":
        dispatch = dispatch_coupled(gh_m, dc_m, buffer_kwh)
    else:
        dispatch = dispatch_decoupled(gh_m, dc_m, buffer_kwh)

    # Peak-week
    gh_week = peak_week_gh_demand(U_DOUBLE_POLYETHYLENE, SA)
    dc_week = peak_week_dc_supply(it_load_kw, pue, erf)
    cov_peak = peak_week_coverage(U_DOUBLE_POLYETHYLENE, SA,
                                  it_load_kw, pue, erf,
                                  buffer_kwh, topology)

    # 100%-coverage footprint at current DC (decoupled; this is a
    # useful sensitivity reference for the student).
    fp_100 = find_footprint_at_coverage(1.0, it_load_kw, pue, erf,
                                         U_DOUBLE_POLYETHYLENE, buffer_kwh)

    return {
        # Inputs echoed back
        "footprint_sqft":   footprint_sqft,
        "footprint_acres":  footprint_sqft / SQFT_PER_ACRE,
        "surface_area":     SA,
        "it_load_kw":       it_load_kw,
        "facility_class":   facility_class,
        "pue":              pue,
        "erf":              erf,
        "topology":         topology,
        "buffer_on":        buffer_on,
        "buffer_kwh":       buffer_kwh,

        # DC supply
        "dc_rate_kw":       it_load_kw * pue * erf,
        "dc_annual_kwh":    it_load_kw * pue * erf * HOURS_PER_YEAR,
        "dc_week_kwh":      dc_week,

        # GH demand
        "gh_annual_kwh":    sum(gh_m),
        "gh_week_kwh":      gh_week,

        # Headline metrics
        "peak_week_coverage": cov_peak,
        "dc_utilization":     dispatch["dc_utilization"],
        "gh_coverage":        dispatch["gh_coverage"],
        "dc_direct_share":    dispatch.get("dc_direct_share", dispatch["gh_coverage"]),
        "annual_surplus":     dispatch.get("annual_surplus", dispatch.get("annual_to_nic", 0)),
        "annual_deficit":     dispatch.get("annual_deficit", dispatch.get("annual_imported", 0)),
        "fp_100_sqft":        fp_100,
        "fp_100_acres":       fp_100 / SQFT_PER_ACRE,

        # Monthly arrays (for plotting)
        "monthly_gh":         gh_m,
        "monthly_dc":         dc_m,
        "dispatch":           dispatch,
    }
