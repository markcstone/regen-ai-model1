# Regenerative AI at Nebraska Innovation Campus
## Student Study Guide · Spring 2026

Prepared for: UNL Systems Dynamics undergraduates · Mark Stone, instructor
Companion workbook: `regen_ai_student_workbook.xlsx`
Draft: 2026-04-19

---

## How to use this guide

This guide takes you from knowing nothing specific about energy systems to running your own experiments in the Excel workbook and defending your answers to two project questions. It is organized into nine modules. Work through them in order. Each module has learning objectives at the start, a short explanation, a "Check your understanding" box with two or three questions, and an "Apply to the workbook" box that connects the concept to specific cells or scenarios.

Plan on four to six hours of study time across the week you spend with this material. The modules build on each other; skipping the early ones will make the later ones harder than they need to be.

When you finish the guide, you will be able to answer two questions with confidence and with specific numerical evidence:

**Question 1.** What data-center-to-greenhouse size ratio supports the greenhouse through the cold season?

**Question 2.** From an energy perspective, is it better to have a system that is *coupled* with NIC's existing infrastructure or *decoupled* (stand-alone)?

The workbook gives you the numbers. This guide gives you the physics and the vocabulary you need to interpret those numbers honestly.

---

## Module 1 · Energy basics

### Learning objectives

- Explain what energy is in one sentence.
- Distinguish *power* (a rate) from *energy* (an amount).
- Convert fluently between kilowatt-hours (kWh) and British Thermal Units (BTU).
- State the First Law of Thermodynamics and apply it to a data center.

### The First Law in plain English

Energy is conserved. You cannot create or destroy it. You can only move it around, concentrate it, dilute it, or change its form from one kind to another. When electricity enters a device and the device does its job, nearly all of that electrical energy eventually comes out as heat. Computers run programs and produce heat. Lights illuminate rooms and produce heat. Even a refrigerator cooling your lunch is *moving* heat from inside to outside, not destroying any.

This is the conceptual anchor for everything that follows. A data center is, from a First Law perspective, a heat factory. The compute work it does is an almost free byproduct of converting electrical energy into waste heat. You feed in 500 kilowatts of electricity, you get out 500 kilowatts of heat, roughly continuously, all year. The challenge is whether any of that heat can be *used* for something productive before it disappears into the environment.

### Power versus energy

These two words get confused constantly. Power is a *rate* — how fast energy is flowing. Energy is an *amount* — how much has flowed over some period of time. A 100-watt lightbulb is a power rating; running it for one hour consumes 100 watt-hours of energy (Wh). Running it for ten hours consumes 1 kilowatt-hour (kWh).

In this project, we use both. The data center has a continuous *power* rating (for example, 1 MW of IT load, sustained year-round). The greenhouse has an *energy* demand (kWh per month, kWh per year). You multiply power by time to get energy: a 1 MW data center running for 8,760 hours per year produces 8,760,000 kWh (or 8,760 MWh) of heat per year.

### Units conversion

The HVAC world uses BTU (British Thermal Units) more often than kWh. They are just two names for the same physical quantity.

$$1 \text{ kWh} = 3,412 \text{ BTU}$$

Memorize that number or keep it handy. Everywhere we talk about heat in the Excel workbook, if the units say BTU, you can divide by 3,412 to convert to kWh, or vice versa.

### Check your understanding

1. A 750 kW data center runs continuously for one year. How many kWh of electricity does it consume? How many BTU? (Answer: 6,570,000 kWh; 22.4 billion BTU)
2. Which is bigger: a 10 kW heater running for 2 hours, or a 2 kW heater running for 10 hours? (Answer: same — both 20 kWh)
3. Your friend says "we generated 5 megawatts of electricity yesterday." What's wrong with that sentence? (Answer: megawatts is power, not an amount. You *generate* at a rate. To say how much was generated, you need megawatt-hours — that is, a time interval.)

### Apply to the workbook

Open the Coupled sheet. Row 35 (`DC facility power (kW)`) is a *power* value. Row 37 (`DC annual recoverable heat (kWh/yr)`) is an *energy* value. Verify by inspection that one is computed by multiplying the other by 8,760 hours and by the ERF factor. Row 38 (`DC peak-week supply (kWh/week)`) is the same *power* multiplied by 168 hours (one week). All three cells are talking about the same physical data center, just at different time scales.

---

## Module 2 · How buildings lose heat

### Learning objectives

- Describe a building envelope and why it matters for heating.
- State the envelope heat-loss equation: Q = U × SA × ΔT.
- Interpret a U-value and explain why lower is better.
- Explain why greenhouses are uniquely bad at retaining heat.

### The envelope

Every heated structure, from your house to a greenhouse, has a boundary that separates the warm inside from the cold outside. That boundary is called the envelope. It is made of whatever materials wrap the building: walls, roof, floor, windows, doors. Each square foot of envelope leaks heat at a rate that depends on two things: the temperature difference between inside and outside, and a material property called the U-value.

### The equation

The steady-state heat loss through an envelope is the product of three numbers:

$$Q = U \times SA \times \Delta T$$

