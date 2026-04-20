"""Build the week-long lecture deck for Regenerative AI at NIC.
One PPTX, section dividers for Monday / Wednesday / Friday, dark theme,
orange accent.  Speaker notes on every slide.

Run:  python build_lecture_deck.py
Outputs: regen_ai_lecture_week.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn


# =====================================================================
# PALETTE
# =====================================================================

BG_DARK      = RGBColor(0x0A, 0x0A, 0x0A)   # near-black
BG_PANEL     = RGBColor(0x11, 0x11, 0x11)   # card/panel
BG_SOFT      = RGBColor(0x1A, 0x1A, 0x1A)   # slight variation

WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY   = RGBColor(0xCC, 0xCC, 0xCC)
MUTED_GRAY   = RGBColor(0x88, 0x88, 0x88)
LABEL_GRAY   = RGBColor(0x66, 0x66, 0x66)
DIM_GRAY     = RGBColor(0x33, 0x33, 0x33)

ORANGE       = RGBColor(0xFF, 0x6B, 0x1A)   # primary accent
ORANGE_LIGHT = RGBColor(0xFF, 0x8C, 0x4A)
BLUE         = RGBColor(0x4A, 0x9E, 0xFF)   # CRES loop, cold
AMBER        = RGBColor(0xF5, 0xA6, 0x23)   # DC/PG loop, warm
GREEN        = RGBColor(0x22, 0xC5, 0x5E)   # coupled, healthy
RED          = RGBColor(0xEF, 0x44, 0x44)   # decoupled, unserved


# =====================================================================
# SETUP
# =====================================================================

prs = Presentation()
prs.slide_width  = Inches(13.333)   # 16:9 widescreen
prs.slide_height = Inches(7.5)

SW = prs.slide_width
SH = prs.slide_height

# Use a blank layout for everything
blank = prs.slide_layouts[6]


# =====================================================================
# HELPER FUNCTIONS
# =====================================================================

def add_slide():
    return prs.slides.add_slide(blank)


def fill_background(slide, rgb=BG_DARK):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    bg.fill.solid()
    bg.fill.fore_color.rgb = rgb
    bg.line.fill.background()
    bg.shadow.inherit = False


def add_accent_bar(slide, rgb=ORANGE, width=Inches(0.08)):
    """Orange vertical bar on left edge - the motif."""
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, width, SH)
    bar.fill.solid()
    bar.fill.fore_color.rgb = rgb
    bar.line.fill.background()


def add_text(slide, left, top, width, height, text, *,
             size=18, bold=False, color=WHITE, font="Calibri",
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False,
             line_spacing=None):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    if line_spacing is not None:
        p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb


def add_multiline(slide, left, top, width, height, lines, *,
                  size=14, color=LIGHT_GRAY, font="Calibri",
                  align=PP_ALIGN.LEFT, line_spacing=1.25):
    """lines: list of (text, **optional overrides)."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, line in enumerate(lines):
        if isinstance(line, str):
            text, overrides = line, {}
        else:
            text, overrides = line
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = overrides.get("align", align)
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = text
        run.font.name = overrides.get("font", font)
        run.font.size = Pt(overrides.get("size", size))
        run.font.bold = overrides.get("bold", False)
        run.font.italic = overrides.get("italic", False)
        run.font.color.rgb = overrides.get("color", color)
    return tb


def add_slide_footer(slide, number, total, section_label):
    """Small footer: slide number + section label."""
    add_text(slide, Inches(0.25), Inches(7.15), Inches(2), Inches(0.25),
             f"{number} / {total}", size=9, color=LABEL_GRAY, bold=False)
    add_text(slide, Inches(11), Inches(7.15), Inches(2.2), Inches(0.25),
             section_label, size=9, color=LABEL_GRAY, align=PP_ALIGN.RIGHT)


def add_header(slide, eyebrow, title):
    """Eyebrow + title at the top of a content slide."""
    add_text(slide, Inches(0.5), Inches(0.35), Inches(12), Inches(0.3),
             eyebrow, size=11, color=ORANGE, bold=True, font="Calibri")
    add_text(slide, Inches(0.5), Inches(0.65), Inches(12), Inches(0.8),
             title, size=32, color=WHITE, bold=True, font="Calibri")


def add_notes(slide, text):
    """Speaker notes."""
    slide.notes_slide.notes_text_frame.text = text


def add_panel(slide, left, top, width, height, fill=BG_PANEL, border=None):
    """A rounded card/panel background."""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shp.adjustments[0] = 0.05
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if border is None:
        shp.line.color.rgb = DIM_GRAY
        shp.line.width = Pt(0.75)
    else:
        shp.line.color.rgb = border
        shp.line.width = Pt(1.0)
    return shp


def add_circle_label(slide, left, top, size, number, rgb=ORANGE):
    """Small colored circle with a number inside (for step indicators)."""
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, size, size)
    c.fill.solid(); c.fill.fore_color.rgb = rgb
    c.line.fill.background()
    tf = c.text_frame
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(number)
    r.font.name = "Calibri"
    r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = WHITE


def add_metric_card(slide, left, top, width, height, label, value, caption,
                    accent=ORANGE):
    add_panel(slide, left, top, width, height, fill=BG_PANEL)
    # accent strip at top
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
        left, top, width, Pt(3))
    strip.fill.solid(); strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    # label
    add_text(slide, left + Inches(0.2), top + Inches(0.1), width - Inches(0.4), Inches(0.3),
             label.upper(), size=10, bold=True, color=LABEL_GRAY, font="Calibri")
    # value
    add_text(slide, left + Inches(0.2), top + Inches(0.42), width - Inches(0.4), Inches(0.6),
             value, size=28, bold=True, color=WHITE, font="Calibri")
    # caption
    add_text(slide, left + Inches(0.2), top + Inches(1.05), width - Inches(0.4), height - Inches(1.2),
             caption, size=11, color=LIGHT_GRAY, font="Calibri")


# =====================================================================
# SLIDE BUILDERS
# =====================================================================

SECTION_MON = "Monday · Introduction"
SECTION_WED = "Wednesday · Details"
SECTION_FRI = "Friday · Summary"

TOTAL_SLIDES = 41  # matches actual build


def slide_title():
    s = add_slide()
    fill_background(s, BG_DARK)
    # bold orange block left
    block = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(2.2), SH)
    block.fill.solid(); block.fill.fore_color.rgb = ORANGE; block.line.fill.background()
    # labels stacked vertically on the orange block
    add_text(s, Inches(0.4), Inches(0.5), Inches(1.8), Inches(0.3),
             "REGEN AI", size=11, bold=True, color=WHITE)
    add_text(s, Inches(0.4), Inches(6.7), Inches(1.8), Inches(0.4),
             "Spring 2026", size=11, color=WHITE)
    # Main title
    add_text(s, Inches(2.7), Inches(2.1), Inches(10.2), Inches(1.0),
             "REGENERATIVE AI", size=14, color=ORANGE, bold=True)
    add_text(s, Inches(2.7), Inches(2.4), Inches(10.2), Inches(2.5),
             "Coupling a Data Center to a Production Greenhouse",
             size=44, bold=True, color=WHITE)
    add_text(s, Inches(2.7), Inches(4.3), Inches(10.2), Inches(0.5),
             "A systems-dynamics project across one week",
             size=18, italic=True, color=LIGHT_GRAY)
    # footer
    add_text(s, Inches(2.7), Inches(6.7), Inches(10), Inches(0.3),
             "Mark Stone · UNL Biological Systems Engineering · 2026-04-20",
             size=12, color=MUTED_GRAY)
    add_notes(s, "Welcome students.  This deck covers a three-lecture arc: "
              "Monday introduction, Wednesday details, Friday synthesis.  "
              "By Friday they will have answered two specific engineering "
              "questions using the Excel workbook you'll hand them today.")


def slide_week_at_a_glance(num):
    s = add_slide()
    fill_background(s); add_accent_bar(s)
    add_header(s, "WEEK AT A GLANCE", "Three sessions, one project")

    cols = [
        ("MONDAY", "Introduction",
         ["First Law, PUE, ERF",
          "Envelope equation, HDD",
          "The two project questions",
          "Hand over the workbook + guide"]),
        ("WEDNESDAY", "Details",
         ["District energy, CRES",
          "Heat exchangers",
          "Coupled vs decoupled topologies",
          "Workbook live demo",
          "Structured experiments"]),
        ("FRIDAY", "Summary",
         ["Your findings for Q1",
          "Your findings for Q2",
          "Named simplifications",
          "SETS critique",
          "Memo due next week"]),
    ]
    card_w = Inches(4.1)
    card_gap = Inches(0.15)
    total = card_w * 3 + card_gap * 2
    start_x = (SW - total) / 2
    for i, (day, subtitle, bullets) in enumerate(cols):
        x = start_x + i * (card_w + card_gap)
        add_panel(s, x, Inches(1.8), card_w, Inches(4.9))
        # day label strip
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
            x, Inches(1.8), card_w, Inches(0.05))
        strip.fill.solid(); strip.fill.fore_color.rgb = ORANGE
        strip.line.fill.background()
        add_text(s, x + Inches(0.3), Inches(1.95), card_w - Inches(0.6), Inches(0.35),
                 day, size=12, bold=True, color=ORANGE)
        add_text(s, x + Inches(0.3), Inches(2.3), card_w - Inches(0.6), Inches(0.5),
                 subtitle, size=22, bold=True, color=WHITE)
        add_multiline(s, x + Inches(0.3), Inches(3.0), card_w - Inches(0.6), Inches(3.5),
                      [f"• {b}" for b in bullets], size=14, color=LIGHT_GRAY,
                      line_spacing=1.4)
    add_slide_footer(s, num, TOTAL_SLIDES, "Week overview")
    add_notes(s, "Orient students to the week before diving in.  Each day "
              "builds on the previous.  Monday today: we set up the physics and "
              "hand over the tools.  Wednesday: we go deeper on district energy "
              "and you demo the workbook.  Friday: students synthesize findings "
              "and frame SETS critique.")


# =====================================================================
# MONDAY
# =====================================================================

def slide_day_divider(num, day, subtitle, section):
    s = add_slide()
    fill_background(s, ORANGE)
    # Day huge
    add_text(s, Inches(0.8), Inches(1.8), Inches(12), Inches(0.5),
             f"DAY {day[0]}" if day[0].isdigit() else "",
             size=14, color=WHITE, bold=True)
    add_text(s, Inches(0.8), Inches(2.3), Inches(12), Inches(2.5),
             day, size=80, bold=True, color=WHITE)
    add_text(s, Inches(0.8), Inches(4.6), Inches(12), Inches(1.0),
             subtitle, size=30, color=WHITE, italic=True, font="Calibri")
    # Custom footer with light colors for contrast against orange
    add_text(s, Inches(0.25), Inches(7.15), Inches(2), Inches(0.25),
             f"{num} / {TOTAL_SLIDES}", size=9, color=WHITE, bold=True)
    add_text(s, Inches(11), Inches(7.15), Inches(2.2), Inches(0.25),
             section, size=9, color=WHITE, bold=True, align=PP_ALIGN.RIGHT)
    add_notes(s, f"Transition into {day}.")


