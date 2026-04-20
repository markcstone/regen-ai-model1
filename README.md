# Regenerative AI at Nebraska Innovation Campus · Teaching Dashboard

An interactive Streamlit app for exploring data-center-to-greenhouse thermal coupling at Nebraska Innovation Campus. Built for the Spring 2026 undergraduate systems-dynamics course at the University of Nebraska-Lincoln.

**Live app:** *(add your Streamlit Community Cloud URL after deployment)*

## What the app does

Lets a user explore how the feasibility of coupling a data center with a production greenhouse at NIC depends on three design choices: the greenhouse footprint, the data-center size and cooling topology, and whether or not a thermal buffer is present. The app answers two questions:

1. **What DC-to-greenhouse size ratio supports the greenhouse through the cold season?**
2. **From an energy perspective, is a system coupled with NIC's existing CRES infrastructure better than a decoupled, standalone system?**

Users change parameters in the sidebar and see live-updating headline metrics, a peak-week coverage curve, a monthly energy-balance bar chart, and a buffer-state plot.

## Run locally

```bash
pip install -r requirements.txt
streamlit run regen_ai_app.py
```

Streamlit opens the app in your browser at `http://localhost:8501`.

## Repository contents

| File | Purpose |
|------|---------|
| `regen_ai_app.py` | Streamlit entry point (the UI) |
| `regen_ai_model.py` | Calculation module imported by the app |
| `requirements.txt` | Runtime dependencies for deployment |
| `.streamlit/config.toml` | Dark theme configuration |
| `regen_ai_calculations.py` | Step A · deck reproduction (pedagogical artifact) |
| `regen_ai_step_a2.py` | Step A2 · variable footprint, annual energy balance |
| `regen_ai_step_b.py` | Step B · monthly timestep and peak-week coverage |
| `regen_ai_step_b2.py` | Step B2 · variable DC IT load |
| `regen_ai_step_c.py` | Step C · coupled vs decoupled dispatch |
| `regen_ai_step_d.py` | Step D · 50,000-gallon buffer toggle |
| `student_study_guide.md` | 9-module student handout |

The six step scripts are progressively more complex standalone models. They are not required for the app to run; they document how the model was built one concept at a time. Reading them in order (A → A2 → B → B2 → C → D) walks through the same pedagogy the app exposes interactively.

## Teaching simplifications

The app is an intentionally teaching-grade model. Named simplifications include envelope-only greenhouse heat loss (no infiltration, latent, solar, or internal gains), nameplate IT load held at 100 percent utilization, CRES treated as an effectively infinite reservoir in coupled mode, and square A-frame greenhouse geometry. Full list in the "Teaching notes" tab of the app, and in `student_study_guide.md`.

The model has been reviewed for teaching defensibility by Mili (engineering-review agent) in two consults on 2026-04-19. Both consults cleared the model at teaching grade with specific named envelopes.

## Credit and contact

Mark Stone · University of Nebraska-Lincoln · Department of Biological Systems Engineering
`markstone@nebraska.edu`

Project co-developers: Amlan Balabantaray, Santosh Pitla.

## License

Released for educational use. Specific license terms to be determined; contact Mark Stone for reuse beyond classroom settings.
