# SD modelling method

Source: Auping, d'Hont, Kubli, et al., *The Delft Method for System Dynamics*, TU Delft
OPEN, 2024, CC BY 4.0, doi:10.59490/tb.97 (chapters 1, 6–9). Paraphrased and adapted to DAF.

## Modelling cycle

Problem articulation → conceptualisation → formulation → evaluation → policy testing.
Iterate; tests run at every stage, not only at the end.

- **Problem articulation**: purpose, audience, boundary, time horizon, reference modes.
  Valid purposes: understand/explore behaviour, find improvement measures, test a
  hypothesis, make mental models explicit. "Provide an understanding of the situation"
  is too vague to be a purpose. For the DAF foundation, the purpose lives at mechanism
  level (see SKILL.md).
- **Conceptualisation**: boundary and key variables, diagrams of the main mechanisms,
  dynamic hypothesis.
- **Formulation**: equations and parameters. Inside-out (grow from one obvious stock-flow
  structure) suits the foundation; outside-in (start from data) suits use cases.
- **Evaluation**: verification (built right) and validation (fit for purpose). See
  validation.md.
- **Policy testing**: exploration, not prediction. Belongs to experiments, not the foundation.

Why SD fits a problem: it has accumulation (stocks), delays (stock-flow pairs) and
feedback. State which of the three the DAF mechanism has; if none, it may not need SD.

## Diagrams

**CLD** — variables and direct causal links with polarity.
- Link A→B is `+` if a change in A moves B in the same direction *than it would otherwise
  have been*; `−` if opposite. Links are ceteris paribus and relative.
- Loop polarity: odd number of `−` links = balancing (B); even = reinforcing (R). Use R/B
  consistently, number or name every loop, mark important delays with `||`.
- Variable names are nouns with a clear positive direction; no verbs. Links must be
  direct and causal, not correlations. Split a link whose polarity is ambiguous.
- Include goals of goal-seeking loops explicitly; distinguish actual from perceived.
- A loop never repeats a variable; every loop contains at least one stock or delay.
- Make separate CLDs for different audiences/levels; keep communication CLDs small.

**SFD** — stocks (boxes), flows (double arrow with valve), auxiliaries, constants, links.
- Stocks are influenced only by flows (and their initial value).
- Initial values are separate explicit variables.
- Delay marks go on links, never on flows.
- Chain stocks with flows only when they are successive states of the same quantity.
- Ageing chains and supply chains are clearer as SFDs than as CLDs.

**SFD → CLD translation**
- Disaggregated (exact, one answer): Inflow →+ Stock, Outflow →− Stock, and every
  equation dependency as a link.
- Aggregated: a stock with outflow = Stock/delay can be collapsed to Inflow →(||) Outflow.
  Never show directly connected stocks *and* their flows together; pick one per chain.
- Highly aggregated: keep only what explains the behaviour. This is judgement.

**Sub-system diagram** — rounded boxes per sector (for DAF: per F-contract group), curved
arrows labelled with what passes between sectors, no polarities. Use it for the
foundation overview.

**Bull's-eye diagram** — rings: focal, endogenous, exogenous, excluded. Use for scoping
and documentation of the foundation boundary.

## Dynamic hypothesis

A working theory of how structure (named loops, delays, accumulations) produces the
behaviour mode. Analysis is an attempt to falsify it. Write it before running the model.

## Loop behaviour and archetypes

- Single reinforcing loop → exponential growth or collapse.
- Single balancing loop, no delay → goal-seeking; with delay → possible oscillation or
  overshoot. Balancing does not imply the goal is reached.
- Shifting loop dominance explains most real behaviour (e.g. S-curve = R then B).

Archetypes as diagnostic templates and as starting structures (Senge, as summarised in
Delft ch. 6). Likely DAF occurrences:

| Archetype | Structure | Plausible DAF reading |
|---|---|---|
| Balancing process with delay | corrective action on delayed feedback | replanning initiatives on lagging KPI observations |
| Limits to growth | R growth, B limit kicks in | capability uplift limited by qualified staff or data quality |
| Shifting the burden | symptomatic fix weakens fundamental fix | contractors/workarounds instead of building internal skills or fixing applications |
| Eroding goals | gap closed by lowering the goal | lowering maturity targets when initiatives slip |
| Escalation | two actors' relative positions | competing initiatives for shared capacity |
| Success to the successful | shared limited resource favours early winner | portfolio funding to already-mature capabilities |
| Tragedy of the commons | many users, one erodible resource | shared platform/team capacity over-subscribed |
| Fixes that fail | fix has delayed side effect worsening problem | cutting maintenance to fund change, raising issues later |
| Growth and underinvestment | fixable limit left unfixed | demand grows, capacity investment withheld until service drops |

