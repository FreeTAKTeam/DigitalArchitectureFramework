---
name: daf-system-dynamics
description: Build or review the DAF system-dynamics foundation (generic, type-level stock-and-flow model of how DAF element types interact over time, authored as XMILE and run in Simlin, versioned in Dafrion under models/dynamics/daf). Use whenever adding, changing or formulating a DAF dynamic mechanism, stock, flow, delay, feedback loop, coflow or table function; when mapping DAF types (Initiative, Capability, Actor, Role, Application, Process, Data Entity, KPI...) to stocks and flows; or when reviewing/auditing a DAF dynamics version, a Codex change, or a review candidate for SD validity. Method from The Delft Method for System Dynamics (Auping et al., 2024) and Building Strategy and Performance (Warren).
---

# DAF system dynamics

The DAF dynamics foundation is a **generic, type-level** model: it says how DAF element
types accumulate, drain and influence each other over time. It is not a model of one
enterprise. Enterprise instances (use cases) and experiments come later and only bind
values to it.

Two modes. Pick one from the request:

- **Build** — add or change a mechanism. Follow the workflow below.
- **Review** — audit a version, a diff or a Codex change. Use the checklist in
  [references/validation.md](references/validation.md#review-mode) and write the
  report where the user keeps reviews (Dafrion: `models/dynamics/daf/reviews/`).

Read the reference you need, not all of them:

| Need | File |
|---|---|
| Modelling cycle, diagrams, flow formulations, delays, table functions, standard structures, numerics | [references/method.md](references/method.md) |
| Which DAF things are resources (stocks), attributes (coflows), intangibles, capabilities, choice/state chains | [references/resource-architecture.md](references/resource-architecture.md) |
| Verification, validation tests, debugging, review checklist and report format | [references/validation.md](references/validation.md) |
| XMILE/Simlin rules, authority, versioning, DAF binding | [references/dafrion-conventions.md](references/dafrion-conventions.md) |

## Generic foundation vs "model the problem"

Both books say: model a problem, not a system. The DAF foundation is deliberately
generic, so apply that rule **per mechanism** instead of per model:

1. Every mechanism states the **behaviour mode it must be able to produce** (its
   mechanism-level reference mode), e.g. "goal-seeking adjustment of workforce to
   demand", "S-shaped adoption of a revised process", "overshoot of work backlog
   when acceptance lags delivery". A mechanism that cannot name the behaviour it
   explains does not go in.
2. Its validity criterion is the **family-member test**: the same structure, with only
   parameters and initial values rebound, must give plausible behaviour for several
   different enterprises/initiatives. Write at least two contrasting synthetic
   parameter sets (e.g. small/fast vs large/slow organisation) for each mechanism.
3. Keep a **bull's-eye boundary** for the foundation: endogenous / exogenous (ports) /
   deliberately excluded, with the reason for each exclusion.

## Build workflow

Keep a running model at every step (Delft best practice). One variable at a time; units
on the variable when you create it; never build the whole structure and fill equations later.

1. **Name the mechanism and its behaviour mode.** Sketch the expected time path with
   numbers on both axes (Warren: numbers matter; time charts, not adjectives).
2. **Locate it in DAF.** Which DAF types and properties, which relationship paths, which
   F-contract (F01–F14) it implements. Mark each fact S (schema), I (existing
   implemented calculation), H (proposed dynamic hypothesis) or G (gap). An S
   relationship never silently becomes an H equation.
3. **Pick the stocks.** Apply the stop-the-clock test: if time froze, what still has a
   value? Use [resource-architecture.md](references/resource-architecture.md) to decide
   resource vs attribute (coflow) vs intangible vs derived assessment. Derived
   assessments (maturity score, KPI status, health) are auxiliaries, not stocks, unless
   the thing itself fills and drains.
4. **Draw the stock-flow diagram**, then derive the disaggregated CLD from it (an exact
   translation) and an aggregated CLD for communication. Name every loop, give it a
   polarity (count negative links), and mark delays. Every loop must pass through at
   least one stock or delay.
5. **Write the dynamic hypothesis**: which loops and delays produce the behaviour mode
   from step 1, and which loop should dominate when. This is what later tests try to
   falsify.
6. **Formulate**, equation by equation:
   - separate inflows and outflows (never a single net flow for different processes);
   - flow units = stock units / time unit, always;
   - use the standard flow forms in [method.md](references/method.md#flow-formulations);
   - multiplicative effects (dimensionless, normal point y=1) by default; additive only
     for absolute changes;
   - all parameters, initial values and normal/reference values are explicit named
     variables with units and a `doc`; no magic numbers inside equations;
   - Richardson's rule: at most three different variables per equation; add auxiliaries
     that correspond to real concepts;
   - choose material vs information delay and order deliberately (1st, 3rd, pipeline);
   - protect divisions only where the denominator can legitimately be zero, and say why.
7. **Verify** (coding, units, numerics) and **validate** (structure and behaviour tests)
   per [validation.md](references/validation.md). Report each test as: test and type /
   how performed / observed / conclusion on fitness for purpose.
8. **Version and record** per [dafrion-conventions.md](references/dafrion-conventions.md):
   new snapshot for any definition change, changelog, manifest hashes, exact DAF source
   commit.

## Hard rules

- Stocks change only through flows. No stock summing other stocks (use an auxiliary);
  no stock whose initial value makes a later denominator zero.
- MECE state chains: every unit of a resource is in exactly one state; the states sum
  to the total. Check this conservation as an invariant.
- Material delays conserve quantity; information delays (smoothing/perception) do not.
  Do not delay a stock where a flow was meant: that adds a spurious balancing loop and
  oscillation.
- Unknown is not false and not zero. Missing evidence stays unknown through the model.
- Do not tune equations or parameters to hit a target behaviour. Do not fit many
  parameters to history and call it validation.
- Do not claim a loop polarity, acceptance gate or validation pass that a test did not
  show. Say "not shown" when a test was not run.
- Keep DAF authoritative for identity, types, properties and constraints, and existing
  assessment code authoritative for assessment arithmetic. XMILE owns new dynamics only.
- Never save over versioned Dafrion XMILE with Simlin or stella-mcp tools (they drop docs,
  groups and markers). Edit the XMILE text and run it in Simlin to check.
