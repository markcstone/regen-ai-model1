"""Build the student-facing Excel workbook for the Regenerative AI
coupled-vs-decoupled comparison.  One .xlsx, three sheets."""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.axis import ChartLines
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.utils import get_column_letter


# ---------------------------------------------------------------------
# STYLES
# ---------------------------------------------------------------------

FONT = "Arial"

title_font    = Font(name=FONT, bold=True, size=16, color="1F4E79")
subtitle_font = Font(name=FONT, italic=True, size=11, color="666666")
section_font  = Font(name=FONT, bold=True, size=12, color="FFFFFF")
header_font   = Font(name=FONT, bold=True, size=11, color="000000")
input_font    = Font(name=FONT, bold=True, size=12, color="0000FF")  # blue
formula_font  = Font(name=FONT, size=11, color="000000")
metric_font   = Font(name=FONT, bold=True, size=12, color="000000")
note_font     = Font(name=FONT, italic=True, size=10, color="666666")

section_fill  = PatternFill("solid", start_color="1F4E79")  # dark blue band
input_fill    = PatternFill("solid", start_color="FFF4E6")  # very light orange
metric_fill   = PatternFill("solid", start_color="FFFF00")  # yellow (key metric)
alt_fill      = PatternFill("solid", start_color="F5F5F5")  # zebra stripe
header_fill   = PatternFill("solid", start_color="D9E1F2")  # pale blue header

thin          = Side(style="thin", color="CCCCCC")
border_all    = Border(left=thin, right=thin, top=thin, bottom=thin)
bottom_only   = Border(bottom=Side(style="medium", color="1F4E79"))

center = Alignment(horizontal="center", vertical="center")
left   = Alignment(horizontal="left",   vertical="center")
right  = Alignment(horizontal="right",  vertical="center", indent=1)

# Number formats
fmt_int      = "#,##0"
fmt_int_unit = "#,##0"
fmt_pct      = "0.0%"
fmt_pct_2    = "0.00%"
fmt_ratio    = "0.00\"x\""
fmt_two_dec  = "0.00"


# ---------------------------------------------------------------------
# CONSTANTS (kept consistent with regen_ai_model.py)
# ---------------------------------------------------------------------

HDD_MONTHLY = [
    ("Jan", 1349, 31), ("Feb", 1067, 28), ("Mar",  780, 31), ("Apr",  401, 30),
    ("May",  145, 31), ("Jun",   22, 30), ("Jul",    1, 31), ("Aug",   10, 31),
    ("Sep",   96, 30), ("Oct",  366, 31), ("Nov",  810, 30), ("Dec", 1225, 31),
]
ANNUAL_HDD_SUM = sum(h for _, h, _ in HDD_MONTHLY)


# ---------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------

def set_col_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def write_section_header(ws, row, text, span_cols=6):
    ws.merge_cells(start_row=row, start_column=1,
                   end_row=row,   end_column=span_cols)
    cell = ws.cell(row=row, column=1, value=text)
    cell.font = section_font
    cell.fill = section_fill
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 22


def write_title(ws, row, text, subtitle=None, span=6):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=span)
    c = ws.cell(row=row, column=1, value=text)
    c.font = title_font
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[row].height = 26
    if subtitle:
        ws.merge_cells(start_row=row+1, start_column=1, end_row=row+1, end_column=span)
        s = ws.cell(row=row+1, column=1, value=subtitle)
        s.font = subtitle_font
        s.alignment = Alignment(horizontal="left", vertical="center", indent=1)


# =====================================================================
# INSTRUCTIONS SHEET
# =====================================================================