## Numerics

- Euler when derivatives are discontinuous: MIN/MAX switching, lookups, IF THEN ELSE,
  integers, pulses. Most DAF mechanisms (gates, Booleans, thresholds) qualify, so Euler is
  the default. RK4 only for smooth, oscillation-prone mechanisms without discontinuities.
- Initial dt: 1/2 to 1/10 of the smallest time constant (delay, adjustment, smoothing time).
- Always test dt: halve it until no visible change. Also compare integration methods.

## Stocks

Balance equation: Stock(t) = Stock(t0) + ∫(Σinflows − Σoutflows)dt. Steps: select the
stock, define its scope (the boundary across which flows move), write the stock equation,
then the flow equations.

## Flow formulations

Flow units are always stock units per time unit.

1. `coefficient * stock` — exponential growth/decay. As outflow, prefer `stock / residence_time`
   (meaningful parameter, cannot drive the stock negative).
2. `variable * stock` — the coefficient itself varies (e.g. a decomposition time that
   rises with load).
3. `(goal − stock) / adjustment_time` — classic balancing goal-seeking; may be negative,
   so split into inflow/outflow or bound it if the real process is one-way.
4. `normal_flow + effect` — additive, same units; can wrongly go negative. Use for
   absolute changes.
5. `normal_flow * effect1 * effect2 …` — multiplicative, effects dimensionless; can shut a
   flow off; preferred when several factors act at once.

Do not net different processes into one flow; you lose why the stock moved.

## Auxiliaries and parameters

- Every model could be stocks and flows only; auxiliaries exist for transparency. Each
  should match a real-world concept (glass box).
- Richardson's rule: at most three distinct variables per equation.
- Parameters are things roughly constant over the horizon: conversion factors, normal
  values, average lifetimes, adjustment times. Make them explicit; they are uncertain, so
  they are sensitivity-analysis candidates, as are initial values and table points.

## Delays

| | Material delay | Information delay |
|---|---|---|
| Delays | physical flows (work items, people, money) | signals, perceptions, beliefs, reported KPIs |
| Conserves | quantity | range of the input |
| First order | stock with outflow = stock/delay | stock with inflow = (input − stock)/time |
| XMILE builtin | `DELAY1`, `DELAY3`, `DELAYN` | `SMTH1`, `SMTH3`, `SMTHN` |

- Orders in practice: 1st, 3rd, or pipeline (`DELAY` fixed). 3rd vs 6th rarely matters
  inside the uncertainty.
- Material and information delays differ only when the delay time varies: a shorter
  material delay releases a temporary surge (conservation); an information delay does not.
- Pipeline delay assumes every item takes exactly the delay time; rarely realistic.
- In an explicit n-stock chain, each stage uses delay/n.

## Table functions (graphical functions, XMILE `gf`)

- Define: gradient, shape, extremes, and specific points (where y=0, y=1, x=0, x=1).
- Multiplicative effect: normal/reference point at y=1. Additive effect: at y=0.
- Flattening = saturation; steepness = strength.
- Do not hide two opposing effects in one bell-shaped table; split them.
- Check input/output are not swapped and the input is the right variable (e.g. TIME, not DT).
- Table points are uncertain parameters: include them in sensitivity analysis.
- Time-indexed tables are scenario inputs; in the foundation they belong in ports, not equations.

## Standard structures

- **Procurement delay**: planning → capacity in procurement → (higher-order delay) →
  capacity → discarding. DAF: initiative scope → work in progress → delivered/adopted
  capability support; hiring pipelines.
- **Ageing chain**: consecutive stocks with ageing flows and per-cohort outflows. Use
  higher-order delays between cohorts when inputs jump; avoid pipeline ageing.
  DAF: application lifecycle (planned → live → legacy → retired), staff seniority.
- **Co-flow**: a parallel chain carrying an attribute total (e.g. total skill-years)
  alongside the resource chain; average = attribute stock / resource stock. Same delay
  orders as the main chain. See resource-architecture.md.
- **Switch**: constant + IF THEN ELSE selecting structure or scenario. Use for
  structural alternatives under test; document every switch value.

## Model use

Static (open-loop) policies change a parameter; adaptive (closed-loop) policies add a
rule linking an indicator to a lever, adding a loop. Robustness: regret-based (desired
effect in every scenario) or satisficing (outcomes within bounds). Belongs to Dafrion
experiments, which vary only declared inputs against fixed foundation versions.