def slide_mon_puzzle(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "THE PUZZLE", "What if a data center could heat a greenhouse?")
    # Left column: the two realities
    add_panel(s, Inches(0.5), Inches(1.8), Inches(6.0), Inches(4.8))
    add_text(s, Inches(0.7), Inches(2.0), Inches(5.6), Inches(0.4),
             "Fact 1", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.7), Inches(2.35), Inches(5.6), Inches(0.8),
             "Data centers produce heat continuously.",
             size=22, bold=True, color=WHITE)
    add_multiline(s, Inches(0.7), Inches(3.3), Inches(5.6), Inches(1.3),
                  ["A 1 MW data center dissipates roughly one megawatt as waste heat,",
                   "24 hours a day, 365 days a year, forever.",
                   "That's about 9 gigawatt-hours per year of free thermal energy."],
                  size=14, color=LIGHT_GRAY, line_spacing=1.4)
    add_text(s, Inches(0.7), Inches(4.8), Inches(5.6), Inches(0.4),
             "Fact 2", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.7), Inches(5.15), Inches(5.6), Inches(0.8),
             "Greenhouses need heat all winter.",
             size=22, bold=True, color=WHITE)
    add_multiline(s, Inches(0.7), Inches(6.05), Inches(5.6), Inches(0.5),
                  ["A 50,000 ft² greenhouse in Lincoln demands about 1.8 GWh per year."],
                  size=14, color=LIGHT_GRAY)
    # Right column: the question
    add_panel(s, Inches(6.8), Inches(1.8), Inches(6.0), Inches(4.8), fill=RGBColor(0x1a, 0x10, 0x05))
    add_text(s, Inches(7.0), Inches(2.0), Inches(5.6), Inches(0.4),
             "The question", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(7.0), Inches(2.4), Inches(5.6), Inches(3),
             "Can one be the heat source for the other?",
             size=28, bold=True, color=WHITE)
    add_multiline(s, Inches(7.0), Inches(4.8), Inches(5.6), Inches(2.0),
                  ["That is the core of the Regenerative AI project.",
                   "This week you will answer two sub-questions in detail."],
                  size=15, color=LIGHT_GRAY, line_spacing=1.4, font="Calibri")
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Hook the class.  The 1 MW DC and 50k ft² greenhouse numbers "
              "are what they will vary in the workbook.  Don't solve it yet.  "
              "Just sit with the mismatch.  9 GWh vs 1.8 GWh sounds like "
              "5x surplus — but does 'annual' energy balance tell the whole story?")


def slide_mon_place(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "THE PLACE", "Nebraska Innovation Campus")

    # Left: players list
    players = [
        ("HCC",   "Holland Computing Center",    "UNL's existing 500 kW HPC facility",    ORANGE),
        ("CRES",  "Combined Renewable Energy System", "26 MW thermal district loop", BLUE),
        ("GIC",   "Greenhouse Innovation Center", "Existing CEA greenhouse on the CRES loop", GREEN),
        ("NIC",   "Nebraska Innovation Campus",   "UNL research-park site where this all happens", AMBER),
    ]
    add_panel(s, Inches(0.5), Inches(1.8), Inches(7.5), Inches(4.9))
    add_text(s, Inches(0.7), Inches(2.0), Inches(7.0), Inches(0.4),
             "The players", size=11, color=ORANGE, bold=True)
    for i, (acronym, name, desc, rgb) in enumerate(players):
        y = Inches(2.55) + i * Inches(1.0)
        # colored circle with acronym
        c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.8), y, Inches(0.85), Inches(0.85))
        c.fill.solid(); c.fill.fore_color.rgb = rgb; c.line.fill.background()
        tf = c.text_frame
        tf.margin_left = tf.margin_right = Inches(0.02)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = acronym
        r.font.name = "Calibri"; r.font.bold = True; r.font.size = Pt(12); r.font.color.rgb = BG_DARK
        add_text(s, Inches(1.85), y, Inches(5.8), Inches(0.45),
                 name, size=16, bold=True, color=WHITE)
        add_text(s, Inches(1.85), y + Inches(0.42), Inches(5.8), Inches(0.5),
                 desc, size=12, color=LIGHT_GRAY)

    # Right: placeholder image box
    add_panel(s, Inches(8.3), Inches(1.8), Inches(4.5), Inches(4.9), fill=BG_SOFT)
    add_text(s, Inches(8.5), Inches(3.8), Inches(4.1), Inches(0.4),
             "[ NIC campus map ]", size=14, color=MUTED_GRAY, align=PP_ALIGN.CENTER, italic=True)
    add_text(s, Inches(8.5), Inches(4.2), Inches(4.1), Inches(0.5),
             "Add image before class", size=11, color=LABEL_GRAY, align=PP_ALIGN.CENTER, italic=True)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Five players.  HCC is the realistic small campus DC (500 kW).  "
              "Scott Data Center in Omaha (12 MW) is mentioned later for scale.  "
              "CRES is the existing wastewater-loop thermal infrastructure with "
              "26 MW design capacity but only 1.8 MW current use - huge spare "
              "capacity.  GIC is the existing greenhouse on that loop.  All of "
              "this already exists; the project adds a new DC + production "
              "greenhouse onto the existing CRES.")


def slide_mon_first_law(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "FIRST LAW OF THERMODYNAMICS", "Electricity in equals heat out")
    # Big statement
    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(2.0))
    add_text(s, Inches(0.8), Inches(1.9), Inches(11.8), Inches(1.6),
             "Energy cannot be created or destroyed.  In a data center, "
             "nearly all the electricity you put in comes out as heat.",
             size=24, color=WHITE, font="Calibri", anchor=MSO_ANCHOR.MIDDLE)
    # Flow diagram under the statement
    y_flow = Inches(4.2)
    box_w = Inches(2.8); box_h = Inches(1.3)
    # electricity in
    add_panel(s, Inches(0.8), y_flow, box_w, box_h, fill=BG_PANEL)
    add_text(s, Inches(0.8), y_flow + Inches(0.15), box_w, Inches(0.3),
             "ELECTRICITY IN", size=11, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, Inches(0.8), y_flow + Inches(0.45), box_w, Inches(0.6),
             "1 MW", size=30, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    # arrow
    arr1 = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
        Inches(3.9), y_flow + Inches(0.55), Inches(0.8), Inches(0.3))
    arr1.fill.solid(); arr1.fill.fore_color.rgb = ORANGE; arr1.line.fill.background()
    # compute
    add_panel(s, Inches(4.9), y_flow, box_w, box_h, fill=BG_SOFT, border=ORANGE)
    add_text(s, Inches(4.9), y_flow + Inches(0.15), box_w, Inches(0.3),
             "DATA CENTER", size=11, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, Inches(4.9), y_flow + Inches(0.45), box_w, Inches(0.6),
             "Compute", size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    # arrow
    arr2 = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
        Inches(7.95), y_flow + Inches(0.55), Inches(0.8), Inches(0.3))
    arr2.fill.solid(); arr2.fill.fore_color.rgb = ORANGE; arr2.line.fill.background()
    # heat out
    add_panel(s, Inches(9.0), y_flow, box_w, box_h, fill=BG_PANEL)
    add_text(s, Inches(9.0), y_flow + Inches(0.15), box_w, Inches(0.3),
             "HEAT OUT", size=11, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, Inches(9.0), y_flow + Inches(0.45), box_w, Inches(0.6),
             "≈ 1 MW", size=30, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

    add_text(s, Inches(0.8), Inches(6.1), Inches(11.7), Inches(0.8),
             "Compute work is an almost free byproduct of moving energy "
             "through silicon.  The \"waste\" heat is there whether we use it or not.",
             size=15, italic=True, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "First Law is the conceptual anchor for everything that follows.  "
              "The only thing that moderates 'electricity in = heat out' is "
              "radio waves leaving the building (WiFi, etc.) which are a "
              "rounding error.  The teaching point: don't think of the heat as "
              "a problem to be rejected.  Think of it as a resource that is "
              "already there, waiting for a consumer.")


def slide_mon_pue(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "PUE · POWER USAGE EFFECTIVENESS", "How much facility overhead?")
    # Formula panel
    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(1.5))
    add_text(s, Inches(0.8), Inches(1.85), Inches(12), Inches(0.4),
             "Definition", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.8), Inches(2.2), Inches(12), Inches(1),
             "PUE  =  Total Facility Power  ÷  IT Equipment Power",
             size=22, bold=True, color=WHITE, font="Calibri")

    # Ranges table
    ranges = [
        ("Hyperscale (Meta, Google)",           "1.1 – 1.2",       GREEN),
        ("Enterprise Tier III colocation",      "1.3 – 1.5",       ORANGE),
        ("Academic HPC / older facilities",     "1.5 – 1.8",       AMBER),
        ("HCC (our teaching anchor)",           "≈ 1.55",          ORANGE),
    ]
    y = Inches(3.6)
    add_text(s, Inches(0.8), y - Inches(0.25), Inches(8), Inches(0.35),
             "Typical values by facility class", size=11, bold=True, color=ORANGE)
    for i, (label, val, rgb) in enumerate(ranges):
        yy = y + Inches(0.15) + i * Inches(0.6)
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), yy, Inches(0.1), Inches(0.45))
        strip.fill.solid(); strip.fill.fore_color.rgb = rgb; strip.line.fill.background()
        add_text(s, Inches(1.0), yy, Inches(7.5), Inches(0.45),
                 label, size=15, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(8.5), yy, Inches(3.5), Inches(0.45),
                 val, size=18, bold=True, color=WHITE, font="Calibri", anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.8), Inches(6.5), Inches(12), Inches(0.6),
             "A PUE of 1.5 means 1 watt of compute plus 0.5 W of overhead = 1.5 W total facility draw.",
             size=13, italic=True, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "PUE is one of two efficiency numbers we need.  PUE tells you "
              "'how much extra did we spend on cooling, UPS, lighting'.  It does "
              "NOT tell you 'how much of that heat can we recover'.  That's ERF, "
              "next slide.  HCC at 1.55 is a defensible teaching bucket per the "
              "Mili consult 002 guidance.")


def slide_mon_erf(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "ERF · ENERGY REUSE FACTOR", "How much of that heat can we actually capture?")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(1.5))
    add_text(s, Inches(0.8), Inches(1.85), Inches(12), Inches(0.4),
             "Definition", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.8), Inches(2.2), Inches(12), Inches(1),
             "ERF  =  Heat recovered for external use  ÷  Total facility energy",
             size=20, bold=True, color=WHITE, font="Calibri")

    # Two comparison cards
    add_metric_card(s, Inches(0.5), Inches(3.5), Inches(6), Inches(3),
                    "Liquid-cooled direct-to-chip",
                    "ERF ≈ 0.75",
                    "Hot coolant at 40-50 °C runs directly across processor chips.  "
                    "High heat quality, designed reuse loop.  Our ambitious teaching case.",
                    accent=GREEN)
    add_metric_card(s, Inches(6.9), Inches(3.5), Inches(6), Inches(3),
                    "Air-cooled as-is",
                    "ERF ≈ 0.30 - 0.50",
                    "Warm air through racks at 25-35 °C.  Diffuse, harder to reuse.  "
                    "HCC-class, no existing reuse infrastructure.",
                    accent=RED)
    add_text(s, Inches(0.8), Inches(6.8), Inches(12), Inches(0.4),
             "The same data center with a different cooling architecture delivers very different usable heat.",
             size=13, italic=True, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "ERF is THE teaching-dangerous parameter per Mili consult 001.  "
              "Students need to understand: high ERF is not a facility property, "
              "it is a facility-plus-infrastructure design choice.  The workbook "
              "is locked at liquid-cooled 0.75 so students don't have to worry "
              "about ERF as a variable; the point is to flag its envelope.")