where:

- **Q** is the rate of heat loss (BTU per hour, or kWh per hour)
- **U** is the overall heat-transfer coefficient of the envelope material, measured in BTU/(ft²·°F·hr)
- **SA** is the total surface area of the envelope in ft²
- **ΔT** is the temperature difference between inside and outside in °F

The interpretation is straightforward. Every square foot of envelope leaks U BTU per hour for each degree of temperature difference. A bigger envelope leaks more. A colder day (larger ΔT) leaks more. A worse material (higher U) leaks more. That's the whole equation.

### U-values by cover material

For our greenhouse, the U-value depends on what the walls and roof are made of. Three reference values from the Purdue Extension article:

| Cover material | U-value (BTU/ft²/°F/hr) |
|----------------|--------------------------|
| Single polyethylene (one layer of plastic film) | 1.2 |
| Double polyethylene (two layers, inflated) | 0.7 |
| Double polycarbonate (rigid twin-wall panel) | 0.55 |

Notice that doubling the plastic film cuts the U-value almost in half. Switching from single film to rigid double polycarbonate cuts it by more than half. The Excel workbook uses U = 0.7 (double polyethylene), a realistic teaching default.

### Why greenhouses are uniquely bad at holding heat

Three reasons greenhouses lose heat much faster than, say, a house of the same floor area.

First, greenhouses are made of thin, transparent material specifically to let sunlight in. The same thinness that admits light also lets heat out. You can't insulate a greenhouse wall heavily without turning off the sun.

Second, the envelope-to-floor ratio is higher than for a typical building. A 100 × 100 ft A-frame greenhouse has roughly 1.5 times as much envelope surface as floor area, because the roof is pitched and there are two end-walls. A typical office building has closer to 1.2 or 1.3.

Third, indoor setpoints for most crops are around 65 °F, which is only slightly warmer than office setpoints, but greenhouses run 24/7 and often in colder climates. The temperature difference ΔT adds up across 8,760 hours per year.

### Check your understanding

1. A 100 × 100 ft A-frame greenhouse with double-polyethylene cover has a surface area of 14,550 ft². On a day when the outside temperature is 25 °F and inside is held at 65 °F, what's the hourly heat loss in BTU? In kW? (Answer: Q = 0.7 × 14,550 × 40 = 407,400 BTU/hr; divide by 3,412 to get 119 kW.)
2. If you doubled the footprint to 200 × 200 ft with the same geometry, would the surface area also double? (Answer: no — it would roughly quadruple, because you scaled both length and width. Try the workbook.)
3. Would swapping double polyethylene for double polycarbonate (U 0.7 → 0.55) cut heating demand by the same fraction as the U-value ratio? (Answer: yes, roughly 21% reduction. The equation is linear in U.)

### Apply to the workbook

The envelope equation lives at the core of the workbook. Row 33 on both sheets computes the surface area from your chosen footprint using the A-frame geometry. The monthly GH demand column (column C, rows 42-53) applies Q = U × SA × HDD × 24 / 3412 to compute monthly heat loss in kWh. When you change the greenhouse footprint in cell D5, watch row 33 recompute (surface area grows non-linearly with footprint) and the monthly demand column respond.

---

## Module 3 · Climate and heating demand

### Learning objectives

- Define Heating Degree Days (HDD) and explain the 65 °F base temperature.
- Distinguish annual HDD from monthly HDD.
- Contrast annual-average demand with peak-design-day demand.
- Read the monthly HDD table for Lincoln, Nebraska.

### Heating Degree Days in one paragraph

HDD is a way of compressing a year of weather into a single number that represents how much heating you need. For each day, you take the average outside temperature and subtract it from a base temperature (usually 65 °F). If the result is positive — meaning the outside was colder than 65 °F — you record that number as the HDD for that day. If the outside is warmer than 65 °F, the day contributes zero HDD. Summing across all 365 days gives the annual HDD.

Lincoln, Nebraska's annual HDD is about **6,281** (1991-2020 normal from NOAA). That's a large number, reflecting a continental-interior climate with cold winters. For context: Boston is about 5,600; Minneapolis is about 7,700; Houston is about 1,400; Miami is close to zero. Lincoln sits right where you'd expect based on latitude and continentality.

### Monthly HDD distribution

Not all months contribute equally. Winter concentrates the demand. Here is the Lincoln monthly HDD distribution used in the workbook:

| Month | HDD | Share of annual |
|-------|-----|-----------------|
| Jan   | 1,349 | 21.5% |
| Feb   | 1,067 | 17.0% |
| Mar   |   780 | 12.4% |
| Apr   |   401 |  6.4% |
| May   |   145 |  2.3% |
| Jun   |    22 |  0.4% |
| Jul   |     1 |  0.0% |
| Aug   |    10 |  0.2% |
| Sep   |    96 |  1.5% |
| Oct   |   366 |  5.8% |
| Nov   |   810 |  12.9% |
| Dec   | 1,225 |  19.5% |

December, January, and February together account for **58%** of annual heating demand. July is essentially zero. This lopsided distribution is the entire reason the "annual energy balance" question is different from the "cold-season coverage" question.

