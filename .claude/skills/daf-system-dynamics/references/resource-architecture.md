# Resource architecture for DAF

Concepts from Kim Warren, *Building Strategy and Performance* (London Business School,
Open Textbook Library), licensed CC BY-NC-SA 4.0. Ideas are restated here in our own
words and applied to DAF; no text is reproduced. Cite Warren when you rely on them.

## Core ideas

- **Performance is a rate driven by resource levels.** Outcomes (throughput, cost, KPI
  values) are calculated from stocks of resources at that moment. Work back from the
  outcome: "what is this calculated from?" until you reach things that fill and drain.
  Usually two to four steps.
- **A resource is a useful thing you own or can reliably access.** Its quantity now is
  everything ever gained minus everything ever lost. Nothing else explains a stock.
- **Control lies only in flows.** Decisions change gain, loss or transition rates, never
  stocks directly. Write each decision rule against the flow it actually moves, not a
  distant financial ratio (a fixed-percentage-of-output rule creates a vicious cycle).
- **Gains and losses separately.** A small net flow can hide high churn; their causes
  differ.
- **Levels vs rates in language.** Spend, throughput, cost are rates (per time); only
  resources (and price-like settings) are levels.
- **Resources drive each other's flows.** More of resource A speeds gains of B
  (complementarity, reinforcing loops); too little of A slows B, or drains it (constraint,
  possible collapse).
- **Potential pools deplete.** Model the stock of potential resource explicitly when it is
  finite; growth slows as it empties even if effort stays the same.
- **State chains are MECE.** Units move through stages (e.g. unaware → aware → trying →
  committed); every unit is in exactly one stage; stages sum to the total. Things also slide
  back down.
- **Attributes travel with resources (coflows).** Quality changes three ways: develop the
  attribute in place, add units richer/poorer in it (dilution), lose units richer/poorer in it.
  Track the attribute *total* as a stock; average = total / resource stock.
- **Intangibles are resources too**: reputation, morale, commitment, skills, perceived quality.
  They fill and drain, often saturate on 0–1 scales, and act on tangible flows. "Perceived"
  in an explanation signals an intangible. Do not measure an intangible by its consequence
  (e.g. turnover as "morale").
- **Not every quality accumulates.** Quality that is an instant ratio of load to capacity
  (service level now) is an auxiliary. Quality that is built and eroded over time (skill,
  defect-free process, data quality) is a stock.
- **Expectations drift.** A reference level people compare against adapts to what they
  experience (information delay / eroding goal).
- **Negative intangibles and thresholds.** Annoyance or frustration accumulates and
  decays; action (leaving, rejecting) triggers when it crosses a tolerance. Looks like a
  discontinuity; is accumulation.
- **Capabilities ≠ resources.** A capability is how well a group performs an activity that
  builds or retains resources: ratio of actual rate to a benchmark rate (max possible, best
  internal, external). It is built by practice, so flow volume feeds capability and capability
  speeds the flow (tight reinforcing pair). It is distinct from individual skill (an attribute).
- **Rivalry** for a shared pool (three kinds): winning units from the uncommitted potential,
  switching units between rivals, and share of units shared by several rivals.
- **Fix order** when improving a system: stop leaks, then improve acquisition and
  development, then remove self-imposed limits, then add reinforcing growth, then consider
  step changes (which the rest of the system must be able to absorb).

## DAF mapping (proposals, status H)

These are candidate classifications, not settled DAF semantics. Each needs the S/I/H/G
check in SKILL.md step 2 and must respect existing F-contracts.

| DAF concept | Warren role | SD form | Notes |
|---|---|---|---|
| Actor / Role assignment (FTE) | tangible supply resource | stock per scope, hires/exits/reassignments as separate flows | FTE ≠ headcount; no double allocation of a shared actor |
| Staff skill (SkillLevel) | attribute of Actor | coflow: total skill stock alongside FTE | training raises in place; hires dilute or enrich; exits remove |
| Initiative work scope | supply pipeline | procurement-delay chain: authorised → in progress → delivered → accepted → adopted | rejected work returns as obligation; effort is not reversed |
| Budget / cost | financial resource | signed stock with spend and authorisation flows | debt as negative resource; overruns not silently capped |
| Application components | capacity resource | ageing chain: planned → live → legacy → retired | feature implementation is not usability |
| Business process states | state chain | documented → adopted → effective → optimised, with backsliding | Booleans per element; at type level the chain counts processes, not truth values |
| Data entity quality | attribute / intangible | stock on 0–1 built by remediation, eroded by change and decay | unknown evidence stays unknown |
| Capability maturity | derived assessment | auxiliary computed by existing assessment code | not integrated; the support resources underneath are the stocks |
| Organisational capability to deliver change | Warren capability | ratio actual/benchmark delivery rate, built by delivery volume | reinforcing pair with initiative throughput |
| Stakeholder adoption / user commitment | intangible, choice chain | unaware → aware → trying → committed, with forgetting | drives process/application adoption flows |
| Issues / risks | negative resource | stock raised by incidents, drained by resolution | threshold effects on trust and acceptance |
| KPI observation | information delay | perceived KPI = SMTH of actual indicator | decisions act on perceived, not actual |
| Shared delivery capacity | commons | one capacity stock, many initiative claims | allocation rule must be explicit and conserving |

## Questions to ask for each resource (adapted checklists)

- What exactly is the unit, and what is in/out of scope?
- What are the separate inflows and outflows, and what drives each one?
- Is there a finite potential pool? What fills that pool?
- Which other resources must exist for the inflow to run (complementarity)?
- Which resource running short would slow or drain this one (constraint)?
- What attribute of it matters for the next variable, and how does that attribute move?
- Which intangible affects whom (current users react to current quality; prospective
  users react to reputation, which lags)?
- Do the states sum to the total?