def slide_mon_worked_example(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "WORKED EXAMPLE · HCC HEAT BUDGET", "Put the pieces together")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))
    # Rows of calculation
    y = Inches(1.95)
    rows = [
        ("IT load",                              "500 kW",           "HCC baseline"),
        ("× PUE",                                "× 1.55",           "academic HPC bucket"),
        ("= Total facility power",               "= 775 kW",         "First Law → heat rejection rate"),
        ("× Operating hours/yr",                 "× 8,760 hr",       "24/7/365"),
        ("= Annual facility energy",             "= 6,789,000 kWh",  "all becomes heat"),
        ("× ERF (liquid-cooled, ambitious)",     "× 0.75",           "capture fraction"),
        ("= Annual recoverable heat",            "= 5,091,750 kWh",  "available to a greenhouse"),
    ]
    for i, (lbl, val, note) in enumerate(rows):
        yy = y + i * Inches(0.55)
        highlight = i == len(rows) - 1
        color_val = ORANGE if highlight else WHITE
        size_val = 20 if highlight else 16
        bold_val = True if highlight else True
        add_text(s, Inches(0.8), yy, Inches(4.8), Inches(0.5),
                 lbl, size=14, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(5.8), yy, Inches(3.5), Inches(0.5),
                 val, size=size_val, color=color_val, bold=bold_val,
                 font="Calibri", anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(9.4), yy, Inches(3.4), Inches(0.5),
                 note, size=11, color=MUTED_GRAY, italic=True, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.8), Inches(6.85), Inches(12), Inches(0.4),
             "Student check: what happens to recoverable heat if ERF drops to 0.3 (air-cooled)?",
             size=13, italic=True, color=AMBER)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Walk through this live.  Do the arithmetic on the whiteboard "
              "or ask a student to.  At ERF 0.3 (air-cooled), the result drops to "
              "~2 GWh instead of 5 GWh - a 60% reduction from one parameter change.  "
              "This previews the topology conversation on Wednesday.")


def slide_mon_envelope(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "GREENHOUSE AS HEAT SINK", "Envelope equation")

    # Left: formula and definition
    add_panel(s, Inches(0.5), Inches(1.7), Inches(7.5), Inches(5))
    add_text(s, Inches(0.8), Inches(1.9), Inches(7.0), Inches(0.4),
             "Envelope heat-loss equation", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.8), Inches(2.3), Inches(7.0), Inches(1.1),
             "Q  =  U  ×  SA  ×  ΔT",
             size=36, bold=True, color=WHITE, font="Calibri")
    defs = [
        ("Q",  "heat loss rate — BTU/hr or kWh/hr"),
        ("U",  "overall heat transfer coefficient — BTU/(ft²·°F·hr)"),
        ("SA", "envelope surface area — ft²"),
        ("ΔT", "inside-outside temperature difference — °F"),
    ]
    for i, (sym, desc) in enumerate(defs):
        yy = Inches(3.6) + i * Inches(0.55)
        add_text(s, Inches(0.8), yy, Inches(0.6), Inches(0.45),
                 sym, size=20, bold=True, color=ORANGE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(1.5), yy, Inches(6.3), Inches(0.45),
                 desc, size=14, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)

    # Right: why greenhouses are bad at it
    add_panel(s, Inches(8.3), Inches(1.7), Inches(4.5), Inches(5))
    add_text(s, Inches(8.5), Inches(1.9), Inches(4.1), Inches(0.4),
             "Why greenhouses leak heat", size=11, color=ORANGE, bold=True)
    points = [
        ("1", "Transparent covers (for sunlight)"),
        ("2", "High envelope-to-floor ratio"),
        ("3", "Year-round 24/7 setpoint"),
    ]
    for i, (n, t) in enumerate(points):
        yy = Inches(2.5) + i * Inches(1.25)
        add_circle_label(s, Inches(8.5), yy, Inches(0.4), n)
        add_text(s, Inches(9.0), yy, Inches(3.6), Inches(0.4),
                 t, size=15, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "The envelope equation is the core of the greenhouse-side "
              "calculation.  It is the same equation you see for any heated "
              "building, just with thinner, leakier materials and typically "
              "more envelope per unit floor area.  Students will compute Q "
              "in the workbook using HDD for ΔT integrated across the year.")


def slide_mon_uvalue(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "U-VALUE · MATERIAL MATTERS", "Cutting the cover's U-value cuts heating demand linearly")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))
    # Three cover materials as rows
    materials = [
        ("Single polyethylene",        "1.20",  1.20/1.20, RED),
        ("Double polyethylene",        "0.70",  0.70/1.20, ORANGE),
        ("Double polycarbonate",       "0.55",  0.55/1.20, GREEN),
    ]
    add_text(s, Inches(0.8), Inches(1.9), Inches(5), Inches(0.4),
             "Cover material", size=11, color=MUTED_GRAY, bold=True)
    add_text(s, Inches(5.8), Inches(1.9), Inches(2), Inches(0.4),
             "U-value", size=11, color=MUTED_GRAY, bold=True)
    add_text(s, Inches(8.0), Inches(1.9), Inches(4.8), Inches(0.4),
             "Relative heating demand", size=11, color=MUTED_GRAY, bold=True)
    max_bar_w = Inches(4.3)
    for i, (name, u, ratio, rgb) in enumerate(materials):
        yy = Inches(2.5) + i * Inches(1.2)
        add_text(s, Inches(0.8), yy, Inches(5), Inches(0.5),
                 name, size=18, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(5.8), yy, Inches(2), Inches(0.5),
                 u, size=22, bold=True, color=rgb, font="Calibri", anchor=MSO_ANCHOR.MIDDLE)
        # bar
        bar_w = int(max_bar_w * ratio)
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.0), yy + Inches(0.1), bar_w, Inches(0.3))
        bar.fill.solid(); bar.fill.fore_color.rgb = rgb; bar.line.fill.background()
        add_text(s, Inches(8.0) + bar_w + Inches(0.1), yy, Inches(1.5), Inches(0.5),
                 f"{ratio*100:.0f}%", size=13, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.8), Inches(6.3), Inches(12), Inches(0.4),
             "We use U = 0.7 (double polyethylene) as the teaching baseline — "
             "realistic for a production greenhouse.",
             size=13, italic=True, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "The linear proportionality matters.  If you halve U, you halve "
              "Q at the same SA and ΔT.  Students should note that cover choice "
              "is a legitimate design lever, separate from DC size and GH size.")


def slide_mon_hdd(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "HDD · HEATING DEGREE DAYS", "Compressing a year of weather into one number")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))
    add_text(s, Inches(0.8), Inches(1.9), Inches(6), Inches(0.4),
             "Lincoln, NE monthly HDD (base 65 °F)", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.8), Inches(2.3), Inches(6), Inches(0.5),
             "Annual total: ~6,272 °F·day  (NOAA 1991-2020 normal)",
             size=14, color=LIGHT_GRAY, italic=True)
    # Legend for bar colors (with actual colored swatches)
    sw1 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(7), Inches(2.38), Inches(0.22), Inches(0.22))
    sw1.fill.solid(); sw1.fill.fore_color.rgb = ORANGE; sw1.line.fill.background()
    add_text(s, Inches(7.3), Inches(2.33), Inches(2.5), Inches(0.4),
             "Winter peak (Dec-Feb)", size=11, color=LIGHT_GRAY, italic=True)
    sw2 = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(10), Inches(2.38), Inches(0.22), Inches(0.22))
    sw2.fill.solid(); sw2.fill.fore_color.rgb = BLUE; sw2.line.fill.background()
    add_text(s, Inches(10.3), Inches(2.33), Inches(2.5), Inches(0.4),
             "Other months", size=11, color=LIGHT_GRAY, italic=True)

    # Bar chart (manual)
    months = [("Jan",1349),("Feb",1067),("Mar",780),("Apr",401),
              ("May",145),("Jun",22),("Jul",1),("Aug",10),
              ("Sep",96),("Oct",366),("Nov",810),("Dec",1225)]
    max_hdd = 1400
    chart_left = Inches(0.8)
    chart_top = Inches(3.0)
    chart_height = Inches(3.2)
    bar_width = Inches(0.75)
    bar_gap = Inches(0.2)
    for i, (m, v) in enumerate(months):
        x = chart_left + i * (bar_width + bar_gap)
        h = int(chart_height * (v / max_hdd))
        y = chart_top + chart_height - h
        # highlight DJF
        color = ORANGE if m in ("Dec","Jan","Feb") else BLUE
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, bar_width, h)
        bar.fill.solid(); bar.fill.fore_color.rgb = color; bar.line.fill.background()
        # value label
        add_text(s, x - Inches(0.1), y - Inches(0.3), bar_width + Inches(0.2), Inches(0.3),
                 str(v), size=9, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
        # month label
        add_text(s, x - Inches(0.1), chart_top + chart_height + Inches(0.05),
                 bar_width + Inches(0.2), Inches(0.3),
                 m, size=10, color=MUTED_GRAY, align=PP_ALIGN.CENTER)

    add_text(s, Inches(0.8), Inches(6.5), Inches(12), Inches(0.4),
             "December, January, February together = 58% of annual heating demand.",
             size=13, italic=True, color=ORANGE, bold=True)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Show them the lopsided distribution.  Most of the heating "
              "happens in three months.  July demand is essentially zero.  "
              "This lopsidedness is why 'annual energy balance' is not the same "
              "as 'cold-season coverage'.")


def slide_mon_peak_vs_annual_teaser(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "PEAK WEEK vs ANNUAL", "Two very different answers")

    # Big visual: left card annual, right card peak, arrow showing factor of 4
    # Annual card
    add_metric_card(s, Inches(0.5), Inches(2.0), Inches(5.5), Inches(4),
                    "Annual energy balance",
                    "≈ 110,000 ft²",
                    "One 500 kW DC 'breaks even' against a greenhouse this "
                    "big on annual total energy.  Assumes perfect seasonal "
                    "storage and zero rejection.",
                    accent=BLUE)
    # Peak card
    add_metric_card(s, Inches(7.3), Inches(2.0), Inches(5.5), Inches(4),
                    "Peak-week coverage",
                    "≈ 34,000 ft²",
                    "One 500 kW DC can cover greenhouse demand during the "
                    "coldest week only up to this footprint.  No buffer "
                    "assumed.",
                    accent=ORANGE)
    # Arrow between
    arr = s.shapes.add_shape(MSO_SHAPE.LEFT_RIGHT_ARROW,
        Inches(6.05), Inches(3.6), Inches(1.2), Inches(0.8))
    arr.fill.solid(); arr.fill.fore_color.rgb = AMBER; arr.line.fill.background()
    add_text(s, Inches(6.0), Inches(4.5), Inches(1.3), Inches(0.4),
             "÷ 3.3×", size=14, bold=True, color=AMBER, align=PP_ALIGN.CENTER)

    add_text(s, Inches(0.5), Inches(6.5), Inches(12.4), Inches(0.5),
             "The deck's \"11 greenhouses\" answer is annual balance.  "
             "Cold-season reality is roughly one-third of that.",
             size=15, italic=True, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Tease the big teaching moment without resolving it.  The "
              "factor-of-four gap between annual balance and peak coverage is "
              "the entire reason this is an interesting engineering question "
              "instead of a multiplication exercise.  On Wednesday we'll "
              "explore WHY the gap exists.")