### Annual energy balance versus peak coverage

There are two fundamentally different ways to ask whether a data center can "heat" a greenhouse.

**Annual energy balance** asks: over a whole year, does the data center produce at least as much heat as the greenhouse demands? If yes, in some averaged sense the system can be called "self-sufficient" on heat. This is the simpler question and the one the original teaching deck answered.

**Peak-week coverage** asks: during the coldest continuous week of the year, can the data center meet the greenhouse's peak demand rate? The answer to this question determines whether the greenhouse will actually be warm during a cold snap, or whether it will need a backup heat source.

The answers to these two questions are different by a factor of roughly four. A data center that breaks even on annual energy is not enough to peak-cover the greenhouse on a design day. The workbook gives you both metrics side by side; pay attention to which one you're looking at.

### Design day

For peak coverage, we use a specific engineering convention. Lincoln's winter design-day outdoor temperature is 0 °F (a conservative approximation; the ASHRAE 99% design day is closer to -4 °F but 0 °F is easier for mental math). Peak-week demand assumes the outside stays at 0 °F for 168 continuous hours. That is a conservative envelope — real cold weeks have some milder hours — but it gives a clean number for sizing.

### Check your understanding

1. What fraction of annual HDD in Lincoln occurs in the months December, January, and February? Why is this concentration important for system sizing? (Answer: 58%. It means a DC sized for annual balance will be undersupplying during those months and oversupplying during the summer.)
2. At an indoor setpoint of 65 °F and a design-day outdoor of 0 °F, what is ΔT? (Answer: 65 °F.)
3. Would HDD be a useful climate measure for a greenhouse in Miami? (Answer: not really. Miami has very few days where outdoor temperature drops below 65 °F. The greenhouse there would rarely need heating and might need cooling instead — a cooling-degree-day metric.)

### Apply to the workbook

On either scenario sheet, look at rows 42-53. Column B holds the monthly HDD values from the table above. Column C computes monthly greenhouse demand from the Q = U × SA × HDD × 24 / 3412 formula. Notice how January's demand dwarfs July's. Row 39 (`GH peak-week demand (kWh/week)`) computes peak demand using the design-day 0 °F formula instead of HDD. Compare it to January's monthly number divided by ~4.4 weeks — peak week is higher than the January weekly average by a factor of about 1.5, because even within January, some days are colder than others.

---

## Module 4 · Data centers as heat factories

### Learning objectives

- Name the two main efficiency metrics used for data centers.
- Explain why a PUE of 1.5 means 50 percent overhead, not 150 percent.
- Distinguish recoverable waste heat from total waste heat.
- Interpret the "liquid-cooled versus air-cooled" distinction.

### What a data center is

A data center is a purpose-built facility full of computers. The computers (called *IT equipment*) run 24/7 doing work — processing data, serving web traffic, training models, whatever. Supporting the computers are cooling systems, uninterruptible power supplies, networking gear, lighting, and so on. Everything that consumes electricity is generating heat, because of the First Law (Module 1).

At UNL, the closest example is the **Holland Computing Center** (HCC) on the main campus. HCC has roughly 500 kW of IT load. That's our teaching baseline. For a commercial reference, the **Scott Data Center** in Omaha is a 20 MW Tier III facility with about 12 MW of IT capacity on its compute floor. The workbook lets you set the IT load anywhere from small-campus (500 kW) up to commercial-regional (12 MW).

### PUE: Power Usage Effectiveness

PUE is the ratio of total facility power to IT-equipment power. It tells you how much *overhead* the facility has on top of the actual compute work.

$$\text{PUE} = \frac{\text{Total facility power}}{\text{IT equipment power}}$$

A PUE of 1.5 means for every 1 watt of compute, you consume another 0.5 watts on cooling, lighting, UPS losses, and so on. Total facility draw is 1.5 watts.

Typical values:
- **Hyperscale data centers** (Meta, Google, Microsoft): PUE 1.1 to 1.2
- **Enterprise Tier III colocation** (Scott Data, FNTS): PUE 1.3 to 1.5
- **Academic HPC** (HCC, older university HPCs): PUE 1.5 to 1.8

The workbook is locked at PUE 1.40 (enterprise colo) for the teaching exercise. That's a realistic middle ground.

### ERF: Energy Reuse Factor

ERF is the fraction of total facility energy that can be captured as useful heat for reuse outside the data center.

$$\text{ERF} = \frac{\text{Heat recovered for external use}}{\text{Total facility energy}}$$

ERF depends heavily on the data center's cooling architecture. A facility that cools its servers with liquid running directly across the chips (direct-to-chip, or DTC) produces high-quality hot water at 40-50 °C, which is easy to reuse. A facility that cools with air blown through racks produces diffuse warm air at 25-35 °C, which is much harder to reuse.

In this workbook we fix the cooling topology at **liquid-cooled direct-to-chip (ERF 0.75)** — the ambitious case for a modern data center designed with heat reuse in mind. Real facilities not designed for heat reuse might land at ERF 0.2 to 0.5.

