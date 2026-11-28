# Architectural independence and concept synchronization in DAF

**Draft 0.1.0 · 28 November 2026 · DAF 7.0.0 Beta 7 · issue [#7](https://github.com/FreeTAKTeam/DigitalArchitectureFramework/issues/7)**

## Executive summary

Software is easier to change when its parts can change separately. This draft adds three optional ways to check that with DAF models.

1. **Requirements against design (FR→DP matrix).** A table says which design part affects which requirement. If each requirement depends on exactly one part, the design is *uncoupled*. If the parts can be built in some order, each depending only on earlier ones, it is *decoupled*. Otherwise it is *coupled*, and changing one part can break another requirement.
2. **Parts against parts (DSM).** A table says which component depends on which. It shows loops, layers that are broken, and clusters of parts that belong together.
3. **Independent concepts.** Each part of an application owns its own data and never calls another part directly. Separate written rules ("when this finishes, do that") connect them. The rules can be read, checked and traced back to the requirement they serve.

DAF already has almost everything needed: requirements, features, use cases, controllers, model classes, action keys, rules and tests. This draft maps the three methods onto those concepts and **changes nothing in the DAF metamodel**. It proposes two small, optional additions for later approval. Every existing DAF model stays valid, because a check only runs when someone supplies the matching analysis file.

The draft comes with reference examples and checks that pass with the tools already built: `archgraph` for the matrices and the DSM, and DigitalRust for the rules. The pilots found the methods useful as **report-only** checks. They found no case yet for rebuilding working code around them. This draft therefore keeps all of it optional and report-only.

**Not final.** The issue requires a review against the R3AKT pilot ([FreeTAKTeam/R3AKT#12](https://github.com/FreeTAKTeam/R3AKT/issues/12)), and that pilot is still open. After the review, the text moves into the Word manual (`Docs/Digital Architecture Framework.docx`), and the Markdown draft is retired.

---

## 1. Status and scope

| | |
|---|---|
| Status | Draft for review. Nothing here is a released DAF feature. |
| Applies to | DAF 7.0.0 Beta 7. No concept, relationship, tagged value or enumeration changes. |
| Authoritative text | The Word manual, after review. This file is the review draft. |
| Tools | `archgraph` 0.1.0 (graph, FR→DP and policy formats); DigitalRust concept contract and `synchronization 1` rule format ([FreeTAKTeam/DigitalRust#3](https://github.com/FreeTAKTeam/DigitalRust/pull/3)). |
| Files | `rules.json` (rule catalogue), `check_fixtures.py` (checks rules no tool covers yet), `fixtures/` (reference cases). |

The capabilities are technology-independent. Rust appears only because the reference tools are written in it.

## 2. Research principles and project decisions

The issue asks to keep these apart. Each rule in `rules.json` carries `origin: research` or `origin: project`.

| From research | Source |
|---|---|
| Independence axiom: keep functional requirements independent; a diagonal or triangular design matrix satisfies it | Suh and Do |
| A DSM, reordered and clustered, shows layering, cycles and modules; design rules are kept as allowed or forbidden dependencies | Sangal et al. |
| Concepts own their state and never refer to each other; synchronizations coordinate them by actions | Meng and Jackson |

| Decided for this project | Why |
|---|---|
| The FR→DP matrix and the DSM are separate files, never merged into one | They answer different questions (§3) |
| A missing or `?` cell is *unknown*, never independence | Pilot: structural absence is not proof (Dafrion#299) |
| Analysis files sit beside the model; they are not model structure | Same split as `<twin>.daf.json` / `<twin>.forecast.json` |
| A concept is a `dController` plus the `dModelClass`es it controls; ownership is found by path, not stored | Matches the Aphrodites 3.0 decision of 24 November 2026 that ownership is calculated by path |
| Checks are report-only by default | Pilots: no-go on blocking mode for now |
| Rule format and engine are DigitalRust's, used verbatim | One format, already tested |

## 3. Two different models

| | FR→DP design matrix | Component DSM |
|---|---|---|
| Question | Which design parameter affects which functional requirement? | Which component depends on which? |
| Rows × columns | FRs × DPs (rectangular in general; classified only when square) | Components × components (always square) |
| Cell `(i, j)` | `x` = DP *j* affects FR *i*; `0` = reviewed, no effect; `?` = not known | Marked when component *i* depends on component *j*, with the edge kinds |
| Direction | Requirement ← design | Dependent → provider |
| Scope | One level of the requirement hierarchy | One system, one granularity |
| Granularity | FRs of one level and the DPs chosen to meet them at that level | One kind: application components, *or* logical components, *or* controllers and model classes |
| Evidence | Each cell carries its evidence text | Each edge carries location and detail |
| Unknown | Unlisted cell = unknown; any unknown → status `unknown`, not classified | `unresolved` list, reported as notes, never dropped |
| Format | `archgraph/frdp/v1` | `archgraph/graph/v1`, checked against `archgraph/policy/v1` |

A dependency between two components does not prove that a requirement depends on both, and the absence of one does not prove independence. Use DSM evidence to *support* a `0` in the matrix, never to *derive* it. Every file records its provenance: the extractor, commit, dirty flag, settings and limitations for a graph, and per-cell evidence for a matrix.

## 4. Mapping to DAF

### 4.1 Concepts

| Issue term | DAF concept | Note |
|---|---|---|
| Functional requirement (FR) | `dRequirement` | Hierarchy by `dRequirementContainsRequirement`; one matrix per level (zigzag decomposition) |
| Function | `dApplicationFunction` | What a logical component offers |
| Design parameter (DP) | `dController` (design level), `dLogicalAppComponent` (application level) | The DP paired with FR *i* is found by path: `dController` → `dUseCaseisImplementedByController` → `dBusinessUseCase` → `dFeatureIsRealizedByUseCase` → `dFeature` → `dRequirementIsSatisfiedByFeature` → `dRequirement` |
| Component | `dApplicationComponent`, `dLogicalAppComponent` | |
| Interface | `dAPI`, `dAPIOperation` | |
| Concept | `dController` + the `dModelClass`es it controls (`dControllerControlsModel`) | |
| Concept action | An operation of the concept's `dController` | Not `dAction`. In DAF a `dAction` is a specialized activity. Aphrodites uses "action" for one requestable method, and this draft follows Aphrodites. |
| Synchronization | `dActionKey` between two concept controllers, read declaratively (§6.3) | |
| Business rule | `dRule` (operation of a `dController`) | Stays inside one concept: a precondition, integrity check or derivation |
| Test | `dTest` | Linked to `dApplicationComponent` today |
| Design decision, exception | `dDecision`, `dPrinciple` | A coupled matrix or a DSM exception is recorded as a `dDecision` |

### 4.2 Proposed minimal extensions (not applied)

These need a change in Sparx EA and a DAF release. They are proposals, to be decided after review. The capabilities work without them.

| ID | Proposal | Without it |
|---|---|---|
| P1 | Add `Functional` to the values of `dRequirement.Type` (today Business Rule, Security, Performance, Persistence, Scalability, Transport). Not breaking. | FRs are the requirements named in the matrix file, whatever their type. |
| P2 | Add an optional tagged value `Synchronization` (string, one rule body in `synchronization 1` format) to `dActionKey`. When it is set, the key is declarative: the engine runs it, and the source controller never calls the target. Not breaking. | The rule file holds the synchronization, and its `trace` names the `dActionKey`. |

### 4.3 DSM from a DAF model

This is the mapping the missing twin adapter in archgraph and Dafrion needs (Dafrion#300, "Not done"). An edge goes from the relationship's source to its target, unless noted.

| DAF relationship | DSM | Edge kind |
|---|---|---|
| `dActionKey` (controller → controller) | Edge. Between two concept controllers it breaks CS-01, unless it is a declarative synchronization; that one becomes a `synchronization` component with `sync-when` and `sync-then` edges. | `dActionKey` |
| `dControllerControlsModel` | Edge | `dControllerControlsModel` |
| `dModelClassAssociatesModelClass` | Edge, source to target; Beta 7 role names go into the evidence | `dModelClassAssociatesModelClass` |
| `dApplicationConnectedWithApplication` | Edge, as modeled. Limitation: DAF does not say which end depends on which. | `connected` |
| `dTest_ApplicationComponent` | Edge, excluded by default (like Cargo `dev`) | `test` |
| `dApplicationComponentRealizesLogicalComponent`, `dApplicationAggregatesFunction` | Not an edge; sets `group` | — |
| `dControllerImplementsFunction`, requirement paths | Not an edge; used for FR→DP pairing | — |

A relationship named only in a note, or whose target is not in the model, goes to `unresolved`.

## 5. Classifying designs

### 5.1 FR→DP

`archgraph frdp` classifies a matrix only when it is square, every cell is known, and each FR is affected by its paired DP. Each FR→DP result is a *structural proxy*. It says what the recorded evidence shows, not that the functions are proven independent. Proof needs tests or review, recorded as evidence.

| Class | Matrix | Meaning |
|---|---|---|
| Uncoupled | Diagonal | Each DP affects only its FR. |
| Decoupled | Triangular after reordering FR/DP pairs together | Fix the DPs in the reported `order`. |
| Coupled | Neither | `coupled_sets` lists the FRs that cannot be separated. Rule FD-02 applies. |
| Unknown | Any `?` or missing cell | Not classified. Rule FD-03 applies. |

### 5.2 DSM

- **Ordering.** Rows and columns are sorted by id, and the reordered matrix puts providers first. An acyclic graph gives a lower triangle.
- **Strongly connected components.** These are the cycles (Tarjan). Each one is a block across the diagonal and is reported once (rule DS-01).
- **Clustering.** Groups come from `group` (DAF containment, §4.3) or, with no groups, from SCCs. Cohesion and coupling always carry their denominators.
- **Layers.** These come from the policy's `layers` list, earliest first. A dependency goes only to the same or an earlier layer (rule DS-02).
- **Exceptions.** An exception names the rule, from/to, an owner, a rationale and an expiry date. An expired exception is reported again.

## 6. Concepts and synchronization

### 6.1 Concept

- A concept has a name and a private state: its model classes.
- It offers typed actions, each with input, output, errors, a precondition and a postcondition (rule CS-03).
- Read-only queries are the only way a rule can see its state.
- A concept never calls another concept and never reads or writes another concept's model classes (rules CS-01 and CS-02).
- Business rules (`dRule`) that belong to one concept stay inside it, as its preconditions, integrity checks and derivations.

### 6.2 Synchronization rule

```text
rule notify-team-on-completion 1
  trace dActionKey:checklist-notify-completed
  when checklist.complete ok
  where notify.has_members(team=output.team) = true
  then notify.send(team=output.team, task=output.task, text="Task completed")
  retries 2
```

The format is DigitalRust's `synchronization 1`, used without change. A rule file must equal its canonical rendering (rule SY-02). Each rule traces to its DAF element (rule SY-03) and names only declared actions, queries and errors (rule SY-01).

### 6.3 Runtime policy

| Topic | Rule |
|---|---|
| Ownership | One action changes only its own concept's state. The engine owns only the ledger. |
| Transaction boundary | One action is one transaction, all or nothing. No transaction spans two concepts. |
| Failure | A failed action is a completion with an error code. A rule can match `err <code>` to compensate; nothing is rolled back across concepts. A rule that cannot be evaluated is `Skipped`; the other rules still run. |
| Ordering | Breadth first. Rules on one completion are taken in rule-id order, whatever the file order. |
| Idempotency | Every completion has a stable id (`<cause>><rule>`). The ledger records each id once, and a repeat runs nothing. A durable ledger commits in the same unit of work as the state change. |
| Retries | Only retryable errors are retried, up to the rule's `retries` (0–5). |
| Cycles and termination | Rules may trigger each other. `max_depth` (default 8) and `max_steps` (default 256) always stop a flow, and a stopped rule is reported as `LimitReached`. |
| Observability | The ordered report of completions, duplicates, retries, skips and limits. |

### 6.4 Business rules stay in the twin

The `Statement` of a `dRule` and the text of a synchronization live in the model. Generated code carries the model element's id (`TRACE`, `trace`) and is regenerated, never edited by hand. The rule is never copied into code as a second source of truth.

## 7. Traceability

Each chain runs from a `dRequirement` through its `dFeature` and `dBusinessUseCase` to the concept (`dController`). From there it reaches the synchronizations that serve it, the implementation module, and the `dTest`s that verify it. `fixtures/concepts/trace.json` holds one chain per requirement. Rule TR-01 checks that every chain reaches a concept, an implementation and a test, and that every synchronization it names exists.

## 8. Rules and fixtures

`rules.json` lists every rule with its input, severity, origin and the check that runs it. A rule runs only on the input it names, so a DAF model with no analysis files is never checked.

| Fixture | Case | Expected | Checked with |
|---|---|---|---|
| `frdp/uncoupled.json` | Diagonal | `diagonal` | `archgraph frdp` |
| `frdp/decoupled.json` | Triangular only after reordering | `triangular`, order FR1, FR2, FR3 | `archgraph frdp` |
| `frdp/coupled.json` | FR1 and FR2 affect each other | `coupled`, set {FR1, FR2} | `archgraph frdp` |
| `frdp/unknown.json` | One `?` cell | `unknown`, 1 cell | `archgraph frdp` |
| `dsm/modular.json` | Three concepts coordinated by three synchronizations | 0 cycles, 0 findings | `archgraph analyze`, `validate` |
| `dsm/cyclic.json` | Direct calls between concepts and shared state | 1 SCC {checklist, notify}, 4 errors (3 × CS-01, 1 cycle), 1 unresolved note; breaks CS-02 | `archgraph validate`, `check_fixtures.py` |
| `dsm/concept-policy.json` | Layers state → concepts → coordination, rule CS-01 | — | — |
| `concepts/concepts.json`, `checklist.sync`, `trace.json` | Independent concepts with synchronization | All rules pass; the sync file is canonical | `check_fixtures.py`, DigitalRust `SyncRules::parse` |

```bash
python3 Docs/architecture-independence/check_fixtures.py
```

```bash
archgraph frdp --matrix Docs/architecture-independence/fixtures/frdp/decoupled.json --out-dir out/frdp
```

```bash
archgraph validate --graph Docs/architecture-independence/fixtures/dsm/cyclic.json --policy Docs/architecture-independence/fixtures/dsm/concept-policy.json --out out/cyclic.json
```

The checker matches graph ids to the concepts file by the name after the last colon (`ctl:checklist` and `dController:checklist` are the same concept). An id with no colon is used whole. A graph whose ids share no names with the concepts file is not checked for CS-02.

## 9. Proposed Aphrodites section (not yet in the Aphrodites specification)

The Aphrodites 3.0 specification is not extended before its first tests. This is the text proposed for it.

**Runtime contract.** An Aphrodites platform that supports concepts provides the following:

- **Concepts.** Each concept has private state and typed actions with pre- and postconditions. It is reached only through its binding (name, trace, actions, queries, decode, encode, error).
- **Transactions.** Each action runs as one transaction.
- **Rules.** The platform loads rules in `synchronization 1` format and refuses a whole invalid file.
- **Engine.** It runs the policy of §6.3. The ledger is committed with the state change.

**Frozen and hot spots**

| Frozen (the generator never emits or changes it) | Hot (generated or written per application) |
|---|---|
| Concept contract, `perform`, binding, value and error types, rule format and parser, engine | Concept skeletons and bindings (generated), the `execute`, precondition and postcondition bodies (hand-written), and rule files (generated from the model, never edited) |
| | Durable ledger adapter (in the consumer's workspace) |

**Compatibility and migration**

- Support is additive and optional. The existing production rules (Aphrodites 1.16–1.19, `core::rule`) are a different thing and stay unchanged.
- An application moves one flow at a time from a direct controller call (`dActionKey`) to a synchronization. Each move needs before-and-after test evidence and explicit acceptance of the changed failure behavior.
- A change to the rule format that breaks existing files raises the format version. How long the old version is still read is open (§12).

## 10. Reconciliation with the implementations and pilots

| Source | What it settles here |
|---|---|
| [FreeTAKTeam/Dafrion#300](https://github.com/FreeTAKTeam/Dafrion/pull/300), now `archgraph` 0.1.0 | Formats `graph/v1`, `frdp/v1`, `policy/v1` are used as is. The pilot's sample still has the earlier schema name `dafrion-architecture/frdp/v1`; this draft uses `archgraph/*`. §4.3 fills its documented gap, the model adapter. |
| [FreeTAKTeam/Dafrion#304](https://github.com/FreeTAKTeam/Dafrion/pull/304) | Report-only validation, a baseline, and exceptions with owner, rationale and expiry (rule DS-01, §5.2). |
| [FreeTAKTeam/DigitalRust#3](https://github.com/FreeTAKTeam/DigitalRust/pull/3) | Concept contract, rule format, engine policy (§6) and the frozen list (§9), all used as is. |
| [FreeTAKTeam/Dafrion#299](https://github.com/FreeTAKTeam/Dafrion/issues/299) | The Core baseline had zero runtime cycles, and its FR→DP sample stayed `unknown` with 3 unknown cells. Because the layers were assigned with the graph in view, the result is not evidence of independence (rule FD-03). The concept prototype gave the same stored record, but cost about 5% more per request and about 224 lines of glue against 12, and it turned a startup abort into a recorded failure. The pilot gave a no-go for Core, so this draft keeps the capability optional and the migration per flow (§9). |
| [FreeTAKTeam/R3AKT#12](https://github.com/FreeTAKTeam/R3AKT/issues/12) | Baselines are reproducible. Two points stay open: import extraction by regex needs parser-based validation, and the concept trial is design only. Rule DS-03 and the provenance fields (§3) cover the first point. The second keeps acceptance item 3 open. |

## 11. Acceptance status

| Item of issue #7 | Status |
|---|---|
| Versioned specification and reference fixtures for the three FR/DP cases, modular and cyclic DSMs, and concepts with synchronization | Done in draft 0.1.0 (§8) |
| Existing DAF models stay valid; every rule states where it applies and how severe it is | Done: no metamodel change, and rules run only on analysis inputs (`rules.json`) |
| Reference mappings reviewed against Dafrion and R3AKT pilot findings before finalizing | Reviewed against Dafrion (§10). **Open** until R3AKT#12 closes. |
| Research principles kept apart from project decisions | Done (§2, `origin` in `rules.json`) |

## 12. Open decisions

1. Approve, change or drop P1 and P2 (§4.2).
2. Whether `dTest` should also link to `dController`, so that tests trace to concepts and not only to application components.
3. Which end depends on which in `dApplicationConnectedWithApplication` (§4.3).
4. How long a platform keeps reading an older synchronization format after a breaking change (§9). Neither DigitalRust nor the pilots set this.

## References

- N. P. Suh and S.-H. Do, *Axiomatic Design of Software Systems*, CIRP Annals 49(1), 2000. <https://www.sciencedirect.com/science/article/pii/S0007850607629047>
- N. Sangal, E. Jordan, V. Sinha, D. Jackson, *Using Dependency Models to Manage Complex Software Architecture*, OOPSLA 2005. <https://www.oopsla.org/2005/ShowEvent87f1.html>
- E. Meng and D. Jackson, *What You See Is What It Does*, 2025. <https://arxiv.org/abs/2508.14511>