def slide_mon_questions(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "THE TWO PROJECT QUESTIONS", "What you will answer this week")

    add_metric_card(s, Inches(0.5), Inches(1.8), Inches(6.1), Inches(4.8),
                    "Question 1",
                    "The ratio",
                    "What DC-to-greenhouse size ratio supports the greenhouse "
                    "through the cold season?\n\n"
                    "You vary both and discover where the system is "
                    "matched, oversized, or undersized.",
                    accent=ORANGE)
    add_metric_card(s, Inches(6.8), Inches(1.8), Inches(6.0), Inches(4.8),
                    "Question 2",
                    "Coupled vs decoupled",
                    "From an energy perspective, is it better to have a system "
                    "that is coupled with NIC's existing infrastructure or "
                    "decoupled (standalone)?\n\n"
                    "You compare both topologies at the same DC/GH combinations.",
                    accent=BLUE)
    add_text(s, Inches(0.5), Inches(6.7), Inches(12.4), Inches(0.5),
             "Friday: you explain your answers and flag what the model cannot tell you.",
             size=13, italic=True, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Make clear these are engineering questions with numerical "
              "answers, but the answers are curves and ranges, not single "
              "numbers.  The SETS critique comes in on Friday when students "
              "articulate what the model does not cover (economics, institutional "
              "dynamics, scale mismatch).")


def slide_mon_artifacts(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "YOUR TOOLS THIS WEEK", "Three artifacts, one project")

    artifacts = [
        ("Study guide",       "PDF or Markdown", "9 modules from novice to confident user.  "
                                                 "Read modules 1-4 by Wednesday.",    BLUE),
        ("Excel workbook",    "xlsx",            "Two sheets (Coupled, Decoupled).  "
                                                 "You vary GH footprint and DC size.",  ORANGE),
        ("Streamlit explorer", "Optional",       "Full interactive app with coverage "
                                                 "curves, buffer toggle.  Extra credit.", GREEN),
    ]
    for i, (name, fmt, desc, rgb) in enumerate(artifacts):
        y = Inches(2.0) + i * Inches(1.6)
        add_panel(s, Inches(0.5), y, Inches(12.4), Inches(1.35))
        # colored strip
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), y, Inches(0.15), Inches(1.35))
        strip.fill.solid(); strip.fill.fore_color.rgb = rgb; strip.line.fill.background()
        add_text(s, Inches(0.9), y + Inches(0.15), Inches(4), Inches(0.4),
                 name, size=20, bold=True, color=WHITE)
        add_text(s, Inches(0.9), y + Inches(0.6), Inches(4), Inches(0.3),
                 fmt.upper(), size=11, color=rgb, bold=True)
        add_text(s, Inches(5.5), y + Inches(0.3), Inches(7.2), Inches(0.9),
                 desc, size=14, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Distribute the three items.  Study guide is the reading; "
              "workbook is the hands-on tool; Streamlit app is optional and "
              "gives a richer interface for students who want to dig deeper.  "
              "Highlight that the memo at the end is the deliverable.")


def slide_mon_homework(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "MONDAY HOMEWORK", "Before Wednesday")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(4.5))
    tasks = [
        ("Read",      "Study guide modules 1-4",
                      "Energy basics, building envelope, climate/HDD, data centers."),
        ("Compute",   "Hand-compute HCC recoverable heat at ERF 0.30",
                      "See how a single parameter change moves the answer."),
        ("Install",   "Python and Excel ready on your laptop",
                      "Workbook works in any spreadsheet; Streamlit needs Python 3.9+."),
        ("Think",     "Predict before you compute",
                      "On Wednesday you'll run the workbook. Be ready to predict "
                      "what happens to coverage when you halve the GH."),
    ]
    for i, (verb, title, desc) in enumerate(tasks):
        y = Inches(2.1) + i * Inches(1.0)
        add_text(s, Inches(0.9), y, Inches(1.5), Inches(0.4),
                 verb.upper(), size=14, bold=True, color=ORANGE)
        add_text(s, Inches(2.5), y, Inches(10), Inches(0.4),
                 title, size=17, bold=True, color=WHITE)
        add_text(s, Inches(2.5), y + Inches(0.42), Inches(10), Inches(0.5),
                 desc, size=12, color=LIGHT_GRAY, italic=True)

    add_text(s, Inches(0.5), Inches(6.6), Inches(12.4), Inches(0.5),
             "Office hours Tuesday 2-4 PM.  Bring questions.",
             size=14, italic=True, color=AMBER, align=PP_ALIGN.CENTER)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_MON)
    add_notes(s, "Concrete homework.  Modules 1-4 of the study guide cover "
              "exactly the material we did today plus a bit more depth.  The "
              "ERF 0.30 calculation is the same chain from slide 11 with one "
              "number swapped.  Wednesday we'll build directly on this.")


# =====================================================================
# WEDNESDAY
# =====================================================================

def slide_wed_district_energy(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "DISTRICT ENERGY SYSTEMS", "Shared thermal infrastructure")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(7.5), Inches(5))
    add_text(s, Inches(0.8), Inches(1.9), Inches(7), Inches(0.4),
             "Definition", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.8), Inches(2.3), Inches(7), Inches(2),
             "A district energy system serves multiple buildings or "
             "facilities from a central thermal source via a shared loop.",
             size=18, color=WHITE, line_spacing=1.3)
    reasons = [
        ("Economies of scale",  "One big heat source beats many small boilers"),
        ("Access to unusual heat sources", "Wastewater, geothermal, industrial waste heat"),
        ("Resilience",          "Reroute around single failures"),
        ("Environmental efficiency", "Easier to add storage, renewables, waste-heat partners"),
    ]
    for i, (h, d) in enumerate(reasons):
        yy = Inches(4.1) + i * Inches(0.55)
        add_circle_label(s, Inches(0.8), yy + Inches(0.05), Inches(0.35),
                         str(i+1), rgb=ORANGE)
        add_text(s, Inches(1.3), yy, Inches(3), Inches(0.4),
                 h, size=14, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(4.3), yy, Inches(3.5), Inches(0.4),
                 d, size=12, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)

    # Right: real examples
    add_panel(s, Inches(8.3), Inches(1.7), Inches(4.5), Inches(5))
    add_text(s, Inches(8.5), Inches(1.9), Inches(4.1), Inches(0.4),
             "Real examples", size=11, color=ORANGE, bold=True)
    examples = [
        ("Cornell University",   "Campus-scale GSHP, ~60 MW"),
        ("Stockholm",            "Whole-city district heating"),
        ("Helsinki",             "Uses DC waste heat already"),
        ("NIC (our case)",       "CRES wastewater loop, 26 MW"),
    ]
    for i, (place, desc) in enumerate(examples):
        yy = Inches(2.6) + i * Inches(1.0)
        add_text(s, Inches(8.5), yy, Inches(4.1), Inches(0.4),
                 place, size=15, bold=True, color=WHITE)
        add_text(s, Inches(8.5), yy + Inches(0.4), Inches(4.1), Inches(0.5),
                 desc, size=12, color=LIGHT_GRAY, italic=True)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "District energy is the conceptual frame for this entire "
              "project.  CRES is already a district system; we are adding a new "
              "heat source (DC) and a new heat sink (GH) to it.  Mention Helsinki "
              "specifically: they route DC waste heat into the city's district "
              "heating network, at scale.  This is not experimental.")


def slide_wed_cres(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "CRES · OUR EXISTING DISTRICT SYSTEM", "26 MW design capacity, ~1.8 MW current use")

    specs = [
        ("Design thermal capacity", "26 MW",           "7,500 tons cooling"),
        ("Design flow",             "18,000 GPM",      "pumped through the plant"),
        ("Winter supply/return",    "54 / 44 °F",      "NIC-side secondary loop"),
        ("Summer supply/return",    "78 / 88 °F",      "cooling mode reversal"),
        ("Current peak load",       "~1.8 MW",         "NIC Offices + Labs + GIC"),
        ("Spare capacity",          "~24 MW",          "available for new consumers"),
    ]
    # 3x2 grid of cards
    card_w = Inches(4.0)
    card_h = Inches(2.1)
    gap = Inches(0.15)
    start_x = Inches(0.6)
    start_y = Inches(1.9)
    for i, (label, val, note) in enumerate(specs):
        col = i % 3
        row = i // 3
        x = start_x + col * (card_w + gap)
        y = start_y + row * (card_h + gap)
        add_panel(s, x, y, card_w, card_h)
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, card_w, Pt(3))
        strip.fill.solid(); strip.fill.fore_color.rgb = ORANGE; strip.line.fill.background()
        add_text(s, x + Inches(0.2), y + Inches(0.15), card_w - Inches(0.4), Inches(0.3),
                 label.upper(), size=10, bold=True, color=LABEL_GRAY)
        add_text(s, x + Inches(0.2), y + Inches(0.45), card_w - Inches(0.4), Inches(0.9),
                 val, size=28, bold=True, color=WHITE)
        add_text(s, x + Inches(0.2), y + Inches(1.4), card_w - Inches(0.4), Inches(0.6),
                 note, size=11, color=LIGHT_GRAY, italic=True)

    add_text(s, Inches(0.6), Inches(6.5), Inches(12.2), Inches(0.4),
             "Spare capacity of 24 MW dwarfs the DC output (≈ 1 MW).  "
             "This justifies the \"infinite reservoir\" assumption in coupled mode.",
             size=13, italic=True, color=AMBER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "The spare capacity number is the structural reason coupled "
              "mode works at teaching scope.  CRES can absorb anything we throw "
              "at it at the DC scales students will explore.  If students ever "
              "push to 20+ MW in the model, the assumption starts to bite - "
              "that's a simplification to flag on Friday.")