### The chain from IT load to recoverable heat

Put PUE and ERF together to get the useful heat available:

$$Q_{\text{recoverable, kWh/yr}} = \text{IT load (kW)} \times \text{PUE} \times \text{ERF} \times 8,760 \text{ hr/yr}$$

For the workbook's 1 MW default at PUE 1.40 and ERF 0.75:

$$Q = 1000 \times 1.40 \times 0.75 \times 8,760 = 9{,}198{,}000 \text{ kWh/yr}$$

That's roughly 9.2 gigawatt-hours of recoverable heat per year, from one 1-MW data center. A big number. The question is whether the greenhouse — or anything else on the thermal loop — can actually use it.

### Check your understanding

1. If the data center's IT load doubles, does recoverable heat double? (Answer: yes, linear in IT load at fixed PUE and ERF.)
2. The deck says a 500 kW DC produces 5.09 GWh/yr of recoverable heat at ERF 0.775. If you switch to ERF 0.3 (a more realistic HCC-as-is value), how much heat is recoverable? (Answer: 5.09 × 0.3 / 0.775 = 1.97 GWh/yr. Substantial drop.)
3. Why is a data center a better heat-reuse partner than, say, a warehouse that also consumes a lot of electricity? (Answer: the DC produces heat continuously and predictably; a warehouse's heat output is much smaller and much more variable.)

### Apply to the workbook

Row 35 computes facility power (IT load × PUE = 1.4 MW at the default 1 MW IT). Row 36 is the continuous recoverable rate in kW (facility × ERF = 1,050 kW continuous). Row 37 is the annual total (rate × 8,760 hours). Row 38 is one peak week (rate × 168 hours). Change the DC IT load in cell D6 and verify that all four values scale linearly with your input.

---

## Module 5 · District energy systems

### Learning objectives

- Define a district energy system.
- Describe how thermal loops work and why they exist.
- Understand what a heat exchanger (HX) is and why we need them.
- Identify CRES as NIC's existing district energy infrastructure.

### What a district energy system is

A *district energy system* is shared thermal infrastructure that serves multiple buildings or facilities from a central source. Instead of each building having its own boiler and chiller, a district system pipes hot water (for heating) and/or chilled water (for cooling) through a loop, and individual buildings tap the loop where they sit. The district can be a campus, a neighborhood, or even an entire downtown. Stockholm's district heating system serves most of the city; Cornell University has a campus-scale one; Nebraska Innovation Campus has one too — **CRES**.

The basic pieces of any district energy system:

- **A central plant** that generates or sources the heat (or cooling). At CRES, this is a heat exchanger facility tapping the Theresa Street wastewater treatment plant's effluent, which runs warm year-round.
- **A distribution network** of insulated pipes that carry water to and from each consumer.
- **Consumer interfaces** at each building — usually a heat exchanger and pumps that move heat into the building's internal hydronic system.

Think of it like a water utility, but for thermal energy instead of drinking water. You don't have a well in every backyard; everyone shares the same water main. District energy is the same idea for heat.

### Why district energy exists

Four reasons district systems are used.

**Economies of scale.** A single large heat source is more efficient and cheaper than many small ones. One central boiler (or heat pump, or wastewater HX) beats fifty building-scale boilers.

**Access to unusual heat sources.** The waste heat in sewage (CRES), geothermal wells, industrial waste heat from a nearby factory, or data center waste heat — none of these are available to a single building, but a district loop can capture and distribute them.

**Resilience.** A district network can reroute around a single failure. One building's boiler breaking doesn't shut down the campus.

**Environmental efficiency.** A district system can easily add seasonal storage, renewable integration, and other features that would be uneconomic at building scale.

### Thermal loops

A thermal loop is just a closed circuit of pipes circulating water. In district heating, hot water flows from the central plant to each consumer through a *supply* pipe; cooled water returns through a *return* pipe. Standard operating temperatures for CRES in winter: supply water leaves the plant at about 54 °F and returns at about 44 °F after consumers have pulled 10 °F of heat out of it. The loop is never empty and the water is never "used up" — it just keeps circulating.

### Heat exchangers

A heat exchanger (abbreviated HX) is a device that transfers heat between two fluids without mixing them. Inside the HX, the two fluids flow through separate pipes that are in close thermal contact, often with thin metal walls between them. Heat flows through the walls from the hotter fluid to the cooler fluid. The fluids stay chemically separate.

Why bother, instead of just mixing the fluids? Many reasons. The fluids might be at different pressures, so mixing would require pressure matching. The fluids might have different chemistry — one might be drinking-water clean, the other might have wastewater contaminants. One fluid might carry refrigerant; the other is building-side water. Keeping them separate via an HX is cleaner, safer, and more flexible.

In this project, the central plant at CRES has a heat exchanger stack that transfers heat from the wastewater effluent (on one side) to the campus loop (on the other side). The wastewater never enters any building; the campus-loop water never gets contaminated.

### CRES at NIC

The Combined Research Energy System is a working district energy system at Nebraska Innovation Campus. Its key specs:

- **Design capacity:** 7,500 tons (≈ 26 MW thermal)
- **Design flow rate:** 18,000 GPM
- **Winter supply/return on NIC side:** 54 °F / 44 °F
- **Summer supply/return on NIC side:** 78 °F / 88 °F
- **Existing consumers:** Greenhouse Innovation Center (GIC), NIC office buildings, NIC lab buildings, with current winter peak ~1.8 MW

CRES is overbuilt for its current consumers. Design capacity is 26 MW; peak winter load is about 1.8 MW. That leaves roughly 24 MW of spare capacity — more than enough to absorb any plausible data-center heat addition we could imagine adding.

### Check your understanding

1. What are two things a heat exchanger prevents that just mixing two fluids would not? (Answer: cross-contamination, and operating at different pressures or fluid types.)
2. If CRES has 24 MW of spare thermal capacity and a 1 MW data center produces 1.05 MW of recoverable heat, is CRES capacity a limiting constraint? (Answer: no. Spare capacity is ~23× the DC output.)
3. Why does CRES's wastewater side run *warmer* in winter than in summer? (Answer: the wastewater is always warmer than Nebraska ambient temperature. In winter, ambient is very cold, so the 57 °F wastewater is a relatively hot source. In summer, ambient is warm, so the wastewater is relatively cool — it's now used for rejecting heat.)