def build_instructions(ws):
    set_col_widths(ws, [4, 42, 42, 42, 42, 8])

    write_title(ws, 1,
                "Regenerative AI at NIC · Student Exploration Workbook",
                "Coupled vs Decoupled · liquid-cooled DC · no buffer · Spring 2026")

    write_section_header(ws, 4, "PURPOSE", span_cols=6)
    ws.cell(row=5, column=2,
            value=("This workbook lets you explore how a data center (DC) "
                   "paired with a production greenhouse (GH) performs under "
                   "two different dispatch topologies at Nebraska Innovation "
                   "Campus.  Change two numbers, watch the metrics respond, "
                   "and develop an intuition for the DC-to-GH size ratio "
                   "that actually makes the system work.")).alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[5].height = 60
    ws.merge_cells("B5:E5")

    write_section_header(ws, 7, "QUESTIONS YOU ARE ANSWERING", span_cols=6)

    ws.cell(row=8, column=2, value="Q1").font = header_font
    ws.cell(row=8, column=3,
            value="What DC-to-greenhouse size ratio supports the greenhouse "
                  "through the cold season?").alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("C8:E8")
    ws.row_dimensions[8].height = 32

    ws.cell(row=9, column=2, value="Q2").font = header_font
    ws.cell(row=9, column=3,
            value="From an energy perspective, is it better to have a system "
                  "that is coupled with NIC (Topology D) or decoupled / "
                  "standalone (Topology B variant)?").alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("C9:E9")
    ws.row_dimensions[9].height = 40

    ws.cell(row=10, column=2, value="Q3").font = note_font
    ws.cell(row=10, column=3,
            value="(Thermal buffer question — out of scope for this "
                  "workbook.  Explore in the Streamlit app instead.)").font = note_font
    ws.merge_cells("C10:E10")

    write_section_header(ws, 12, "HOW TO USE THIS WORKBOOK", span_cols=6)
    steps = [
        ("1", "Open the Coupled sheet."),
        ("2", "Change the two BLUE cells at the top: greenhouse footprint and DC IT load."),
        ("3", "Watch the headline metrics (yellow cells) recompute instantly."),
        ("4", "Flip to the Decoupled sheet to see the same scenario under the other topology."),
        ("5", "Iterate.  Try different DC/GH combinations.  Find the 'sweet spot' where the ratio works."),
        ("6", "Keep a running note: at what DC/GH combinations does the decoupled topology give 100% peak-week coverage?  Where does coupled add value by a lot, and where by only a little?"),
    ]
    for i, (n, t) in enumerate(steps):
        r = 13 + i
        ws.cell(row=r, column=2, value=n).font = header_font
        ws.cell(row=r, column=3, value=t).alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
        ws.row_dimensions[r].height = 22

    write_section_header(ws, 21, "LEGEND", span_cols=6)
    ws.cell(row=22, column=2, value="Blue text").font = input_font
    ws.cell(row=22, column=3, value="— Input cell you can change").font = formula_font
    ws.cell(row=23, column=2, value="Black text").font = formula_font
    ws.cell(row=23, column=3, value="— Formula (don't edit; will recompute)").font = formula_font
    cell = ws.cell(row=24, column=2, value="Yellow cell")
    cell.fill = metric_fill
    cell.font = header_font
    ws.cell(row=24, column=3, value="— Headline metric to watch").font = formula_font

    write_section_header(ws, 26, "FIXED PARAMETERS (not editable in this workbook)", span_cols=6)
    fixed = [
        ("DC cooling topology",      "Liquid-cooled direct-to-chip (ERF = 0.75)"),
        ("DC facility class",        "Enterprise Tier III colocation (PUE = 1.40)"),
        ("Thermal buffer",           "None (see Streamlit app for buffer exploration)"),
        ("Climate",                  "Lincoln, Nebraska (1991-2020 NOAA normal)"),
        ("Greenhouse cover",         "Double polyethylene (U = 0.7 BTU/ft²/°F/hr)"),
        ("Greenhouse geometry",      "Square A-frame, 10 ft eave, 5 ft ridge rise"),
        ("Indoor setpoint",          "65 °F year-round (no night setback)"),
        ("Design-day peak",          "0 °F outdoor for 168 continuous hours"),
    ]
    for i, (label, val) in enumerate(fixed):
        r = 27 + i
        ws.cell(row=r, column=2, value=label).font = header_font
        ws.cell(row=r, column=3, value=val).font = formula_font
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)

    write_section_header(ws, 37, "SIMPLIFICATIONS WORTH KNOWING", span_cols=6)
    simplifications = [
        "Envelope-only greenhouse heat loss (no solar gain, infiltration, latent transpiration, or internal gains).  Per Mili consult 002, these partly cancel; net error is within ±5%.",
        "Nameplate IT load assumed 24/7/365.  Real colos average 60-70% of nameplate (Mili consult 002, Q-d).  Treat the '1-3 MW matched range' as a nameplate heuristic.",
        "Coupled mode assumes CRES is an effectively infinite reservoir.  CRES design capacity is 26 MW vs ~1.8 MW existing peak winter load; spare capacity of ~24 MW dwarfs any DC considered here.",
        "Monthly timestep (no sub-daily dispatch dynamics).  Peak-week metric is computed analytically from design-day conditions.",
    ]
    for i, s in enumerate(simplifications):
        r = 38 + i
        ws.cell(row=r, column=2, value=f"• {s}").alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
        ws.row_dimensions[r].height = 42