def slide_wed_heat_exchangers(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "HEAT EXCHANGERS", "Two fluids trade heat without mixing")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))

    # Left: counter-flow diagram
    # HX body (background)
    hx_left = Inches(1.6); hx_top = Inches(3.1); hx_w = Inches(3.0); hx_h = Inches(1.5)
    hx = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, hx_left, hx_top, hx_w, hx_h)
    hx.adjustments[0] = 0.08
    hx.fill.solid(); hx.fill.fore_color.rgb = BG_SOFT
    hx.line.color.rgb = AMBER; hx.line.width = Pt(1.5)
    # HX label and caption positioned above and below the transfer arrows
    add_text(s, hx_left, hx_top + Inches(0.3), hx_w, Inches(0.3),
             "(fluids stay separate)", size=10, italic=True, color=LIGHT_GRAY,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # HOT pipe across top — flows LEFT to RIGHT through HX
    pipe_hot_y = hx_top + Inches(0.15)
    p_hot_l = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), pipe_hot_y, hx_left - Inches(0.6), Inches(0.15))
    p_hot_l.fill.solid(); p_hot_l.fill.fore_color.rgb = RED; p_hot_l.line.fill.background()
    p_hot_r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, hx_left + hx_w, pipe_hot_y, Inches(1.0), Inches(0.15))
    p_hot_r.fill.solid(); p_hot_r.fill.fore_color.rgb = ORANGE_LIGHT; p_hot_r.line.fill.background()
    # Hot inlet arrow (far left)
    arr_hi = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(0.2), pipe_hot_y - Inches(0.05), Inches(0.4), Inches(0.25))
    arr_hi.fill.solid(); arr_hi.fill.fore_color.rgb = RED; arr_hi.line.fill.background()
    # Hot outlet arrow (far right)
    arr_ho = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, hx_left + hx_w + Inches(1.0), pipe_hot_y - Inches(0.05), Inches(0.4), Inches(0.25))
    arr_ho.fill.solid(); arr_ho.fill.fore_color.rgb = ORANGE_LIGHT; arr_ho.line.fill.background()
    # Labels
    add_text(s, Inches(0.2), pipe_hot_y - Inches(0.45), Inches(1.5), Inches(0.35),
             "Hot in", size=11, bold=True, color=RED)
    add_text(s, hx_left + hx_w + Inches(0.7), pipe_hot_y - Inches(0.45), Inches(1.5), Inches(0.35),
             "Hot out (cooler)", size=11, bold=True, color=ORANGE_LIGHT)

    # COLD pipe across bottom — flows RIGHT to LEFT (counter-flow)
    pipe_cold_y = hx_top + hx_h - Inches(0.3)
    p_cold_l = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), pipe_cold_y, hx_left - Inches(0.6), Inches(0.15))
    p_cold_l.fill.solid(); p_cold_l.fill.fore_color.rgb = BLUE; p_cold_l.line.fill.background()
    p_cold_r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, hx_left + hx_w, pipe_cold_y, Inches(1.0), Inches(0.15))
    p_cold_r.fill.solid(); p_cold_r.fill.fore_color.rgb = BLUE; p_cold_r.line.fill.background()
    # Cold outlet arrow (far left, pointing left)
    arr_co = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(0.2), pipe_cold_y - Inches(0.05), Inches(0.4), Inches(0.25))
    arr_co.fill.solid(); arr_co.fill.fore_color.rgb = AMBER; arr_co.line.fill.background()
    # Cold inlet arrow (far right, pointing left)
    arr_ci = s.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, hx_left + hx_w + Inches(1.0), pipe_cold_y - Inches(0.05), Inches(0.4), Inches(0.25))
    arr_ci.fill.solid(); arr_ci.fill.fore_color.rgb = BLUE; arr_ci.line.fill.background()
    # Labels
    add_text(s, Inches(0.2), pipe_cold_y + Inches(0.2), Inches(1.5), Inches(0.35),
             "Cold out (warmer)", size=11, bold=True, color=AMBER)
    add_text(s, hx_left + hx_w + Inches(0.7), pipe_cold_y + Inches(0.2), Inches(1.5), Inches(0.35),
             "Cold in", size=11, bold=True, color=BLUE)

    # Heat transfer indicator: three down-arrows in HX interior (moved down to avoid label overlap)
    for i in range(3):
        xx = hx_left + Inches(0.5) + i * Inches(0.9)
        arr = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, xx, hx_top + Inches(0.7),
                                  Inches(0.25), Inches(0.55))
        arr.fill.solid(); arr.fill.fore_color.rgb = AMBER; arr.line.fill.background()

    add_text(s, Inches(0.6), Inches(5.3), Inches(5.5), Inches(0.35),
             "Counter-flow: heat transfers from hot to cold without mixing",
             size=11, italic=True, color=AMBER, align=PP_ALIGN.CENTER)

    # Right: why bother
    add_text(s, Inches(6.5), Inches(1.9), Inches(6.2), Inches(0.4),
             "Why use an HX instead of mixing?", size=11, color=ORANGE, bold=True)
    reasons = [
        "Different pressures on each side",
        "Different fluid chemistry (e.g. wastewater)",
        "Isolation for maintenance and safety",
        "Each side runs its own temperature + flow",
    ]
    for i, r in enumerate(reasons):
        add_text(s, Inches(6.7), Inches(2.5) + i * Inches(0.65), Inches(6), Inches(0.5),
                 f"• {r}", size=14, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "HX is the device that couples CRES to its consumers.  The "
              "zigzag-fin symbol students will see in the workbook-related "
              "diagrams represents HX coils.  Stress: fluids never mix.  "
              "This matters because the wastewater side has biological gunk, "
              "the NIC side is clean.")


def slide_wed_topology_coupled(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "TOPOLOGY D · COUPLED", "DC + GH share a loop, connect to CRES via central HX")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(6.2), Inches(5))
    add_text(s, Inches(0.7), Inches(1.9), Inches(5.8), Inches(0.4),
             "The idea", size=11, color=GREEN, bold=True)
    add_text(s, Inches(0.7), Inches(2.3), Inches(5.8), Inches(1.0),
             "DC and GH share a high-grade sub-loop.",
             size=20, bold=True, color=WHITE)
    add_multiline(s, Inches(0.7), Inches(3.4), Inches(5.8), Inches(3.2),
                  ["GH heat comes first from the DC directly.",
                   "Surplus flows through a central HX to the CRES Loop, offsetting NIC Offices + Labs.",
                   "Deficit flows the other direction — CRES backfills from wastewater.",
                   "CRES is effectively infinite at our scale (24 MW spare).",
                   "Result:  DC always fully used,  GH always fully served."],
                  size=14, color=LIGHT_GRAY, line_spacing=1.5)

    # Right panel: outcomes
    add_panel(s, Inches(7.0), Inches(1.7), Inches(5.8), Inches(5), border=GREEN)
    add_text(s, Inches(7.2), Inches(1.9), Inches(5.4), Inches(0.4),
             "What you always get in coupled mode", size=11, color=GREEN, bold=True)
    outcomes = [
        ("100%", "Peak-week GH coverage"),
        ("100%", "Annual DC utilization"),
        ("100%", "Annual GH coverage"),
    ]
    for i, (big, sub) in enumerate(outcomes):
        y = Inches(2.7) + i * Inches(1.3)
        add_text(s, Inches(7.2), y, Inches(2.5), Inches(0.8),
                 big, size=44, bold=True, color=GREEN, font="Calibri")
        add_text(s, Inches(9.9), y + Inches(0.15), Inches(3), Inches(0.5),
                 sub, size=14, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, Inches(7.2), Inches(6.3), Inches(5.4), Inches(0.4),
             "But: DC may not be the dominant heat source.",
             size=12, color=AMBER, italic=True)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Topology D is what Mark sketched earlier in the project.  "
              "The key teaching point: in coupled mode, the headline metrics "
              "are ALWAYS 100%.  The interesting thing is the DC direct share "
              "- the FRACTION of GH demand that actually comes from DC vs from "
              "wastewater.  That's the honest regenerative story.")


def slide_wed_topology_decoupled(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "TOPOLOGY B VARIANT · DECOUPLED", "DC and GH direct, no CRES connection")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(6.2), Inches(5))
    add_text(s, Inches(0.7), Inches(1.9), Inches(5.8), Inches(0.4),
             "The idea", size=11, color=RED, bold=True)
    add_text(s, Inches(0.7), Inches(2.3), Inches(5.8), Inches(1.0),
             "DC and GH have their own direct coupling.",
             size=20, bold=True, color=WHITE)
    add_multiline(s, Inches(0.7), Inches(3.4), Inches(5.8), Inches(3.2),
                  ["DC serves GH only.",
                   "Surplus (DC > GH) has no productive home — rejected to ambient, wasted.",
                   "Deficit (GH > DC) is unserved by this subsystem — would need natural gas / electric backup.",
                   "CRES is unchanged, still serving NIC Offices + Labs separately.",
                   "Result:  cleaner topology, worse outcomes at most DC/GH combinations."],
                  size=14, color=LIGHT_GRAY, line_spacing=1.5)

    # Right panel: outcomes
    add_panel(s, Inches(7.0), Inches(1.7), Inches(5.8), Inches(5), border=RED)
    add_text(s, Inches(7.2), Inches(1.9), Inches(5.4), Inches(0.4),
             "What you get in decoupled mode", size=11, color=RED, bold=True)
    outcomes = [
        ("varies", "Peak-week coverage"),
        ("varies", "DC utilization"),
        ("varies", "GH coverage"),
    ]
    for i, (big, sub) in enumerate(outcomes):
        y = Inches(2.7) + i * Inches(1.3)
        add_text(s, Inches(7.2), y, Inches(2.5), Inches(0.8),
                 big, size=38, bold=True, color=RED, font="Calibri", italic=True)
        add_text(s, Inches(9.9), y + Inches(0.15), Inches(3), Inches(0.5),
                 sub, size=14, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, Inches(7.2), Inches(6.3), Inches(5.4), Inches(0.4),
             "But: DC is unambiguously the heat source when it works.",
             size=12, color=GREEN, italic=True)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Topology B variant is the 'clean' or 'idealistic' version.  "
              "Conceptually simpler: one heat source, one heat sink, done.  "
              "Operationally worse: surplus has nowhere to go when GH doesn't "
              "want it, and deficit has no backup when GH wants more than DC "
              "produces.  The tradeoff is the teaching.")


def slide_wed_comparison(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "COUPLED vs DECOUPLED", "Side-by-side at Phase II reference")

    # Two comparison columns
    add_panel(s, Inches(0.5), Inches(1.7), Inches(6.0), Inches(5), border=GREEN)
    add_text(s, Inches(0.7), Inches(1.9), Inches(5.6), Inches(0.4),
             "COUPLED (Topology D)", size=12, bold=True, color=GREEN)
    rows_c = [
        ("Peak-week coverage",      "100%"),
        ("Annual DC utilization",   "100%"),
        ("Annual GH coverage",      "100%"),
        ("DC direct share",         "100%"),
        ("From wastewater",         "0%"),
    ]
    for i, (l, v) in enumerate(rows_c):
        y = Inches(2.5) + i * Inches(0.75)
        add_text(s, Inches(0.7), y, Inches(4), Inches(0.4),
                 l, size=13, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(4.9), y, Inches(1.5), Inches(0.4),
                 v, size=18, bold=True, color=GREEN, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)

    add_panel(s, Inches(6.8), Inches(1.7), Inches(6.0), Inches(5), border=RED)
    add_text(s, Inches(7.0), Inches(1.9), Inches(5.6), Inches(0.4),
             "DECOUPLED (Topology B variant)", size=12, bold=True, color=RED)
    rows_d = [
        ("Peak-week coverage",      "72.5%"),
        ("Annual DC utilization",   "36.5%"),
        ("Annual GH coverage",      "100%"),
        ("DC surplus wasted",       "3,235 MWh"),
        ("GH deficit unserved",     "0 MWh"),
    ]
    for i, (l, v) in enumerate(rows_d):
        y = Inches(2.5) + i * Inches(0.75)
        add_text(s, Inches(7.0), y, Inches(3.5), Inches(0.4),
                 l, size=13, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(10.7), y, Inches(2.0), Inches(0.4),
                 v, size=18, bold=True, color=AMBER, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
    add_text(s, Inches(0.5), Inches(6.9), Inches(12.4), Inches(0.4),
             "Default scenario: 500 kW HCC liquid-cooled, 50,000 ft² greenhouse.",
             size=11, italic=True, color=MUTED_GRAY, align=PP_ALIGN.CENTER)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Concrete numbers at one scenario.  Coupled wins on every "
              "metric at this DC/GH combo.  Decoupled wastes 3,235 MWh/yr of "
              "DC heat because there's no consumer for the surplus.  Discuss: "
              "does the tradeoff flip at other DC/GH combos?  Students will "
              "find out in the workbook.")