### Apply to the workbook

The workbook does not simulate CRES loop temperatures explicitly, but the *coupled* versus *decoupled* topology choice is a choice about whether the data center joins CRES or stays separate. On the Coupled sheet, column F (`DC → NIC surplus`) tracks heat that flows *into* the existing CRES loop from your data center. That's the district-energy benefit made concrete: surplus DC heat offsets what NIC Offices and Labs would otherwise draw from wastewater.

---

## Module 6 · Coupled versus decoupled: the two topologies

### Learning objectives

- Describe the coupled topology (Topology D).
- Describe the decoupled topology (Topology B variant).
- Explain why coupled wins on both DC utilization and GH coverage.
- Understand what "DC direct share" means and why it matters in coupled mode.

### The coupled topology

In the coupled topology, the data center and the production greenhouse share their own dedicated thermal sub-loop. The DC dumps its recoverable heat into this DC/GH sub-loop. The greenhouse draws heat from the same sub-loop. Surplus heat (when DC produces more than GH needs) flows through an intermediate heat exchanger to the CRES Loop, where it offsets what NIC Offices and Labs would otherwise pull from the wastewater. Deficit heat (when GH needs more than DC produces) flows the *other* direction through the same HX, backfilling the DC/GH sub-loop from CRES.

In plain English: **the DC is never wasted, and the greenhouse is never short.** The data center's surplus has a home (NIC's existing loads). The greenhouse's deficit has a backstop (CRES drawing from wastewater, as it always has). CRES acts as an effectively infinite reservoir at this scale.

Three things make this topology elegant. Heat quality is preserved on the DC/GH sub-loop because the heat stays at high temperature until it reaches the greenhouse (no pre-mixing with cooler CRES water). Isolation between the new and existing systems is clean (each can be maintained independently). And the existing CRES infrastructure is leveraged rather than duplicated.

### The decoupled topology

In the decoupled topology, the DC and the greenhouse are *directly* coupled to each other on their own loop, with no connection to CRES at all. Surplus DC heat (when DC > GH demand) has nowhere to go and must be rejected to ambient — typically via a cooling tower on the DC side. That heat is wasted in a strict sense: it leaves the system without doing useful work. Deficit heat (when GH > DC) is unserved by the DC-GH coupling; the greenhouse would need a backup heat source (natural gas boiler, electric resistance) to stay warm. The workbook does not model that backup; it just records the shortfall as an "unserved deficit."

The decoupled topology has one conceptual advantage: simplicity. One loop, one operator, no coordination with CRES. But it costs you on both the surplus side (wasted heat) and the deficit side (unserved cold nights).

### Why coupled always wins on the metrics

At any greenhouse size and any data-center size, coupled mode gives you three things for free:

1. **DC utilization is 100%**, because surplus never has to be wasted. It flows to NIC consumers via CRES.
2. **Greenhouse coverage is 100%**, because deficit is backfilled from CRES.
3. **Peak-week coverage is 100%**, for the same reason.

Decoupled mode can match any of these individually (at particular DC/GH combinations), but never all three at once. The gap between topologies is largest at the extremes — a very small greenhouse wastes most DC heat in decoupled mode; a very large greenhouse leaves much demand unserved.

### The DC direct share: what coupling hides

Here is where it gets interesting. In coupled mode, *greenhouse coverage* is always 100% — meaning the greenhouse gets all the heat it wants. But *who provides that heat* is not a constant. At a small greenhouse, the DC supplies all of it directly. At a larger greenhouse, the DC supplies some and CRES (drawing from wastewater) supplies the rest.

The metric to watch in coupled mode is the **DC direct share**: the fraction of greenhouse heat that comes directly from the data center. It matches exactly the GH coverage percentage in the decoupled mode at the same DC/GH combination. That match is not a coincidence; both represent the same physical quantity (`min(DC_supply, GH_demand)` each month), divided by total greenhouse demand.

