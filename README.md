# Digital Architecture Framework
## Welcome!
Welcome to the repository for the DAF MDG (Model Driven Generation) technology for Sparx Enterprise Architect. This repository contains the metamodel, the MDG technology and the resources that support modeling with DAF in Sparx EA.

**Current version: DAF 7.0.0 Beta 7** — 78 concepts, 118 relationship types and 44 enumerations. See [What's new in DAF 7.0](#whats-new-in-daf-70). To migrate existing models, see [MIGRATION.md](MIGRATION.md).

## About
The Digital Architecture Framework (DAF) is a set of modeling tools for Digital Engineering.
Its metamodel describes a modeling language that defines the notation for all elements used in the different stages of an organization's life cycle to support the concept of Digital Engineering (DE), from the requirement to the application.
![image](https://github.com/FreeTAKTeam/DigitalArchitectureFramework/assets/60719165/47281215-ca1e-45f1-8020-1885955156ab)
The DAF metamodel can be supported by frameworks in any language with good object orientation support.
An example is [DigitalPy](https://github.com/FreeTAKTeam/DigitalPy).

The full manual is [Docs/Digital Architecture Framework.docx](Docs/Digital%20Architecture%20Framework.docx) ([PDF](Docs/Digital%20Architecture%20Framework.pdf)). It describes the concepts, layers, domains and viewpoints, and lists every stereotype, tagged value, relationship, enumeration and model check.

# What's new in DAF 7.0
DAF 7.0 is a major release: it changes datatypes, renames relationships and adds concepts. Models created with DAF 6.x must be migrated. The changes are tracked in [issue #4](https://github.com/FreeTAKTeam/DigitalArchitectureFramework/issues/4) and, for the Beta, [issue #5](https://github.com/FreeTAKTeam/DigitalArchitectureFramework/issues/5).

**No invented values.** An absent value now stays unknown.
* Money, volume and duration properties use the new Quantity value type and are optional, for example `dCapability.Cost`, `dRole.FTEs`, `dOrganizationUnit.HeadCount`, `dInitiative.EstimatedTotalCost`, `dProduct.Price` and `dMeasurementIndicator.CurrentLevel`.
* Only 31 properties are required; all others are `0..1` or `0..*`. Optional properties have no default value, so a model, or an LLM filling it, never inherits a value nobody assessed.
* Every property has a description that says what it holds, its format or unit with an example, and what an empty value means.
* `RetireDate` is a `Date`, `0..1`, on all five concepts that have it. All JSON Schema facets are optional.
* `dInitiative.InitiativeDuration` is a `Duration`, and `dInitiative.Benefit` is removed. `dRisk.likelihood` is an optional `Int32` from 1 to 100.

**New concepts and types.**
| Concept | Purpose |
|---|---|
| Quantity (`dQuantityValue`) | A value with a unit: `amount` (Decimal), `unit` (ISO 4217 currency or UCUM code), `per`, `basis`, `asOf` and `kind` (Actual, Estimate, Assumption). |
| Cost Period (`dCostPeriod`) | All spend in DAF: the cost of an initiative, application, role, capability, product or resource in one period, or the budget cap of a program. `costNature` says Capex or Opex; `costFunction` says which income-statement line an operating cost lands on (cost of revenue, SG&A, R&D). |
| Revenue Period (`dRevenuePeriod`) | Revenue earned by a product (`dProductHasRevenuePeriod`) or a contract (`dContractHasRevenuePeriod`) in one period. |
| Financial Period (`dFinancialPeriod`) | An organisation unit's reported or planned results in one period: revenue, cost of revenue, operating and revenue-linked expense, investment income, invested assets and income tax. Linked by `dOrganizationUnitReportsFinancialPeriod`. |
| Contract (`dContract`) | Commercial terms: `pricingBasis` (`dPricingBasis`), `billableUnit`, `tariff`, `effectiveFrom`/`effectiveTo` and `renewal`. Linked to products and actors. |
| Rule (`dRule`) | A business rule: a precise condition or constraint, enforced at one point in an application. A stereotyped operation, with visibility package, of the `dController` that enforces it; the controller is the rule set. `RuleKind` (`dRuleKind`) says Production, Integrity, Derivation or Reaction, `Statement` holds the rule in plain language, and `SourceEvidence` and `Certainty` (`dRuleCertainty`) say whether it was modeled or found in existing code. See [Logic and business rules](#whats-new-in-daf-70). |

Cost and financial periods are elements linked by relationships, not property values, so each period can be traced, referenced and compared. A financial period includes the cost and revenue periods that land in its organisation unit's books (`dFinancialPeriodIncludesCostPeriod`, `dFinancialPeriodIncludesRevenuePeriod`), so every figure can be traced to its source and is never added twice. It holds the income-statement lines (revenue, cost of revenue, operating expense, depreciation, interest, tax) and the cash line `capitalExpenditure`; subtotals such as gross margin, EBITDA, EBIT, net income and free cash flow are derived, never stored. A program's budget periods are caps and are never included. `dRole.CostRate` holds the cost per FTE, a rate rather than spend, and a contract's `tariff` can have several price components.

**Assets and depreciation.** Resources and applications can be capitalised assets, with `inServiceDate`, `usefulLife` and `depreciationMethod`. Their Capex is recorded as cost periods; the depreciation schedule is derived from it and is not stored.

M3 gains the primitive types `Decimal` and `Duration` (ISO 8601, e.g. `P1M`), plus the new enumerations `dCostNature`, `dCostFunction`, `dCostScope`, `dDepreciationMethod`, `dEventType`, `dEventNature`, `dPricingBasis`, `dQuantityKind`, `dRuleKind` and `dRuleCertainty`.

**Events, KPIs and goals.**
* `dEvent` is both a trigger and an effect, with `eventType`, `nature`, `frequency`, `likelihood`, `startDate`, `endDate`, `duration` and `owner` (a `dRole`), all optional.
* Four relationships form the flow between events and processes: `dEventTriggersProcess`, `dProcessResultsInEvent`, `dProcessFlowsToProcess` and `dEventLeadsToEvent`.
* KPIs can improve or worsen other KPIs, a goal can target KPIs (`dGoalTargetsdMeasurementIndicator`), and `dActor.Count` holds a population.
* A goal's `Value_amount` is the baseline and `Value_Goal` the change from it; the target is their sum. The deadline is the latest `finishDate` of the goal's objectives, and an objective can carry its own `Value_Goal` milestone.

**Strategy and change (Beta).**
* Initiatives say what they change: `dInitiativeDeploysApplication`, `dInitiativeRetiresApplication`, `dInitiativeChangesProcess` and `dInitiativeChangesLogicalComponent`. `dInitiative.actualStartDate` and `actualFinishDate` record what happened against the plan.
* `dRoleStaffsService` (the role does the service's work) is separate from `dRoleConsumesService` (the role uses its output). `dRoleMaintainsApplication` and `dProcessControlsProcess` are new.
* Capability maturity is optional (absent means not assessed), and `dIncrement` members carry their order 0 to 5. `CapabilityLevel` is renamed `HierarchyLevel`. A capability's own cost periods hold only direct cost; its full cost is derived from its linked roles and applications, so `CostScope` is deprecated.
* Types are fixed: `dRisk.Severity` is an `Int32`, `dRole.DegreeOfUtilisation` a Quantity in %, yes/no fields are `Boolean`, and JSON size limits are `Int32`.

**Industry packs (Beta 5).**
* An industry pack is reference content for one industry, made of plain DAF instances. Packs are inspired by industry frameworks but do not copy them: every name and definition is rewritten and checked against the source. The first is telecom, with 9,973 elements (processes and services, applications and functions, data entities and model classes, capabilities and KPIs); see [packs/telecom/MAPPING.md](packs/telecom/MAPPING.md).
* Every element can say which pack supplied it and what it is inspired by: `DAFBase` gains the optional properties `pack` (the pack key, e.g. `tel`) and `inspiredBy` (a concept area, e.g. "process framework").
* `dApplicationAggregatesFunction` starts from `dLogicalAppComponent`, so it holds for logical and physical components alike, and a function can be part of several applications (`0..*`).

**Logic and business rules (Beta 6).**
DAF separates three kinds of logic and models each with its own concepts:

| Kind of logic | What it is | Modeled with |
|---|---|---|
| Process logic | The flow of a business process, usually across several applications. | `dBusinessProcess` and `dEvent`, linked by `dProcessFlowsToProcess`, `dEventTriggersProcess` and `dProcessResultsInEvent`. |
| Application logic | The coordination of modules or services inside one application. | `dController`, which implements a business use case (`dUseCaseisImplementedByController`) and governs views and model classes. |
| Business rule | A precise condition or constraint, enforced at one point in an application. | `dRule`, an operation of a `dController`. |

* The new concept `dRule` (Rule) is a stereotyped operation, with visibility package, of the `dController` that enforces it; the controller is the rule set. The rule's statement can be passed to an LLM to generate its implementation, one rule at a time.
* Its tagged values are `RuleKind` (`dRuleKind`: Production, Integrity, Derivation or Reaction, the OMG rule categories), `Statement`, `SourceEvidence` (where a rule was found in existing code) and `Certainty` (`dRuleCertainty`: Explicit or Inferred). Inputs and result are the operation's own parameters and return type.
* Rule is on the Model page of the Digital Engineering toolbox, after Controller.
* The manual's new section "Logic in DAF" explains the three kinds of logic, the rule kinds with examples, how to model controllers and rules, and how to record rules found in existing code.

**Action Key properties (Beta 7).**
* The Action Key relationship (`dActionKey`) between two controllers, or between a view and a controller, gains `action`, `method`, `context`, `config` and `decorator`. They say which action the key triggers, which operation it calls, the context it is valid in, the configuration that defines it, and a decorator such as REST that exposes it as a service.
* Each one is mandatory but may be empty. A Beta 6 model with action keys needs an empty string for each property it lacks; see [MIGRATION.md](MIGRATION.md), Part 6.

**Role names on association ends (Beta 7).**
* An association between two model classes keeps the role name of each end. The DAF UML vocabulary (`technology/rdf/DAF-uml.ttl`, version 1.1.0) gains `uml:sourceRole` and `uml:targetRole`, and the model exporter writes them when an end has a role name.
* Two associations between the same two classes can now be told apart, for example a task's owner and a task's creator.

**Icons and shape scripts (Beta 8 to Beta 10).**
* A new icon set covers all 78 element stereotypes. It keeps the DAF 6 metaphors on a 24 px grid with a 1.75 px stroke, and gives each of seven domains one colour. The icons are SVG (`Icons/DAF7/svg` with `currentColor` for Dafrion, `Icons/DAF7/svg-color` with the domain colour), plus the 16 × 16 BMP and PNG files that EA uses (`Icons/DAF7/ea`). See [Icons/DAF7/README.md](Icons/DAF7/README.md).
* Every element's shape script shows its type as the DAF 7 icon in the top-right corner, drawn with shape-script commands in the domain colour, no longer as an Image Library bitmap. The icon shows in every notation, including the Initiative, Product, Value Stream and Open API figures. Elements drawn as their icon show no corner icon: Role, Stakeholder, an actor whose `ActorType` is not a worker or partner (including an absent one), and Capability, Objective or Test in icon notation. Status flags, the composite marker and names are unchanged. Skill, API Response and the JSON Schema subset, element, type and data type classes gain a shape script (Beta 9).
* A business use case is drawn again as an ellipse with the business slash. A core use case (`isCore` = True, which replaces the DAF 5 stereotype `dBusinessUseCaseCore`) has a second slash (Beta 10).
* The shape scripts are kept in `shapescripts/DAF7`. `Icons/DAF7/build_icons.py` generates their icon parts and all the icon files from one source.

**Relationships and names.**
Every relationship end has a multiplicity, and ends that blocked realistic models are opened. Misspelled names are corrected:

| DAF 6.x | DAF 7.0 |
|---|---|
| `dApplicationComponentRealizesogicalComponent` | `dApplicationComponentRealizesLogicalComponent` |
| `dApplicationAgregatesFunction` | `dApplicationAggregatesFunction` |
| `dControllerControllsModel` | `dControllerControlsModel` |
| `dApplicationIRunsInNode` | `dApplicationRunsInNode` |
| `dRiskIRelatedToRisk` | `dRiskIsRelatedToRisk` |
| `dBusinessAreadHasCapability` | `dBusinessAreaHasCapability` |
| `dRole.#FTEs` | `dRole.FTEs` |
| `dCapability.CapabilityLevel` | `dCapability.HierarchyLevel` |
| `dInitiative.costProfile` (property) | `dInitiativeHasCostPeriod` (relationship) |
| `dProgram.budgetProfile` (property) | `dProgramHasBudgetPeriod` (relationship) |
| `dOrganizationUnit.financials` (property) | `dOrganizationUnitReportsFinancialPeriod` (relationship) |
| `dApplicationComponent.Cost`, `dCapability.Cost` | cost periods (`dApplicationComponentHasCostPeriod`, `dCapabilityHasCostPeriod`) |
| `dRole.Cost` | `dRole.CostRate` (a rate) or cost periods (`dRoleHasCostPeriod`) |

The properties `Likehood`, `MounthPath` and `plattform` are now `likelihood`, `MountPath` and `platform`. Duplicate enumerations are merged, `MimeTypes` holds generic IANA media types, and `ArchitectureType` adds `s390x` and `ppc64le`.

**Model checks.**
* Check 009 follows the metamodel direction. Check 002 reports elements still in status Proposed.
* Check 013 accepts components whose status is not set.
* Rules that name a renamed relationship accept both the 6.x and the 7.0 name until the model is migrated.

**MDG technology.**
* UML profile and MDG technology regenerated.
* Every stereotype appears on a toolbox page, and the new stereotypes have icons and shape scripts.
* The Strategic Planning toolbox has eight pages: Strategy, Portfolio, Finance and Operating Model, each with its relationships. Finance holds Org Unit, Financial Period, Cost Period, Revenue Period, Product, Contract and Role.
* The QuickLink carries the 7.0 rules.
* The semantic model [technology/rdf/DAF-semantic-model.ttl](technology/rdf/DAF-semantic-model.ttl) (RDF/OWL with SHACL shapes) is generated from the Sparx model.

# Folder Structure
* AddIns: Sparx EA add-ins, e.g. the Relationship Manager and the OAS generator.
* API: OpenAPI description of the DAF metamodel, generated from the semantic model.
* Checks: model validation rules for the EA Validator, organized by All, CIM, PIM and PSM.
* csv, excel: templates for importing model data into EA from CSV files.
* Diagrams: diagram type profiles used in the MDG.
* Docs: the DAF manual and supporting documentation of the metamodel.
* DocumentTemplates, HTML templates: templates for generating documents and HTML from EA models.
* EA searches, Queries: model searches and SQL queries.
* Icons, shapescripts: the DAF icons and the shape scripts for DAF elements. The DAF 7 icons are in `Icons/DAF7` and the DAF 7 shape scripts, one per stereotype, in `shapescripts/DAF7`. The other folders hold the DAF 6 originals.
* MatrixProfiles: relationship matrix profiles.
* Metamodel, Metamodel_json: the metamodel as XMI and as JSON schema (`DAFSchema.json`, generated from the semantic model).
* Model: the Sparx EA project that defines the metamodel used by the MDG.
* ModelWizardTemplate: model wizard templates.
* mts: MDG technology selector files.
* packs: industry packs, with the mapping from their source to DAF (`MAPPING.md`) and the pack as RDF (`telecom-pack-1.0.0.ttl`). `packs/tools` holds the pipeline that builds a pack: read-only extraction from EA, mapping, rephrasing by agents with a copy check, and writing into EA.
* patterns: predefined diagram patterns for quick modeling.
* profile: the DAF UML profile.
* profile_ecore: the Ecore variant of the DAF UML profile.
* quicklinker: the QuickLink definition of the metamodel, for creating only valid connections.
* referenceData: reference data and script groups used in the MDG.
* referenceModels: domain models converted into DAF-aligned ontologies (OWL with SHACL shapes), e.g. `filmology/filmology-2026.ttl`. `referenceModels/tools/chronos_xmi_to_owl.py` converts a Chronos XMI model; see [referenceModels/README.md](referenceModels/README.md).
* Repository Structure: the TOGAF-based catalog structure for an enterprise repository.
* technology: the DAF MDG technology file (`DAF.xml`) and, under `rdf`, the generated semantic model. `generate_schema_oas.py` regenerates the JSON schema and the OpenAPI description from the semantic model (Python with rdflib and PyYAML: `python technology/generate_schema_oas.py technology/rdf/DAF-semantic-model.ttl API/DigitalArchitectureFramework-OAS.yaml Metamodel_json/DAFSchema.json API/DigitalArchitectureFramework-OAS.yaml "7.0.0 Beta 7"`).
* test model: models for testing the metamodel and the MDG.
* toolboxes: the toolbox profiles, organized by role.
* VB scripts: scripts that automate tasks within EA, such as profile and semantic model generation.

# Getting Started
To get started with this MDG:

* Download `technology/DAF.xml` from the repository or from the [releases](https://github.com/FreeTAKTeam/DigitalArchitectureFramework/releases).
* In Sparx EA, open the Resources tab, right-click MDG Technologies > Model Technologies, select Import Technology and choose `DAF.xml`.
* Read the [DAF manual](Docs/Digital%20Architecture%20Framework.pdf) for the concepts and the [MDG documentation](https://sparxsystems.com/resources/user-guides/modeling/mdg-technologies.pdf) for working with MDG technologies.

# License
This project is licensed under the EPL License. See the LICENSE file for details.