def slide_wed_peak_annual_details(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "PEAK WEEK vs ANNUAL · WHY", "Temporal mismatch is the culprit")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))
    add_multiline(s, Inches(0.8), Inches(1.9), Inches(11.8), Inches(5),
                  [("Annual energy balance treats heat as a single volume summed over the year.", {"size": 15, "color": WHITE, "bold": True}),
                   ("A 1 MW DC produces ≈ 9 GWh of heat per year.  A 50k ft² greenhouse demands ≈ 1.8 GWh per year.", {"size": 14, "color": LIGHT_GRAY}),
                   ("Annual ratio: DC supplies 5× what GH needs.  Looks easy.", {"size": 14, "color": AMBER}),
                   ("", {}),
                   ("Peak-week coverage treats heat as a rate during the coldest stretch.", {"size": 15, "color": WHITE, "bold": True}),
                   ("Peak week demand at a 50k ft² GH: ≈ 135 MWh/week at 0 °F design day.", {"size": 14, "color": LIGHT_GRAY}),
                   ("Peak week DC supply at 1 MW: ≈ 176 MWh/week (continuous).", {"size": 14, "color": LIGHT_GRAY}),
                   ("Peak ratio: DC supplies 1.3× demand.  Still OK here — but narrow enough that any undersizing of DC drops coverage below 100% fast.", {"size": 14, "color": AMBER}),
                   ("", {}),
                   ("The factor of ~3.8× between annual ratio and peak ratio is the entire reason this is an engineering problem.", {"size": 14, "italic": True, "color": ORANGE}),
                   ],
                  size=14, color=LIGHT_GRAY, line_spacing=1.35)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Make sure this sinks in.  Students who think \"DC produces 5× "
              "the greenhouse demand, so it's easy\" are making the exact mistake "
              "the deck was prone to.  The mistake fails not on magnitude but "
              "on timing.  DC heat is produced constantly; greenhouse wants it "
              "when it's cold.  That mismatch is what the topology choice "
              "exists to manage.")


def slide_wed_workbook_demo(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "WORKBOOK LIVE DEMO", "Three sheets, two inputs")

    # Three sheets as cards
    sheets = [
        ("Instructions",  "Read once",
         "The two questions, fixed parameters, legend, named simplifications."),
        ("Coupled",       "The editable sheet",
         "Student inputs in D5 (GH ft²) and D6 (DC kW).  Everything else is a formula."),
        ("Decoupled",     "Mirrors Coupled",
         "Input cells linked to Coupled sheet.  Change once on Coupled, updates both."),
    ]
    for i, (name, tag, desc) in enumerate(sheets):
        y = Inches(2.0) + i * Inches(1.45)
        add_panel(s, Inches(0.5), y, Inches(12.4), Inches(1.3))
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), y, Inches(0.15), Inches(1.3))
        strip.fill.solid(); strip.fill.fore_color.rgb = ORANGE; strip.line.fill.background()
        add_text(s, Inches(0.85), y + Inches(0.15), Inches(3.5), Inches(0.4),
                 name, size=20, bold=True, color=WHITE)
        add_text(s, Inches(0.85), y + Inches(0.6), Inches(3.5), Inches(0.3),
                 tag.upper(), size=10, bold=True, color=ORANGE)
        add_text(s, Inches(4.8), y + Inches(0.3), Inches(7.8), Inches(0.9),
                 desc, size=13, color=LIGHT_GRAY)

    add_text(s, Inches(0.5), Inches(6.5), Inches(12.4), Inches(0.5),
             "Demo: open the workbook.  Change GH from 50k to 100k.  Watch everything recompute.",
             size=14, italic=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Open the workbook on the projector.  Navigate through the "
              "three sheets.  Do one live parameter change per sheet so students "
              "see the linkage between Coupled and Decoupled.  Take questions.")


def slide_wed_metric_cards(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "READING THE METRIC CARDS", "What each yellow cell tells you")

    metrics = [
        ("Peak-week coverage",       "Cold-season sufficiency",
         "100% in coupled (CRES backfills); varies in decoupled."),
        ("Annual DC utilization",     "Fraction of DC heat put to use",
         "100% in coupled (surplus to NIC); varies in decoupled."),
        ("Annual GH coverage",        "Fraction of GH demand served",
         "100% in coupled (CRES backfills); varies in decoupled."),
        ("DC direct share",           "Honesty indicator in coupled mode",
         "What fraction of GH heat comes directly from DC vs wastewater."),
        ("Surplus / deficit (MWh)",   "Decoupled-only diagnostics",
         "Heat wasted to cooling tower; heat GH needed but didn't get."),
        ("DC/GH ratio",               "Sizing indicator",
         "Annual supply ÷ annual demand.  1× means matched on energy balance."),
    ]
    # 3x2 grid
    card_w = Inches(4.08)
    card_h = Inches(2.3)
    gap = Inches(0.13)
    start_x = Inches(0.5)
    start_y = Inches(1.9)
    for i, (label, sub, desc) in enumerate(metrics):
        col = i % 3
        row = i // 3
        x = start_x + col * (card_w + gap)
        y = start_y + row * (card_h + gap)
        add_panel(s, x, y, card_w, card_h)
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, card_w, Pt(3))
        strip.fill.solid(); strip.fill.fore_color.rgb = AMBER; strip.line.fill.background()
        add_text(s, x + Inches(0.2), y + Inches(0.15), card_w - Inches(0.4), Inches(0.4),
                 label, size=14, bold=True, color=WHITE)
        add_text(s, x + Inches(0.2), y + Inches(0.65), card_w - Inches(0.4), Inches(0.4),
                 sub.upper(), size=10, bold=True, color=AMBER)
        add_text(s, x + Inches(0.2), y + Inches(1.05), card_w - Inches(0.4), Inches(1.15),
                 desc, size=12, color=LIGHT_GRAY, line_spacing=1.3)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Walk through each card on the workbook.  The yellow fill "
              "marks the metric cells in rows 9-14 of both Coupled and "
              "Decoupled sheets.  Students should learn to read these without "
              "scrolling down to the monthly dispatch table.")


def slide_wed_experiment1(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "EXPERIMENT 1 · Q1 (THE RATIO)", "Fix DC, vary greenhouse footprint")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))

    add_text(s, Inches(0.8), Inches(1.9), Inches(12), Inches(0.4),
             "Procedure", size=11, color=ORANGE, bold=True)
    steps = [
        "Hold DC IT load at 1,000 kW.",
        "Vary greenhouse footprint across 8 values: 10k, 20k, 35k, 50k, 75k, 100k, 125k, 150k ft².",
        "At each footprint, record 4 numbers from the Decoupled sheet:",
        "   → peak-week coverage, annual GH coverage, annual DC utilization, annual surplus wasted.",
        "Plot all four vs footprint.  Identify the regime transitions:",
        "   → where peak-week coverage drops below 100%,",
        "   → where annual coverage drops below 100%,",
        "   → where utilization exceeds 50%.",
    ]
    for i, step in enumerate(steps):
        y = Inches(2.4) + i * Inches(0.48)
        add_text(s, Inches(0.8), y, Inches(12), Inches(0.45),
                 step, size=13, color=LIGHT_GRAY)

    add_text(s, Inches(0.8), Inches(6.3), Inches(12), Inches(0.4),
             "Expected insight: peak-week coverage crosses 100% BEFORE annual coverage does.",
             size=13, italic=True, color=AMBER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "This is the Q1 experiment.  Students hold DC constant and "
              "sweep GH.  The point is that they will see THREE thresholds, "
              "not one - peak coverage falls first, then annual coverage, then "
              "utilization saturates.  That's what 'finding the matched ratio' "
              "really means: identifying the range between thresholds.")


def slide_wed_experiment2(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "EXPERIMENT 2 · Q2 (THE TOPOLOGY GAP)", "Compare coupled vs decoupled across conditions")

    add_panel(s, Inches(0.5), Inches(1.7), Inches(12.4), Inches(5))
    add_text(s, Inches(0.8), Inches(1.9), Inches(12), Inches(0.4),
             "Procedure", size=11, color=ORANGE, bold=True)
    steps = [
        "Use the same 8 greenhouse footprints as Experiment 1.",
        "At each footprint, record the same 4 metrics from BOTH sheets (Coupled and Decoupled).",
        "Compute the gap (coupled − decoupled) for each metric at each footprint.",
        "Plot the gaps vs footprint.  Identify where coupling helps most:",
        "   → at small GH?  large GH?  in the middle?",
        "Write the result as a general principle, not just a chart.",
    ]
    for i, step in enumerate(steps):
        y = Inches(2.4) + i * Inches(0.55)
        add_text(s, Inches(0.8), y, Inches(12), Inches(0.5),
                 step, size=13, color=LIGHT_GRAY)

    add_text(s, Inches(0.8), Inches(6.3), Inches(12), Inches(0.4),
             "Expected insight: the DC utilization gap is largest at SMALL GH; the coverage gap is largest at LARGE GH.",
             size=13, italic=True, color=AMBER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Experiment 2 is where Q2 gets answered.  Students should "
              "discover that the answer is not 'coupled wins everywhere by "
              "the same amount' - it's 'coupled helps on different axes at "
              "different scales'.  That's a richer engineering answer.")


def slide_wed_homework(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "WEDNESDAY HOMEWORK", "Before Friday")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(4.5))
    tasks = [
        ("Run Experiment 1",         "Fill in your 4-column × 8-row table for Q1",
                                     "Work through the Decoupled sheet at 8 footprints."),
        ("Run Experiment 2",         "Compute the coupled-vs-decoupled gap",
                                     "Both sheets, same 8 footprints, note the gaps."),
        ("Draft findings",           "One paragraph per question",
                                     "Bring a rough draft Friday.  We'll refine live."),
        ("Extra credit",             "Try Streamlit app and the buffer toggle",
                                     "Does a 50k gal buffer change your Q1 answer meaningfully?"),
    ]
    for i, (verb, title, desc) in enumerate(tasks):
        y = Inches(2.1) + i * Inches(1.0)
        add_text(s, Inches(0.9), y, Inches(2.2), Inches(0.4),
                 verb.upper(), size=13, bold=True, color=ORANGE)
        add_text(s, Inches(3.2), y, Inches(9.5), Inches(0.4),
                 title, size=17, bold=True, color=WHITE)
        add_text(s, Inches(3.2), y + Inches(0.42), Inches(9.5), Inches(0.5),
                 desc, size=12, color=LIGHT_GRAY, italic=True)

    add_text(s, Inches(0.5), Inches(6.6), Inches(12.4), Inches(0.5),
             "On Friday: your findings, the SETS critique, and the memo assignment.",
             size=14, italic=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_WED)
    add_notes(s, "Reinforce: the experiments are the central deliverable.  "
              "Students who don't run them won't be able to follow Friday's "
              "discussion.  The draft findings paragraphs are a soft commitment "
              "- it's fine if students revise them.")