So: in coupled mode at a large greenhouse, the greenhouse is "fully served" — but most of the heat comes from wastewater, not from the DC. The regenerative narrative ("the DC heats the greenhouse") is strongest at small greenhouses, where the DC covers nearly all of GH demand directly. At large greenhouses, the DC's role shrinks from *primary heat source* to *supplementary contributor*, and the wastewater loop (which was always there) becomes the dominant heat source.

### Check your understanding

1. In which topology might the greenhouse be unheated on a cold night? (Answer: decoupled, when DC supply at that moment is less than GH demand and there is no backup installed.)
2. In which topology is DC heat never wasted? (Answer: coupled, because surplus goes to NIC consumers.)
3. If you ran the workbook with a 10 MW data center and a 10,000 ft² greenhouse, what would you expect to see for (a) decoupled DC utilization and (b) coupled DC utilization? (Answer: decoupled ≈ 1-2% because the DC is wildly oversized for the tiny greenhouse; coupled ≈ 100% because NIC Offices and Labs can absorb the surplus.)

### Apply to the workbook

Set the Coupled sheet inputs to greenhouse footprint 10,000 ft² and DC IT load 10,000 kW. Record the DC utilization and GH coverage on both sheets. Then change the footprint to 150,000 ft² at the same 10,000 kW IT load. Which metric changes most between topologies? Why?

---

## Module 7 · Using the Excel workbook

### Learning objectives

- Navigate the three sheets: Instructions, Coupled, Decoupled.
- Identify editable cells (blue) versus formula cells (black) versus metrics (yellow).
- Read the monthly dispatch table and the chart.
- Make your first parameter change and predict the result before you hit Enter.

### The three sheets

**Instructions.** Starts you with the two questions, the simplifications, the legend. Read this once and return to it if you forget what's fixed versus what you control.

**Coupled.** The full calculation for the coupled topology. Student inputs live in cells D5 (greenhouse footprint) and D6 (DC IT load). Everything else is computed.

**Decoupled.** Same layout. The input cells are *linked* to the Coupled sheet: they display whatever you set on Coupled. You change values once, on Coupled, and Decoupled updates automatically.

### Reading the metric cards (rows 9-14)

The six yellow cells in rows 9-14 are your headline dashboard. Each row is a different metric; each column-D cell holds the current value; each column-E cell holds a short caption explaining what the metric means.

On the Coupled sheet, you'll always see:
- Peak-week coverage 100%
- Annual DC utilization 100%
- Annual GH coverage 100%
- DC direct share of GH heat (variable — the interesting number)
- Wastewater import share (variable — the complement)
- Ratio DC annual / GH annual (a sizing indicator)

On the Decoupled sheet, you'll see:
- Peak-week coverage (variable)
- Annual DC utilization (variable)
- Annual GH coverage (variable)
- Annual DC surplus wasted (MWh)
- Annual GH deficit unserved (MWh)
- Ratio DC annual / GH annual (same indicator)

When your two inputs change, all six values on each sheet recompute.

### Reading the monthly dispatch table (rows 41-54)

Twelve rows, one per month, plus a totals row. Seven columns:

| Column | What it shows |
|--------|---------------|
| A | Month name |
| B | Monthly HDD for Lincoln |
| C | Monthly greenhouse heat demand (from Q = U × SA × HDD × 24 / 3412) |
| D | Monthly DC recoverable heat (continuous rate × 24 × days-in-month) |
| E | Coupled: direct-from-DC · Decoupled: absorbed |
| F | Coupled: DC surplus to NIC · Decoupled: surplus wasted |
| G | Coupled: from wastewater · Decoupled: deficit unserved |

Reading rule of thumb: in the winter months, GH demand (column C) is usually larger than DC supply (column D) at larger greenhouses; at smaller greenhouses DC is larger. Watch the direction change across the year.

### Making your first change

Before you drag the footprint slider, predict what you expect to happen. Pick one: "if I increase the greenhouse size, DC utilization should go [up/down/stay]." Write it down. Then make the change. Check whether you were right. If you were wrong, read the relevant module again — understanding the *why* matters more than getting the number right.

### Apply to the workbook

With the workbook open, do this warm-up exercise (5 minutes):

1. Note the current values in D5 (50,000 ft²) and D6 (1,000 kW).
2. Predict what happens to decoupled DC utilization if you halve the greenhouse footprint to 25,000 ft². Write your prediction.
3. Change D5 to 25,000. Check the new decoupled DC utilization. Were you right? By how much?
4. Return D5 to 50,000. Halve the DC instead: change D6 to 500. Predict and check the decoupled peak-week coverage.
5. Return both to defaults.

If both predictions came out right, you understand the basic mechanics. If not, revisit Modules 2 (greenhouse size affects SA) and 4 (DC size affects recoverable heat).

---

## Module 8 · Structured experiments for Q1 and Q2

### Learning objectives

- Design an experiment to find the matched DC-to-GH ratio (Q1).
- Design an experiment to compare coupled vs decoupled across conditions (Q2).
- Record your data in a structured way.
- Interpret the patterns you find.

