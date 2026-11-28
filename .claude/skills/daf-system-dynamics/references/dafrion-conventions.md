# Dafrion conventions for the DAF dynamics model

Facts below were true on 2026-10-26. Check them against the Dafrion repo
(`~/Documents/Dafrion`, branch `main`) before relying on them; the repo's own
`models/dynamics/daf/README.md` and `CHANGELOG.md` win over this file.

## Where things live

- Foundation: `models/dynamics/daf/versions/<semver>/` (immutable once published).
- Unversioned local work: `models/dynamics/daf/development/`.
- Reviews for Codex: `models/dynamics/daf/reviews/<version-or-commit>-claude-review.md`
  (outside `versions/` so manifests stay valid).
- DAF semantics: `models/metamodels/daf/<release>/` (`daf.ttl`, `daf-shapes.ttl`,
  `daf-rules.ttl`, `inventory.json`). Current release 6.5.1. 0.1.0 counted 73 model
  target classes and 92 relationship target types in the shapes.
- 0.1.0 `foundation-contracts.txt` defines interaction contracts F01–F14 and the S/I/H/G
  legend. New mechanisms say which contract they implement.

## Authority

- DAF owns element identity, types, properties, relationships and constraints.
- Existing SPARQL profiles and Rust code own assessment arithmetic (e.g. capability
  maturity). Reference them; never duplicate them as a second editable master.
- XMILE owns new dynamic mechanisms: stocks, flows, transitions, delays, feedback.
- Simlin consumes the model; its native representation is not a source of truth.

## Stages

1. Foundation: type-level contracts, equations, units, evidence, feedback policies.
2. Use cases: enterprise identities, observations and bindings against an exact
   foundation version and manifest hash (e.g. Eurocom; its knowledge lives in the
   `twin-eurocom` memory bank, not here).
3. Experiments: vary declared inputs only, against fixed foundation and use-case versions.
   Never change equations to reach a target.

## Versioning

- New snapshot directory for any definition or binding change; never edit a released one.
- Patch: docs/metadata only. Minor: additive reviewed mechanisms. Major: incompatible
  equation, binding or meaning change. Pre-1.0 is experimental; describe every semantic change.
- Update `CHANGELOG.md`, manifest checksums, provenance and the exact DAF source commit.

## XMILE and Simlin

- Format: OASIS XMILE 1.0; validate against the official XSD.
- Engine: Simlin (github.com/bpowers/simlin), Python binding pysimlin (0.8.5 used so far).
  A change is not done until the model imports and runs in Simlin with zero issues,
  including zero unit warnings.
- Edit XMILE as text. Simlin re-save and `@simlin/mcp` edits drop group docs, text boxes,
  header metadata, `run="false"` and comments; stella-mcp rewrites the header. Use those
  tools only on scratch copies (e.g. `dryRun` previews, loop listing, quick runs).
- `@simlin/mcp` upserts replace the whole variable (attributes such as `nonNegative` can
  be lost) and accepts unit mismatches; re-check after any tool-assisted edit.
- Simlin's loop-polarity reporting has known issues with some threshold/delay loops
  (upstream issue drafts in `models/dynamics/daf/upstream-issues/`). Derive polarity from
  link signs as well; do not accept a tool label alone.
- Before using a builtin (`DELAYN`, `SMTHN`, `DELAY`, `SAFEDIV`, graphical functions,
  arrays), confirm Simlin supports it on a scratch model; otherwise write the explicit
  stock-flow structure.
- Units: declare a `<model_units>` set; use DAF-meaningful unit names (FTE, work_item,
  currency, month). Dimensionless effects use `dmnl`.
- Every variable carries a `<doc>`: meaning, unit rationale, DAF binding (type/property/
  relationship), status (S/I/H/G), and for ports the allowed range.
- Use `<group>` per F-contract/sector so the sub-system diagram falls out of the file.
- Unbound inputs are explicit ports with docs, never enterprise defaults.

## Running checks

Use an existing Python 3.12 environment with pysimlin; do not install packages or call
live services from tests. Reproduce with the commands in the version or development
README (e.g. `python -B run_review_tests.py`). Record tool versions with results.