# =====================================================================
# FRIDAY
# =====================================================================

def slide_fri_share_out(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "SHARE-OUT", "What did you find?")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(5))
    add_text(s, Inches(0.8), Inches(2.0), Inches(12), Inches(0.4),
             "Round the room (5 min each, 2-3 volunteers per question)", size=11, color=ORANGE, bold=True)
    prompts = [
        ("Q1 · The ratio",           "At 1,000 kW DC, what GH footprint range "
                                     "felt 'matched'?  Where did peak-week coverage fall below 100%?"),
        ("Q2 · The topology gap",    "Where was coupling most valuable?  "
                                     "Where was it least valuable?  Why?"),
        ("Surprise",                 "What did you expect that turned out wrong?"),
        ("Confusion",                "What are you still unsure about?"),
    ]
    for i, (lbl, prompt) in enumerate(prompts):
        y = Inches(2.55) + i * Inches(0.95)
        add_circle_label(s, Inches(0.9), y, Inches(0.45), str(i+1))
        add_text(s, Inches(1.6), y, Inches(3.2), Inches(0.4),
                 lbl, size=15, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(4.8), y, Inches(7.9), Inches(0.9),
                 prompt, size=12, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Start Friday by hearing from students.  If nobody volunteers, "
              "cold-call three.  Goal: surface the answers they developed so "
              "the rest of the class builds on top of them.  Write key numbers "
              "on the board as students share.")


def slide_fri_q1_synthesis(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "Q1 SYNTHESIS · THE MATCHED RATIO", "Three regimes, not one number")

    regimes = [
        ("Small GH",      "DC is oversized",
         "Decoupled wastes most DC heat.  Coverage is 100% easily.",
         "High DC utilization gap between coupled and decoupled.",
         ORANGE),
        ("Matched GH",    "Both topologies look healthy",
         "Both coverage and utilization in a productive range.",
         "Small gaps between topologies.",
         GREEN),
        ("Large GH",      "DC is undersized",
         "Decoupled leaves the greenhouse short in winter.",
         "High coverage gap between coupled and decoupled.",
         AMBER),
    ]
    for i, (header, sub, line1, line2, rgb) in enumerate(regimes):
        y = Inches(2.0) + i * Inches(1.55)
        add_panel(s, Inches(0.5), y, Inches(12.4), Inches(1.4), border=rgb)
        add_text(s, Inches(0.8), y + Inches(0.1), Inches(2.3), Inches(0.4),
                 header.upper(), size=12, bold=True, color=rgb)
        add_text(s, Inches(0.8), y + Inches(0.45), Inches(4.5), Inches(0.5),
                 sub, size=20, bold=True, color=WHITE)
        add_text(s, Inches(5.5), y + Inches(0.2), Inches(7.2), Inches(0.45),
                 line1, size=12, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(5.5), y + Inches(0.75), Inches(7.2), Inches(0.45),
                 line2, size=12, color=LIGHT_GRAY, italic=True, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.5), Inches(6.9), Inches(12.4), Inches(0.4),
             "The matched regime is a RANGE, not a number.  Your Q1 answer is a range.",
             size=13, italic=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Synthesize what students just shared.  Three regimes: "
              "DC-oversized, matched, DC-undersized.  Reinforce that Q1's "
              "answer is a range ('between 30k and 75k ft² at 1 MW DC, for "
              "example') not a single number.  That's honest.")


def slide_fri_q2_synthesis(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "Q2 SYNTHESIS · WHERE COUPLING PAYS OFF", "On different axes at different scales")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(6.1), Inches(4.9))
    add_text(s, Inches(0.7), Inches(2.0), Inches(5.7), Inches(0.4),
             "At small greenhouse", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(0.7), Inches(2.4), Inches(5.7), Inches(1.0),
             "Coupling captures wasted heat.",
             size=22, bold=True, color=WHITE)
    add_multiline(s, Inches(0.7), Inches(3.5), Inches(5.7), Inches(2.8),
                  ["In decoupled mode, most of the DC's heat has no consumer.",
                   "In coupled mode, surplus flows to NIC Offices + Labs.",
                   "DC utilization gap: could be 80-90 percentage points.",
                   "",
                   "Teaching line: at small greenhouse, coupling is about the DC's productive use."],
                  size=13, color=LIGHT_GRAY, line_spacing=1.4)

    add_panel(s, Inches(6.8), Inches(1.8), Inches(6.1), Inches(4.9))
    add_text(s, Inches(7.0), Inches(2.0), Inches(5.7), Inches(0.4),
             "At large greenhouse", size=11, color=ORANGE, bold=True)
    add_text(s, Inches(7.0), Inches(2.4), Inches(5.7), Inches(1.0),
             "Coupling backfills unmet demand.",
             size=22, bold=True, color=WHITE)
    add_multiline(s, Inches(7.0), Inches(3.5), Inches(5.7), Inches(2.8),
                  ["In decoupled mode, greenhouse runs short in winter.",
                   "In coupled mode, wastewater-loop heat fills the gap.",
                   "GH coverage gap: could be 20-40 percentage points.",
                   "",
                   "Teaching line: at large greenhouse, coupling is about the greenhouse's reliable heating."],
                  size=13, color=LIGHT_GRAY, line_spacing=1.4)

    add_text(s, Inches(0.5), Inches(6.9), Inches(12.4), Inches(0.4),
             "Coupled wins everywhere — but WHY it wins changes as the system scales.",
             size=13, italic=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "This is the richest Q2 finding.  Students who framed Q2 as "
              "'which one wins?' get a simple answer (coupled).  Students who "
              "frame it as 'what does coupling buy us at different scales?' "
              "get a much more useful answer.  Push them toward the second "
              "framing for the memo.")


def slide_fri_dc_direct_share(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "THE DC DIRECT SHARE", "The honest regenerative story")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(4.9))
    add_text(s, Inches(0.8), Inches(2.0), Inches(12), Inches(0.4),
             "In coupled mode, the greenhouse is fully served — but who provides the heat?", size=11, color=ORANGE, bold=True)

    add_multiline(s, Inches(0.8), Inches(2.45), Inches(12), Inches(4.5),
                  [("At small greenhouse", {"bold": True, "size": 15, "color": WHITE}),
                   ("DC direct share → 100%.  The DC is the primary heat source.  The regenerative story is strongest here.", {"size": 13, "color": LIGHT_GRAY}),
                   ("", {}),
                   ("At matched greenhouse", {"bold": True, "size": 15, "color": WHITE}),
                   ("DC direct share → ~75-90%.  The DC dominates but the wastewater loop contributes during cold snaps.", {"size": 13, "color": LIGHT_GRAY}),
                   ("", {}),
                   ("At large greenhouse", {"bold": True, "size": 15, "color": WHITE}),
                   ("DC direct share → 50% or less.  Most greenhouse heat comes from wastewater, which CRES was doing anyway.  The DC is one consumer among many.", {"size": 13, "color": LIGHT_GRAY}),
                   ("", {}),
                   ("The regenerative narrative shrinks as the greenhouse grows, even when coverage stays at 100%.", {"italic": True, "color": AMBER, "size": 13}),
                   ],
                  size=13, color=LIGHT_GRAY, line_spacing=1.3)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "This is the key insight for students going into the memo.  "
              "Their instinct will be to write 'we showed the DC heats the "
              "greenhouse'.  Push back: at Phase II scale, the DC only "
              "provides part of GH heat.  The wastewater loop (which was "
              "always there, serving NIC) becomes the dominant source for a "
              "large GH.  Honest regenerative story is smaller than it looks.")


def slide_fri_simplifications(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "NAMED SIMPLIFICATIONS", "What the model deliberately leaves out")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(5))
    simps = [
        ("Envelope-only heat loss",
         "No infiltration, latent transpiration, solar gain, internal gains.  Net ±5% (Mili consult 002)."),
        ("Nameplate IT load",
         "Real colos average 60-70% of nameplate.  Treat 1-3 MW matched range as nameplate heuristic."),
        ("No buffer",
         "This workbook has no thermal storage.  See Streamlit app for the buffer toggle."),
        ("Square aspect ratio",
         "Real ranges are 3:1 to 5:1 rectangles, carrying 5-15% more SA per ft²."),
        ("CRES as infinite reservoir",
         "Works at our DC scale (1-12 MW) because CRES has 24 MW spare.  Would fail at hyperscale."),
        ("Monthly timestep + analytical peak week",
         "No sub-daily dispatch modeling.  Buffer dynamics if added would need daily resolution."),
    ]
    for i, (h, d) in enumerate(simps):
        y = Inches(2.1) + i * Inches(0.75)
        add_circle_label(s, Inches(0.8), y + Inches(0.07), Inches(0.32), str(i+1))
        add_text(s, Inches(1.3), y, Inches(4.0), Inches(0.35),
                 h, size=14, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(5.3), y, Inches(7.5), Inches(0.5),
                 d, size=11, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Every one of these simplifications is defensible for a "
              "teaching-scale model.  None of them invalidates the answers "
              "students found.  But when they write the memo, they should "
              "name at least four of these and say which direction the "
              "simplification pushes the answer.")


def slide_fri_cannot_say(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "WHAT THIS MODEL CANNOT TELL YOU", "Intellectual honesty is a feature")

    cats = [
        ("Economics",       "No dollars.  No capex, no opex, no payback.  "
                            "The 1-3 MW matched range does not tell you what a partner DC operator would charge.",  BLUE),
        ("Carbon",          "No emissions accounting.  Scope 1/2/3 unmodeled.  "
                            "You cannot infer climate impact from this model.",  GREEN),
        ("Institutional dynamics",
                            "No modeling of partner relationships, contract structures, "
                            "or the multi-party coordination load CRES actually carries.",  AMBER),
        ("Policy and regulation",
                            "No carbon prices, no incentives, no rate designs, no thermal discharge permits.",  RED),
    ]
    for i, (h, d, rgb) in enumerate(cats):
        y = Inches(2.0) + i * Inches(1.15)
        add_panel(s, Inches(0.5), y, Inches(12.4), Inches(1.0))
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), y, Inches(0.15), Inches(1.0))
        strip.fill.solid(); strip.fill.fore_color.rgb = rgb; strip.line.fill.background()
        add_text(s, Inches(0.85), y + Inches(0.1), Inches(3.5), Inches(0.4),
                 h.upper(), size=13, bold=True, color=rgb)
        add_text(s, Inches(0.85), y + Inches(0.5), Inches(12), Inches(0.5),
                 d, size=13, color=LIGHT_GRAY)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Four categories of questions the model doesn't touch.  "
              "Students should pick two or three for their memo and say "
              "'we cannot answer X; we would need Y'.  That's the framing "
              "Mark wants them to internalize.")


