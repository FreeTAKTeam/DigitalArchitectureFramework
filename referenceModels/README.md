# Reference models

Domain models converted into DAF 7 ontologies. Each ontology is a single Turtle file with OWL classes and properties, plus SHACL shapes for the same constraints. It imports the DAF semantic model (`https://freetakteam.github.io/DAF/ontology`, see [technology/rdf/DAF-semantic-model.ttl](../technology/rdf/DAF-semantic-model.ttl)) and uses only DAF 7, UML (`DAF-uml.ttl`), OWL, SHACL and Dublin Core terms. Nothing from the source profile is kept: no source namespace, stereotype names or source-generated identifiers.

| Model | File | Source |
|---|---|---|
| Filmology 2026 | [filmology/filmology-2026.ttl](filmology/filmology-2026.ttl) | `Filmology2026.xmi.xml`, a Chronos test model (EA XMI 2.1, Chronos profile 4.9.1) |

## Filmology 2026

A film catalogue: movies, people (actors, directors), genres, languages, release dates and posters, with two API request/response sets and the wcmf framework tables (users, roles, locks, translations).

| Content | Count |
|---|---|
| Model classes (`daf:dModelClass`) | 30 |
| Values (`daf:dValue`) | 39 |
| Value refs (`daf:dValueRef`) | 5 |
| Object properties (associations) | 23 |
| DAF links (`dModelClassAssociatesModelClass`) | 16 |
| Generalizations (`rdfs:subClassOf`) | 12 |
| Packages | 18 |

Namespace: `https://freetakteam.github.io/DAF/referenceModels/filmology#` (prefix `m:`), shapes under `.../filmology/shape#`.

**To review:** DAF 7 requires every value ref to name the value it references (`dafp:dValueRef__reference_value`). The source names only the referenced class (Movie, and Director for `Film.Director`), so the five targets in [filmology/reference-values.json](filmology/reference-values.json) were chosen from the attribute names and descriptions. `Film.Titel` is confirmed; the other four are still to review:

| Value ref | References | Basis |
|---|---|---|
| `Film.Titel` | `EntityBaseExtended.name` | confirmed: a movie's name is its title (`name` is inherited by Movie) |
| `Film.lenght` | `Movie.runtime` | both are the film's length |
| `Film.Director` | `EntityBaseExtended.name` | the Director's name, inherited through Person |
| `Film.Nation` | `Movie.country` | both are the country |
| `Film.FilmType` | `Movie.genre` | the film type read as the genre |

The converter checks that each target is a value of the referenced class or one of its superclasses.

## Mapping from Chronos to DAF 7

Model structure:

| Chronos (EA XMI) | Ontology |
|---|---|
| Class with the node stereotype (including many-to-many link classes) | `owl:Class` that is also an instance of `daf:dModelClass` (OWL 2 punning) |
| Attribute with the value stereotype | `owl:DatatypeProperty`, instance of `daf:dValue`, named `<Class>_<attribute>` |
| Attribute with the value-ref stereotype | `owl:DatatypeProperty`, instance of `daf:dValueRef` |
| Association | one `owl:ObjectProperty` per navigable end, named `<FromClass>_<role>` or `<FromClass>_has<ToClass>`; `owl:inverseOf` when bi-directional. Each property carries `dafi:resolvedDAFType dafrel:dModelClassAssociatesModelClass`, `dafi:semanticDirectionReversed` (true when it runs from the EA target to the EA source) and `dafm:aggregation` (`composite` or `shared`, when the domain class is the whole) |
| Association between two model classes | a DAF `dModelClassAssociatesModelClass` link between the classes themselves: `<source> dafpred:dModelClassAssociatesModelClass <target>` plus the `_inverse` triple, as in the industry packs. Parallel associations between the same two classes give one link |
| Generalization | `rdfs:subClassOf` |
| Attribute bounds, association multiplicities | OWL cardinality restrictions on the class, and `sh:minCount` / `sh:maxCount` |
| EA type `String`, `int`; untyped attributes | `xsd:string`, `xsd:integer`; untyped attributes are `xsd:string` (their `db_data_type` is `VARCHAR(255)`) |
| Package | `dafi:Package` with label, `dafm:eaGuid`, `dcterms:description` and parent; classes link to it with `dafi:containedInPackage` |

Element fields and tagged values, written the way the DAF RDF exporter ([VB scripts/DAF_model_RDF_Exporter.vbs](../VB%20scripts/DAF_model_RDF_Exporter.vbs)) writes them:

| Source | DAF 7 property |
|---|---|
| EA GUID | `dafp:id` (lowercase, no braces) and `dafm:eaGuid` |
| Name, notes, scope | `dafp:name`, `dafp:notes`, `dafp:visibility`; `dafp:stereotype` is `dModelClass`, `dValue` or `dValueRef` and `dafp:modelType` is `Class` or `Attribute` |
| Tags Author, Status, Version | `dafp:author`, `dafp:status`, `dafp:version` (EA fields when the tag is empty) |
| Tags creator, last_editor | `dafp:createdBy`, `dafp:modifiedBy` |
| Tags created, modified | `dafp:createdAt`, `dafp:modifiedAt` (EA dates when the tag is empty) |
| EA phase, complexity | `dafp:phase`, `dafp:complexity` |
| Abstract | `uml:isAbstract` |
| Attribute initial value | `uml:defaultValue`, and `sh:defaultValue` in the shape |
| Node tags `display_value`, `initparams`, `is_searchable`, `orderby`, `pk_name`, `table_name`, `child_order`, `is_soap`, `parent_order` | `dafp:dModelClass__<tag>` (`is_searchable`, `is_soap` as `xsd:boolean`) |
| Value tags `app_data_type`, `db_data_type`, `display_type`, `input_type`, `is_editable`, `column_name`, `restrictions_match`, `restrictions_not_match`, `restrictions_description` | `dafp:dValue__<tag>` (`is_editable` as `xsd:boolean`); `restrictions_match` and `restrictions_description` also become `sh:pattern` (anchored) and `sh:message` |
| (no source value) | `dafp:dModelClass___metatype "Model Class"`, mandatory in DAF 7; the DAF MDG default |
| Value-ref target (`--reference-values` file) | `dafp:dValueRef__reference_value` |

Not converted:
- Tags declared but never filled in.
- Alias tags and EA keywords: their values are source-generated identifiers.
- `reference_type`, a reference to a class rather than a value, so it doesn't fit `dafp:dValueRef__reference_value`.
- `rsa_guid`, which has no DAF 7 property.
- Package tags, because packages carry no DAF properties.
- Diagrams.

The converter prints the exact counts.

The object properties are deliberately not sub-properties of `dafpred:dModelClassAssociatesModelClass`. That predicate's domain and range are `daf:dModelClass`, so every movie, genre or user linked through them would be inferred to be a model class. The DAF link is stated between the classes (the model level), and the object properties relate the instances.

## Regenerating

The converter has no dependencies beyond Python 3:

```powershell
python referenceModels/tools/chronos_xmi_to_owl.py <path>/Filmology2026.xmi.xml referenceModels/filmology/filmology-2026.ttl --name filmology --title "Filmology reference model 2026" --reference-values referenceModels/filmology/reference-values.json
```

It prints the counts, every tagged value written per DAF 7 property, everything not converted, and a warning for anything it could not map.
