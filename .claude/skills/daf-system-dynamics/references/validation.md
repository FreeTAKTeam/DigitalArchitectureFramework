# Verification, validation and review

Source: Delft Method ch. 8 (after Forrester & Senge 1980; Barlas 1996), adapted to DAF.
SD models are white-box: they must produce the right behaviour **for the right reasons**.
Fitting a large model to history is not a validity test.

Report every test in four parts:
1. Test name and type.
2. How it was performed (exact model version, inputs, dt, method, tool and version).
3. What was observed (numbers, plots, run IDs).
4. Conclusion: fit for the stated mechanism purpose, or not, and why.

## Verification (was it built correctly?)

Minimum set:

- **Correct coding**: read each equation against its `doc`. Isolate each mechanism with
  known inputs (step, ramp, pulse) and check it does exactly what it was meant to.
  Readability is prevention: names that match concepts, docs on every variable.
- **Dimensional analysis**: units are semantically right (what the variable represents)
  *and* consistent in every equation. Software checks are not enough: corrective
  constants of value 1, lookup outputs and unchecked tools can hide errors. Simlin
  `check()` only warns on unit mismatch; treat any warning as a failure.
- **Numerical errors**:
  - method-dependent: compare Euler vs RK4; halve dt until no visible change;
  - model-dependent: erratic behaviour where it should be smooth means a formulation fault
    (fix the equation, not the solver).

### Debugging order (Auping & d'Hont 2023 flow, summarised)

1. Syntax errors: read the error, fix named variables first.
2. Run aborts (floating point): only two causes —
   - division by zero: check the denominator's type and equation (often a stock that
     should be an auxiliary, or a sum-of-stocks stock initialised at 0); protect with a
     safe division only when zero is legitimate;
   - runaway exponential growth: trace back all causes to a wrong parameter or equation.
3. Negative stocks: check stock equation signs, then each flow equation.
4. Unexplained oscillation: usually a material delay applied to a stock instead of a flow
   (adds a balancing loop). Delay the inflow, not the stock. Swap a delay builtin for an
   explicit first-order structure to see what goes wrong.
5. Wrong lookups: wrong input (DT instead of TIME), swapped x/y.
6. Last resort: check every equation per sub-model.

A bug can surface only after new structure is added; it may live in old structure.

## Validation (is it fit for purpose?)

### Structure tests (no simulation)

- **Structure verification**: structure does not contradict knowledge of real
  organisations. For DAF: does it contradict DAF semantics (shapes, relationships,
  cardinalities) or architects' experience? Face validation by domain experts.
- **Parameter verification**: each parameter matches a real concept (conceptual) and has
  a plausible range (numerical). Every port needs a doc with unit and range.
- **Boundary adequacy (structure)**: what is endogenous, exogenous (ports), excluded, and
  why. Criticism of the boundary is often criticism of the purpose; check which.
- **Direct extreme conditions**: for each equation, set inputs to 0 and to huge values;
  the output must stay plausible (zero staff → no work completes; zero budget → no spend;
  full backlog → no new starts beyond capacity). "Never happens" is not an excuse.

### Behaviour tests (simulation)

- **Sensitivity analysis**: vary each parameter, initial value and table point (e.g. ±10%),
  then combinations (Latin hypercube). Classify the result:
  - numerical sensitivity (always present),
  - behavioural sensitivity (pattern changes: e.g. goal-seeking becomes oscillation) —
    either a fragility or a leverage point,
  - policy sensitivity (a policy's effect reverses) — conclusions not justified.
  Look at shapes over time, not only end values.
- **Behaviour reproduction**: symptom generation, frequency generation, relative phasing,
  multiple modes, behaviour characteristics. For the generic foundation this means: the
  mechanism produces its declared behaviour mode under its synthetic parameter sets.
- **Behaviour prediction**: pattern and event prediction (use cases only).
- **Behaviour anomaly**: trace anomalous behaviour back to its cause; fix or defend.
- **Family member**: same structure, rebound parameters, plausible for different
  organisations. **Primary test for the DAF foundation.**
- **Surprise behaviour**: unexpected behaviour traced to a cause and checked against reality.
- **Extreme conditions (behavioural)**: run with extreme values, singly and together;
  behaviour stays within realistic bounds.
- **Boundary adequacy (behaviour)**: add a plausible extra structure (or make an exogenous
  input endogenous) and compare. Little effect supports the boundary.

### Interpreting results

For each figure answer: what is observed, what stands out, which structure (named loop,
delay, accumulation) causes it, what it implies. Plot variables together only when units match.

### Scenarios (use cases/experiments, not foundation)

Table uncertain inputs (name, unit, base value, source or "assumption"); univariate
sensitivity to find which matter; pick 2–3 uncertain-and-sensitive ones as scenario axes;
full factorial; wider ranges than sensitivity runs. Record tool, version, dt, method, run names.

## Review mode

Use this checklist on a version, diff or Codex change. Before reviewing Dafrion,
fast-forward the checkout if it does not conflict with local edits; review the working tree.

**Purpose and boundary**
- [ ] Each new/changed mechanism names the behaviour mode it explains.
- [ ] Bull's-eye boundary updated; exclusions justified.
- [ ] DAF facts marked S/I/H/G; no schema relationship silently turned into an equation.
- [ ] Mechanism docs say which F-contract it implements.

**Structure**
- [ ] Stocks pass the stop-the-clock test; derived assessments are not integrated.
- [ ] Stocks change only through flows; no stock summing stocks.
- [ ] Inflows and outflows separate; no netting of different processes.
- [ ] State chains MECE, conservation invariant tested.
- [ ] Coflows track attribute totals, same delay order as their resource chain.
- [ ] Material vs information delay chosen right; order justified; delays act on flows.
- [ ] Every loop named, polarity derived from link signs, contains a stock/delay.
- [ ] Dynamic hypothesis written before results and tested against them.

**Formulation**
- [ ] Units on every variable; flow units = stock units / time; zero unit warnings.
- [ ] Parameters, initial and normal values explicit, with doc, unit and range.
- [ ] Richardson's rule (≤3 variables per equation) or a stated reason.
- [ ] Multiplicative effects dimensionless with normal point at 1; table functions have
      defined extremes and reference point, inputs not swapped.
- [ ] Safe divisions only where zero is legitimate, with the reason in the doc.
- [ ] Unknown evidence stays unknown; no default that turns unknown into 0 or false.
- [ ] Complexity proportional to purpose: flag machinery that no stated behaviour mode needs.

**Evidence**
- [ ] Verification tests reported (coding isolation, units, Euler vs RK4, dt halving).
- [ ] Direct and behavioural extreme-condition tests reported.
- [ ] Sensitivity classified numerical / behavioural / policy.
- [ ] Family-member test with at least two contrasting synthetic parameter sets.
- [ ] No tuning to targets; no claim stronger than the tests show.
- [ ] Runs in Simlin with zero issues; version, manifest hashes and changelog updated;
      older versions untouched.

Report format: findings ranked by severity, each with the rule it breaks, the file and
variable, a concrete failure scenario, and the smallest fix. Then a one-line verdict on
whether the version is fit for its stated purpose.