def slide_fri_sets_scale(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "SETS LENS · SCALE MISMATCH", "Temporal, spatial, institutional")

    mismatches = [
        ("Temporal", "DC continuous vs GH winter-peaked",
         "The entire reason peak-week coverage differs from annual energy balance.  "
         "A buffer smooths hours.  Seasonal storage would smooth months — but costs $50M."),
        ("Spatial", "Heat quality degrades with distance",
         "Short pipes, co-location matter.  NIC already has GIC adjacent to CRES.  "
         "Adding a DC requires similar adjacency."),
        ("Institutional", "DC operator ≠ greenhouse operator ≠ CRES utility",
         "Three parties, three budgets, three planning horizons.  The model ignores the "
         "coordination cost that makes or breaks the project."),
    ]
    for i, (name, title_text, desc) in enumerate(mismatches):
        y = Inches(2.0) + i * Inches(1.45)
        add_panel(s, Inches(0.5), y, Inches(12.4), Inches(1.3))
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), y, Inches(0.15), Inches(1.3))
        strip.fill.solid(); strip.fill.fore_color.rgb = ORANGE; strip.line.fill.background()
        add_text(s, Inches(0.85), y + Inches(0.15), Inches(2.5), Inches(0.5),
                 name.upper(), size=13, bold=True, color=ORANGE)
        add_text(s, Inches(3.5), y + Inches(0.1), Inches(9.2), Inches(0.45),
                 title_text, size=17, bold=True, color=WHITE)
        add_text(s, Inches(3.5), y + Inches(0.55), Inches(9.2), Inches(0.75),
                 desc, size=12, color=LIGHT_GRAY)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Scale mismatch is the dominant SETS lens for this project, "
              "per the wiki synthesis note.  Students should recognize that "
              "the factor-of-4 between annual and peak-week IS a scale "
              "mismatch made concrete.  Same for spatial (co-location) and "
              "institutional (3+ parties).")


def slide_fri_sets_multifunc(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "SETS LENS · MULTI-FUNCTIONALITY", "Heat, food, research, education")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(5))
    add_text(s, Inches(0.8), Inches(2.0), Inches(12), Inches(0.4),
             "A single greenhouse is asked to do four things at once.",
             size=17, bold=True, color=WHITE)

    functions = [
        ("Absorb waste heat",           "Regenerative-AI narrative",  ORANGE),
        ("Produce food",                 "Land-grant mission, food security",  GREEN),
        ("Generate research data",      "Academic deliverables for faculty",  BLUE),
        ("Serve as a teaching site",    "Classes, outreach, tours",   AMBER),
    ]
    for i, (func, stakeholder, rgb) in enumerate(functions):
        y = Inches(2.8) + i * Inches(0.85)
        add_circle_label(s, Inches(0.9), y + Inches(0.1), Inches(0.4), str(i+1), rgb=rgb)
        add_text(s, Inches(1.5), y, Inches(4.8), Inches(0.4),
                 func, size=16, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(6.4), y, Inches(6.3), Inches(0.4),
                 stakeholder, size=13, color=LIGHT_GRAY, italic=True, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.8), Inches(6.5), Inches(12), Inches(0.5),
             "The four functions trade off. Example: premium microgreens close the payback, but conflict with the food-security framing.",
             size=13, italic=True, color=AMBER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Multi-functionality is the second SETS lens that matters for "
              "this project.  The greenhouse can't be optimized on one axis "
              "without hurting another.  This connects to the wiki tension "
              "note about microgreens vs food-systems framing.  Leave it "
              "open-ended for discussion.")


def slide_fri_phase_ii(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "PHASE II IMPLICATIONS", "From teaching model to real-world decision")

    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(5.0))

    findings = [
        ("What we DID establish",
         "A dedicated-tenant DC at 1-3 MW nameplate is the matched range for a "
         "50k ft² greenhouse without seasonal storage.  Coupling to CRES wins "
         "on every metric.  Peak-week is the honest cold-season metric.",
         GREEN),
        ("What we still NEED",
         "HCC's actual utilization curve.  Partner-DC cooling architecture.  "
         "ATES aquifer consult.  Economic model with $/tCO₂ trajectory.  "
         "Real greenhouse construction cost.  Crop choice + business model.",
         AMBER),
        ("What we cannot YET say",
         "Whether Phase II is economically viable.  What DC partner to recruit.  "
         "Whether microgreens or leafy greens are the right crop.  These all "
         "require model extensions and/or partner conversations.",
         RED),
    ]
    for i, (h, d, rgb) in enumerate(findings):
        y = Inches(2.0) + i * Inches(1.55)
        add_panel(s, Inches(0.7), y, Inches(12.0), Inches(1.4))
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), y, Inches(0.15), Inches(1.4))
        strip.fill.solid(); strip.fill.fore_color.rgb = rgb; strip.line.fill.background()
        add_text(s, Inches(1.0), y + Inches(0.15), Inches(11.5), Inches(0.45),
                 h, size=14, bold=True, color=rgb)
        add_text(s, Inches(1.0), y + Inches(0.6), Inches(11.5), Inches(0.8),
                 d, size=12, color=LIGHT_GRAY, line_spacing=1.3)

    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Frame this as three tiers: the engineering answer we have; "
              "the data we still need; and the questions we still cannot "
              "touch.  Students should understand that they participated in "
              "a real research problem, not a textbook exercise.")


def slide_fri_memo(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "YOUR MEMO · WHAT TO SUBMIT", "4-6 pages, due Friday next week")

    sections = [
        ("1. Introduction",           "State the two questions.  Describe the NIC system.  Name the fixed parameters.  Say this is a teaching model."),
        ("2. Q1 analysis",             "Your Experiment 1 curves.  Regime-transition footprints.  Matched-ratio recommendation (a range, not a number)."),
        ("3. Q2 analysis",             "Your Experiment 2 gap data.  Where coupling pays off most.  The DC direct share insight."),
        ("4. Limitations",             "At least 4 named simplifications.  For each, which direction it would move your answer if removed."),
        ("5. What you cannot say",     "Pick 2-3 items this model does not answer.  Note what would be needed to address them."),
    ]
    for i, (title_text, desc) in enumerate(sections):
        y = Inches(1.9) + i * Inches(0.95)
        add_panel(s, Inches(0.5), y, Inches(12.4), Inches(0.82))
        strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), y, Inches(0.08), Inches(0.82))
        strip.fill.solid(); strip.fill.fore_color.rgb = ORANGE; strip.line.fill.background()
        add_text(s, Inches(0.8), y + Inches(0.1), Inches(3), Inches(0.4),
                 title_text, size=14, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, Inches(4.0), y + Inches(0.1), Inches(8.8), Inches(0.65),
                 desc, size=11, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.5), Inches(6.9), Inches(12.4), Inches(0.4),
             "Grading: clarity of argument, defensibility of numbers, honesty about limitations.",
             size=13, italic=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Hand out the memo rubric.  Five sections, 4-6 pages.  "
              "Emphasize: the memo is graded on the quality of the argument "
              "and honesty about limitations, not on getting the 'right' "
              "numerical answer.")


def slide_fri_closing(num):
    s = add_slide(); fill_background(s); add_accent_bar(s)
    add_header(s, "WHAT WE LEARNED THIS WEEK", "From novices to informed skeptics")

    learnings = [
        "A data center is a continuous heat factory.  Its waste heat is a resource, not a problem.",
        "Greenhouses lose heat faster than buildings.  Envelope, U-value, and HDD set the demand.",
        "District energy systems exist to share thermal infrastructure.  CRES is our example.",
        "Coupled wins on every metric — but its REGENERATIVE STORY shrinks as greenhouses grow.",
        "The gap between annual energy balance and peak-week coverage is a factor of roughly four.",
        "Engineering answers are ranges and curves, not single numbers.  Honesty is a virtue.",
    ]
    add_panel(s, Inches(0.5), Inches(1.8), Inches(12.4), Inches(4.8))
    for i, line in enumerate(learnings):
        y = Inches(2.1) + i * Inches(0.75)
        add_circle_label(s, Inches(0.8), y + Inches(0.05), Inches(0.38), str(i+1), rgb=ORANGE)
        add_text(s, Inches(1.4), y, Inches(11.2), Inches(0.55),
                 line, size=14, color=LIGHT_GRAY, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, Inches(0.5), Inches(6.85), Inches(12.4), Inches(0.4),
             "Questions?  Office hours Monday.  Memo due Friday.  Good work this week.",
             size=14, italic=True, color=AMBER, align=PP_ALIGN.CENTER)
    add_slide_footer(s, num, TOTAL_SLIDES, SECTION_FRI)
    add_notes(s, "Closing thought.  The six bullets are the week's take-aways.  "
              "Thank the students.  Remind them the memo is graded on honest "
              "argument, not on getting numbers right.")


# =====================================================================
# BUILD ORDER
# =====================================================================

# Part 0
slide_title()                                   # 1
slide_week_at_a_glance(2)                       # 2

# Monday
slide_day_divider(3, "MONDAY", "Introduction", SECTION_MON)                # 3
slide_mon_puzzle(4)                             # 4
slide_mon_place(5)                              # 5
slide_mon_first_law(6)                          # 6
slide_mon_pue(7)                                # 7
slide_mon_erf(8)                                # 8
slide_mon_worked_example(9)                     # 9
slide_mon_envelope(10)                          # 10
slide_mon_uvalue(11)                            # 11
slide_mon_hdd(12)                               # 12
slide_mon_peak_vs_annual_teaser(13)             # 13
slide_mon_questions(14)                         # 14
slide_mon_artifacts(15)                         # 15
slide_mon_homework(16)                          # 16

# Wednesday
slide_day_divider(17, "WEDNESDAY", "Details", SECTION_WED)                 # 17
slide_wed_district_energy(18)                   # 18
slide_wed_cres(19)                              # 19
slide_wed_heat_exchangers(20)                   # 20
slide_wed_topology_coupled(21)                  # 21
slide_wed_topology_decoupled(22)                # 22
slide_wed_comparison(23)                        # 23
slide_wed_peak_annual_details(24)               # 24
slide_wed_workbook_demo(25)                     # 25
slide_wed_metric_cards(26)                      # 26
slide_wed_experiment1(27)                       # 27
slide_wed_experiment2(28)                       # 28
slide_wed_homework(29)                          # 29

# Friday
slide_day_divider(30, "FRIDAY", "Summary", SECTION_FRI)                    # 30
slide_fri_share_out(31)                         # 31
slide_fri_q1_synthesis(32)                      # 32
slide_fri_q2_synthesis(33)                      # 33
slide_fri_dc_direct_share(34)                   # 34
slide_fri_simplifications(35)                   # 35
slide_fri_cannot_say(36)                        # 36
slide_fri_sets_scale(37)                        # 37
slide_fri_sets_multifunc(38)                    # 38
slide_fri_phase_ii(39)                          # 39
slide_fri_memo(40)                              # 40
slide_fri_closing(41)                           # 41

# Save
out = "regen_ai_lecture_week.pptx"
prs.save(out)
print(f"Wrote {out}")
print(f"Slides: {len(prs.slides)}")