# =====================================================================
# COUPLED / DECOUPLED SHEET BUILDER
# =====================================================================

def build_scenario_sheet(ws, topology, input_source=None):
    """
    topology: 'coupled' or 'decoupled'
    input_source: if None, inputs are editable on this sheet.
                  Else, pass a tuple (sheet_name, footprint_cell, it_load_cell)
                  to link to another sheet's inputs.

    Layout:
      Row 1:  Title
      Row 2:  Subtitle
      Row 4:  Section STUDENT INPUTS
      Row 5:  Greenhouse footprint label | input cell
      Row 6:  DC IT load label           | input cell
      Row 8:  Section HEADLINE METRICS
      Row 9-14: metric rows
      Row 16: Section GEOMETRY + FIXED PARAMETERS
      Row 17-28: parameter rows
      Row 30: Section DERIVED VALUES (supply and demand totals)
      Row 31-38: derived values
      Row 40: Section MONTHLY DISPATCH
      Row 41: Header row
      Row 42-53: 12 monthly rows
      Row 54: Totals row
    """
    set_col_widths(ws, [4, 42, 18, 16, 16, 16, 16])

    coupled = topology == "coupled"
    topo_name = "Coupled to CRES (Topology D)" if coupled else "Decoupled standalone (Topology B variant)"

    # Title
    write_title(ws, 1,
                f"{'COUPLED' if coupled else 'DECOUPLED'} · Regenerative AI at NIC",
                f"{topo_name} · liquid-cooled (ERF = 0.75) · no buffer",
                span=6)

    # --- INPUTS ---
    write_section_header(ws, 4, "STUDENT INPUTS · change the blue cells", span_cols=6)

    ws.cell(row=5, column=2, value="Greenhouse footprint (ft²)").font = header_font
    ws.cell(row=5, column=3, value="← change this →" if input_source is None else "(linked from Coupled sheet)").font = note_font
    if input_source is None:
        c = ws.cell(row=5, column=4, value=50000)
    else:
        c = ws.cell(row=5, column=4, value=f"={input_source[0]}!{input_source[1]}")
    c.font = input_font
    c.fill = input_fill
    c.alignment = center
    c.number_format = fmt_int
    c.border = border_all

    ws.cell(row=6, column=2, value="Data center IT load (kW)").font = header_font
    ws.cell(row=6, column=3, value="← change this →" if input_source is None else "(linked from Coupled sheet)").font = note_font
    if input_source is None:
        c = ws.cell(row=6, column=4, value=1000)
    else:
        c = ws.cell(row=6, column=4, value=f"={input_source[0]}!{input_source[2]}")
    c.font = input_font
    c.fill = input_fill
    c.alignment = center
    c.number_format = fmt_int
    c.border = border_all

    # Define shorthand cell references used throughout the sheet
    FP  = "D5"   # footprint in ft^2
    IT  = "D6"   # IT load in kW

    # --- Fixed parameter cells (will place in section "Geometry + Fixed") ---
    # We'll write the fixed params first so we can reference them below.

    # --- GEOMETRY + FIXED PARAMETERS ---
    write_section_header(ws, 16, "GEOMETRY + FIXED PARAMETERS (do not edit)", span_cols=6)

    # Param rows: (label, value_or_formula, ref_name_for_later)
    # We'll store the actual cell addresses for later formula references.
    params = [
        ("PUE (enterprise colo Tier III)",              1.40,    "PUE",  fmt_two_dec),
        ("ERF (liquid-cooled)",                         0.75,    "ERF",  fmt_two_dec),
        ("U-value · double poly (BTU/ft²·°F·hr)",       0.7,     "U",    fmt_two_dec),
        ("Eave height C (ft)",                          10,      "C",    fmt_int),
        ("Ridge rise D (ft)",                           5,       "D",    fmt_int),
        ("Indoor setpoint (°F)",                        65,      "Tin",  fmt_int),
        ("Design-day outdoor (°F)",                     0,       "Tout", fmt_int),
        ("Peak-week hours",                             168,     "WkHr", fmt_int),
        ("Hours per year",                              8760,    "YrHr", fmt_int),
        ("BTU per kWh",                                 3412,    "BTU",  fmt_int),
        ("Sqft per acre",                               43560,   "Ac",   fmt_int),
        ("Annual HDD normal (Lincoln, NE)",             ANNUAL_HDD_SUM, "HDDsum", fmt_int),
    ]
    param_cell = {}
    for i, (label, val, ref, nf) in enumerate(params):
        r = 17 + i
        ws.cell(row=r, column=2, value=label).font = formula_font
        c = ws.cell(row=r, column=4, value=val)
        c.font = formula_font
        c.alignment = right
        c.number_format = nf
        c.border = border_all
        param_cell[ref] = f"D{r}"

    PUE   = param_cell["PUE"]
    ERF   = param_cell["ERF"]
    U     = param_cell["U"]
    C     = param_cell["C"]
    D     = param_cell["D"]
    Tin   = param_cell["Tin"]
    Tout  = param_cell["Tout"]
    WkHr  = param_cell["WkHr"]
    YrHr  = param_cell["YrHr"]
    BTU   = param_cell["BTU"]
    Ac    = param_cell["Ac"]

    # --- DERIVED VALUES ---
    write_section_header(ws, 30, "DERIVED GEOMETRY + SUPPLY/DEMAND", span_cols=6)

    derived_rows = [
        ("Square side A = sqrt(footprint) (ft)",       f"=SQRT({FP})",                            "A",     fmt_two_dec),
        ("Slope length E = sqrt((A/2)² + D²) (ft)",    f"=SQRT((D31/2)^2 + {D}^2)",               "E",     fmt_two_dec),
        ("Surface area SA (ft²) = 2·AC + 2·BC + 2·EB + AD",
             f"=2*D31*{C} + 2*D31*{C} + 2*D32*D31 + D31*{D}",                                     "SA",    fmt_int),
        ("Greenhouse footprint (acres)",               f"={FP}/{Ac}",                              "FPAc",  fmt_two_dec),
        ("DC facility power (kW) = IT × PUE",          f"={IT}*{PUE}",                             "FacKW", fmt_int),
        ("DC continuous recoverable rate (kW) = facility × ERF",
             f"=D35*{ERF}",                                                                         "RecKW", fmt_int),
        ("DC annual recoverable heat (kWh/yr)",        f"=D36*{YrHr}",                              "DCYr",  fmt_int),
        ("DC peak-week supply (kWh/week)",             f"=D36*{WkHr}",                              "DCWk",  fmt_int),
    ]
    derived_cell = {}
    for i, (label, formula, ref, nf) in enumerate(derived_rows):
        r = 31 + i
        ws.cell(row=r, column=2, value=label).font = formula_font
        c = ws.cell(row=r, column=4, value=formula)
        c.font = formula_font
        c.alignment = right
        c.number_format = nf
        c.border = border_all
        derived_cell[ref] = f"D{r}"

    A_    = derived_cell["A"]
    E_    = derived_cell["E"]
    SA    = derived_cell["SA"]
    FacKW = derived_cell["FacKW"]
    RecKW = derived_cell["RecKW"]
    DCYr  = derived_cell["DCYr"]
    DCWk  = derived_cell["DCWk"]

    # --- MONTHLY DISPATCH ---
    write_section_header(ws, 40, "MONTHLY DISPATCH (12 months)", span_cols=7)

    headers_coupled   = ["Month", "HDD (°F·day)", "GH demand (kWh)", "DC supply (kWh)",
                         "DC → GH direct (kWh)", "DC → NIC surplus (kWh)", "GH ← wastewater (kWh)"]
    headers_decoupled = ["Month", "HDD (°F·day)", "GH demand (kWh)", "DC supply (kWh)",
                         "GH absorbed (kWh)",    "DC surplus wasted (kWh)", "GH deficit unserved (kWh)"]
    hdrs = headers_coupled if coupled else headers_decoupled

    for col, h in enumerate(hdrs, start=1):
        c = ws.cell(row=41, column=col, value=h)
        c.font = header_font
        c.fill = header_fill
        c.alignment = center
        c.border = border_all

    # Days constants (for DC supply by month)
    for i, (month, hdd, days) in enumerate(HDD_MONTHLY):
        r = 42 + i

        # A: Month name
        c = ws.cell(row=r, column=1, value=month)
        c.font = header_font
        c.alignment = center
        c.border = border_all

        # B: HDD (hardcoded value)
        c = ws.cell(row=r, column=2, value=hdd)
        c.font = formula_font
        c.alignment = right
        c.number_format = fmt_int
        c.border = border_all

        # C: GH demand = U * SA * HDD * 24 / 3412
        c = ws.cell(row=r, column=3, value=f"={U}*{SA}*B{r}*24/{BTU}")
        c.font = formula_font
        c.alignment = right
        c.number_format = fmt_int
        c.border = border_all

        # D: DC supply = RecKW * 24 * days_in_month
        c = ws.cell(row=r, column=4, value=f"={RecKW}*24*{days}")
        c.font = formula_font
        c.alignment = right
        c.number_format = fmt_int
        c.border = border_all

        # Topology-specific columns
        if coupled:
            # E: direct = MIN(DC, GH)
            c = ws.cell(row=r, column=5, value=f"=MIN(C{r},D{r})")
            # F: to NIC = MAX(0, DC - GH)
            f_cell = ws.cell(row=r, column=6, value=f"=MAX(0,D{r}-C{r})")
            # G: from wastewater = MAX(0, GH - DC)
            g_cell = ws.cell(row=r, column=7, value=f"=MAX(0,C{r}-D{r})")
        else:
            # E: absorbed = MIN(DC, GH)  (same formula, different meaning)
            c = ws.cell(row=r, column=5, value=f"=MIN(C{r},D{r})")
            # F: surplus wasted = MAX(0, DC - GH)
            f_cell = ws.cell(row=r, column=6, value=f"=MAX(0,D{r}-C{r})")
            # G: deficit unserved = MAX(0, GH - DC)
            g_cell = ws.cell(row=r, column=7, value=f"=MAX(0,C{r}-D{r})")

        for col_letter in ("E", "F", "G"):
            cell = ws[f"{col_letter}{r}"]
            cell.font = formula_font
            cell.alignment = right
            cell.number_format = fmt_int
            cell.border = border_all

        # Alternate row shading
        if i % 2 == 1:
            for col in range(1, 8):
                ws.cell(row=r, column=col).fill = alt_fill

    # Totals row (row 54)
    r = 54
    ws.cell(row=r, column=1, value="TOTAL").font = header_font
    ws.cell(row=r, column=1).fill = header_fill
    ws.cell(row=r, column=1).alignment = center
    ws.cell(row=r, column=2, value=f"=SUM(B42:B53)").number_format = fmt_int
    ws.cell(row=r, column=3, value=f"=SUM(C42:C53)").number_format = fmt_int
    ws.cell(row=r, column=4, value=f"=SUM(D42:D53)").number_format = fmt_int
    ws.cell(row=r, column=5, value=f"=SUM(E42:E53)").number_format = fmt_int
    ws.cell(row=r, column=6, value=f"=SUM(F42:F53)").number_format = fmt_int
    ws.cell(row=r, column=7, value=f"=SUM(G42:G53)").number_format = fmt_int
    for col in range(1, 8):
        cell = ws.cell(row=r, column=col)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = right if col > 1 else center
        cell.border = border_all

    TOTAL_ROW = 54
    TOT_GH    = f"C{TOTAL_ROW}"
    TOT_DC    = f"D{TOTAL_ROW}"
    TOT_COL_E = f"E{TOTAL_ROW}"
    TOT_COL_F = f"F{TOTAL_ROW}"
    TOT_COL_G = f"G{TOTAL_ROW}"

    # --- HEADLINE METRICS ---
    write_section_header(ws, 8, "HEADLINE METRICS (yellow cells)", span_cols=6)

    # Peak-week demand and supply formulas (place in derived section mentally,
    # but compute inline for metrics).  We already have DCWk; compute GHWk.
    # GHWk = U * SA * (Tin - Tout) * WkHr / BTU

    GHWk_formula = f"={U}*{SA}*({Tin}-{Tout})*{WkHr}/{BTU}"

    # Metric rows
    if coupled:
        metrics = [
            ("Peak-week coverage",
                "=1",  # 100% by definition of coupled (CRES backfills)
                "100% — CRES backfills any deficit",
                fmt_pct),
            ("Annual DC utilization",
                "=1",  # 100% by definition
                "100% — DC surplus flows to NIC consumers",
                fmt_pct),
            ("Annual GH coverage",
                "=1",  # 100%
                "100% — CRES acts as effectively infinite reservoir",
                fmt_pct),
            ("DC direct share of GH heat",
                f"={TOT_COL_E}/{TOT_GH}",
                "Fraction of GH demand met directly from the DC (the rest imports from wastewater)",
                fmt_pct),
            ("Wastewater import share",
                f"={TOT_COL_G}/{TOT_GH}",
                "Fraction of GH demand imported via CRES from the wastewater loop",
                fmt_pct),
            ("Ratio DC annual supply / GH annual demand",
                f"={DCYr}/{TOT_GH}",
                "If > 1, DC produces more than GH needs (annual).  Surplus flows to NIC.",
                fmt_ratio),
        ]
    else:
        metrics = [
            ("Peak-week coverage",
                f"=MIN(1,{DCWk}/({GHWk_formula[1:]}))",  # strip leading =
                "Fraction of coldest-week GH demand the DC can meet at continuous supply",
                fmt_pct),
            ("Annual DC utilization",
                f"={TOT_COL_E}/{TOT_DC}",
                "Fraction of DC recoverable heat productively used (rest wasted)",
                fmt_pct),
            ("Annual GH coverage",
                f"={TOT_COL_E}/{TOT_GH}",
                "Fraction of GH annual demand served by the DC (rest unserved)",
                fmt_pct),
            ("Annual DC surplus wasted (MWh)",
                f"={TOT_COL_F}/1000",
                "Heat produced that has no consumer and goes to cooling tower / ambient",
                fmt_int),
            ("Annual GH deficit unserved (MWh)",
                f"={TOT_COL_G}/1000",
                "Heat the greenhouse needed but did not receive (would need a backup boiler)",
                fmt_int),
            ("Ratio DC annual supply / GH annual demand",
                f"={DCYr}/{TOT_GH}",
                "If > 1, DC is oversized on annual energy balance.  Real dispatch is seasonal.",
                fmt_ratio),
        ]

    for i, (label, formula, caption, nf) in enumerate(metrics):
        r = 9 + i

        # Label
        c = ws.cell(row=r, column=2, value=label)
        c.font = header_font
        c.alignment = left

        # Value
        c = ws.cell(row=r, column=4, value=formula)
        c.font = metric_font
        c.fill = metric_fill
        c.alignment = center
        c.number_format = nf
        c.border = border_all

        # Caption
        c = ws.cell(row=r, column=5, value=caption)
        c.font = note_font
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.merge_cells(start_row=r, start_column=5, end_row=r, end_column=6)

    # --- Add peak-week line to derived section (for visibility) ---
    # Row 39: separator row with peak-week GH demand
    r = 39
    ws.cell(row=r, column=2, value="GH peak-week demand (kWh/week) = U × SA × (Tin − Tout) × 168 / 3412").font = formula_font
    c = ws.cell(row=r, column=4, value=GHWk_formula)
    c.font = formula_font
    c.alignment = right
    c.number_format = fmt_int
    c.border = border_all

    # --- CHART: monthly demand + supply ---
    # Bar chart: GH demand bars + DC supply bars side-by-side
    chart = BarChart()
    chart.type = "col"
    chart.style = 2
    chart.title = (f"Monthly GH demand vs DC supply — "
                   f"{'coupled' if coupled else 'decoupled'} topology")
    chart.y_axis.title = "kWh per month"
    chart.x_axis.title = "Month"
    chart.height = 10
    chart.width = 22

    # Data references (columns C=GH demand, D=DC supply, rows 41-53)
    demand_ref = Reference(ws, min_col=3, min_row=41, max_col=3, max_row=53)
    supply_ref = Reference(ws, min_col=4, min_row=41, max_col=4, max_row=53)
    cats       = Reference(ws, min_col=1, min_row=42, max_col=1, max_row=53)

    chart.add_data(demand_ref, titles_from_data=True)
    chart.add_data(supply_ref, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "I4")

    # Row heights for readability
    ws.row_dimensions[8].height = 22
    for r in range(9, 15):
        ws.row_dimensions[r].height = 28


# =====================================================================
# BUILD
# =====================================================================

def main():
    wb = Workbook()
    # Drop default sheet
    default = wb.active
    wb.remove(default)

    instr = wb.create_sheet("Instructions")
    coupled = wb.create_sheet("Coupled")
    decoupled = wb.create_sheet("Decoupled")

    build_instructions(instr)

    # Coupled has the editable inputs; Decoupled links back.
    build_scenario_sheet(coupled,   "coupled",   input_source=None)
    build_scenario_sheet(decoupled, "decoupled", input_source=("Coupled", "D5", "D6"))

    # Open to Instructions on open
    wb.active = 0

    out = "regen_ai_student_workbook.xlsx"
    wb.save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