### Experiment 1 · finding the matched DC-to-GH ratio (Q1)

The goal of this experiment is to discover what DC-to-GH size combinations produce the interesting regime transitions. You are looking for answers to these sub-questions:

- At what footprint does decoupled peak-week coverage first drop below 100%?
- At what footprint does decoupled annual GH coverage first drop below 100%?
- At what footprint does decoupled DC utilization first exceed 50%?

Procedure:

1. **Hold DC IT load constant at 1,000 kW.** (You'll vary it in Experiment 2.)
2. Vary greenhouse footprint across 8 values: 10,000 / 20,000 / 35,000 / 50,000 / 75,000 / 100,000 / 125,000 / 150,000 ft².
3. For each value, record four numbers from the Decoupled sheet: peak-week coverage, annual GH coverage, annual DC utilization, annual surplus wasted (MWh).
4. Plot the data (by hand on graph paper, or in a second Excel tab). Footprint on the x-axis, each of the four metrics as a separate line.
5. Identify the footprint at which each metric crosses a threshold (where does peak-week coverage fall below 100%? where does GH coverage fall below 100%? where does utilization exceed 50%?).

Expected pattern: peak-week coverage falls first (before GH monthly coverage), because the peak week is a concentrated demand. The three thresholds will identify *three regimes* (DC-oversized, matched, DC-undersized) along the footprint axis.

Repeat the same experiment with a different DC size — say 500 kW or 3,000 kW — and observe how the thresholds shift. That gives you the DC-to-GH *relationship*, not just a single matched ratio.

### Experiment 2 · when does coupling help most (Q2)

The goal is to characterize *where* the coupled topology adds value.

Procedure:

1. Use the same 8 greenhouse footprints as Experiment 1.
2. At each footprint, record the same four metrics from *both* the Coupled and Decoupled sheets. You will have a Coupled row and a Decoupled row per footprint.
3. Compute the *difference* between coupled and decoupled at each footprint for each metric. For example: at 10,000 ft², what is the DC utilization gap (decoupled ~10%, coupled 100%, gap = 90 pp)?
4. Plot the gap against footprint. Identify where coupling helps *most* (largest gap) and where it helps *least* (smallest gap).

Expected pattern: the DC utilization gap is largest at small greenhouses (where decoupled wastes most heat). The GH coverage gap is largest at large greenhouses (where decoupled leaves demand unserved). The two gaps are biggest at *different* greenhouse sizes. That is the teaching insight: coupling pays off on different axes depending on the DC/GH ratio.

### Recording your data

Make a table like this (one for Experiment 1, one for Experiment 2):

| Footprint (ft²) | Peak-wk cov (dec) | Annual cov (dec) | DC util (dec) | Surplus wasted (MWh) |
|-----------------|-------------------|------------------|---------------|----------------------|
| 10,000          |                   |                  |               |                      |
| 20,000          |                   |                  |               |                      |
| ...             |                   |                  |               |                      |
| 150,000         |                   |                  |               |                      |

Fill in the cells by running the workbook at each footprint and transcribing. This is tedious the first time and builds your understanding of how each input flows through to each output.

### Interpretation guidance

For Q1, your answer is not a single number. It is a *curve* or a *range*. Something like: "At 1,000 kW DC with liquid-cooled topology, the greenhouse should be between about 25,000 and 75,000 ft² to have meaningful decoupled DC utilization without dropping peak-week coverage below 85%." Specifics depend on what you observe.

For Q2, your answer is a pattern, not a yes-or-no. Something like: "Coupling is most valuable at small greenhouses, where it prevents 70-90% of DC heat from being wasted. At large greenhouses, coupling is valuable for a different reason — it prevents the greenhouse from running short in winter. The coupling decision looks different depending on which failure mode you care about more."

### Apply to the workbook

Before your final write-up, repeat Experiment 1 at two *different* DC sizes (500 kW and 3,000 kW). Compare the three thresholds you identified. Do they scale linearly with DC size? (Hint: approximately yes, but there's a small non-linear effect from greenhouse geometry. See if you can find it.)

---

## Module 9 · Deliverables and what to submit

### Learning objectives

- Write a short memo that answers Q1 and Q2 using your workbook experiments as evidence.
- Cite specific numerical results.
- Name at least two simplifications and flag their implications.
- Write honestly about what you cannot say with this model.

### The memo

Your final submission is a 4-6 page memo that answers both questions. Follow this structure:

**Section 1. Introduction (1 page).** State the two questions. Describe the physical system at NIC (data center, greenhouse, CRES). Name the fixed parameters we're working with (liquid-cooled DC, PUE 1.40, ERF 0.75, no buffer, Lincoln climate). Mention that this is a teaching-simplified model.

**Section 2. Q1 analysis (1-2 pages).** Present your Experiment 1 data and curves. State the three regime-transition footprints you identified. Explain why peak-week coverage falls before annual coverage. Give a specific matched-ratio recommendation (for example, "At 1,000 kW DC, a greenhouse between 30,000 and 70,000 ft² appears to be in the matched regime").

**Section 3. Q2 analysis (1-2 pages).** Present your Experiment 2 gap data. Identify where coupling pays off most (and why). Discuss the "DC direct share" metric in coupled mode and what it implies about the role of the data center at large greenhouses.

**Section 4. Limitations (0.5 pages).** List at least four simplifications the model makes that could change your answers. You could draw from Mili's named list (envelope-only, nameplate IT, no buffer, square aspect ratio, infinite CRES reservoir, etc.). For each simplification, say whether removing it would likely push your answer *which direction*.

**Section 5. What you cannot say (0.5 pages).** What does this model not tell you? Economics? Carbon impact? Partner recruitment feasibility? Pick two or three items you explicitly cannot answer with the current tool, and note what would be needed to address them.

### What not to do

- Don't quote the numbers as more precise than 2-3 significant figures. The model is not that precise.
- Don't claim the coupled topology is "obviously better" without naming the trade-off it accepts (complexity, coordination with CRES operator).
- Don't ignore the fact that this is a teaching model. State the named simplifications. Be honest about what is and isn't covered.

### Apply to the workbook

Before you write, take a screenshot of three scenarios you found most revealing. Include them as figures in your memo with a one-sentence caption each. Good candidates: a scenario where decoupled is clearly wasting DC heat, a scenario where decoupled leaves the greenhouse short, and a "matched" scenario where both topologies look similar.

---

## Glossary

Terms used in the guide, the workbook, and this project in general.

**BTU · British Thermal Unit.** A unit of heat energy. 1 kWh = 3,412 BTU. HVAC engineering often uses BTU; power engineering uses kWh. They're the same quantity.

**CRES · Combined Renewable Energy System.** UNL's existing campus-scale district thermal system at Nebraska Innovation Campus. Uses treated wastewater from the Theresa Street plant as a working fluid.

**District energy system.** Shared thermal infrastructure serving multiple buildings or facilities from a central source, via a loop of piped hot and/or chilled water.

**DTC · Direct-to-chip cooling.** A data-center cooling architecture where liquid coolant runs directly across the processor chips. Produces higher-quality waste heat (40-50 °C) than air cooling.

**ERF · Energy Reuse Factor.** The fraction of a data center's total facility energy that can be captured and reused as heat outside the facility. Depends heavily on cooling topology.

**HCC · Holland Computing Center.** UNL's existing academic HPC facility. Used as the 500 kW teaching baseline.

**HDD · Heating Degree Days.** A climate measure; sum of the amounts by which daily mean outdoor temperature falls below a base temperature (typically 65 °F). Lincoln annual HDD is 6,281.

**HVAC · Heating, Ventilation, and Air Conditioning.** The engineering discipline that covers building thermal systems.

**HX · Heat Exchanger.** A device that transfers heat between two fluids without mixing them.

**IT load.** The power (in kW or MW) consumed by a data center's computer equipment, excluding cooling and other overhead.

**NIC · Nebraska Innovation Campus.** The UNL research-park site on the old Nebraska State Fair grounds.

**Peak week.** The coldest continuous week of the year, assumed to be 168 hours at the design-day outdoor temperature.

**PUE · Power Usage Effectiveness.** Ratio of total data-center facility power to IT equipment power. Typical range: hyperscale 1.1-1.2, enterprise colo 1.3-1.5, academic HPC 1.5-1.8.

**SA · Surface area.** The total envelope area of a greenhouse (all walls, roof, gables). Not the same as footprint (the ground-floor area).

**Scott Data Center.** A 20 MW Tier III commercial data center in Omaha. Used as the upper-end reference (~12 MW IT) in the workbook's DC selector.

**Setpoint.** The target indoor temperature that a heating system tries to maintain. In this project, 65 °F year-round.

**Topology.** A specific physical arrangement of pipes, heat exchangers, and consumers. We compare two topologies: coupled (DC joins CRES) and decoupled (DC direct to GH, no CRES).

**TSWTF · Theresa Street Wastewater Treatment Facility.** The City of Lincoln plant whose treated effluent is the working fluid for CRES.

**U-value.** The overall heat-transfer coefficient of a building envelope material. Units: BTU/(ft²·°F·hr). Lower is better (less heat loss).

---

## You're ready

When you've worked through Modules 1-7 and run both experiments in Module 8, you will know enough to:

- Explain to a skeptical partner what the DC-to-GH coupling project is trying to do, at an honest technical level.
- Read the Excel workbook from any input to any metric and trace the physics.
- Pose at least two follow-up questions the current model cannot answer.
- Write the memo described in Module 9.

That's the destination. The two questions at the top of this guide have real answers, but the answers are curves and patterns rather than single numbers. What matters is that you can defend what you find with the physics and the data in front of you.

Good luck, and bring questions to office hours.

---

*Study guide prepared by Vanili · Spring 2026. Companion materials: `regen_ai_student_workbook.xlsx`, `regen_ai_app.py` (Streamlit explorer), `wiki/` (deeper concept references). Reviewed against Mili engineering consults 001 and 002.*
