# Reference models

Domain models converted into ontologies aligned with DAF 7.0. Each ontology is a single Turtle file with OWL classes and properties, plus SHACL shapes for the same constraints. It imports the DAF semantic model (`https://freetakteam.github.io/DAF/ontology`, see [technology/rdf/DAF-semantic-model.ttl](../technology/rdf/DAF-semantic-model.ttl)).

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

## Mapping from Chronos to DAF

| Chronos (EA XMI) | Ontology |
|---|---|
| Class with `ChiNode` (including `ChiManyToMany` link classes) | `owl:Class` that is also an instance of `daf:dModelClass` (OWL 2 punning) |
| Attribute with `ChiValue` | `owl:DatatypeProperty`, instance of `daf:dValue`, named `<Class>_<attribute>` |
| Attribute with `ChiValueRef` | `owl:DatatypeProperty`, instance of `daf:dValueRef` |
| Association with `ChiAssociation` | one `owl:ObjectProperty` per navigable end, named `<FromClass>_<role>` or `<FromClass>_has<ToClass>`; `owl:inverseOf` when bi-directional. Each property carries `dafi:resolvedDAFType dafrel:dModelClassAssociatesModelClass` and `dafi:semanticDirectionReversed` (true when it runs from the EA target to the EA source) |
| Association between two model classes | a DAF `dModelClassAssociatesModelClass` link between the classes themselves: `<source> dafpred:dModelClassAssociatesModelClass <target>` plus the `_inverse` triple, as in the industry packs. Parallel associations between the same two classes give one link |
| Generalization | `rdfs:subClassOf` |
| Attribute bounds, association multiplicities | OWL cardinality restrictions on the class, and `sh:minCount` / `sh:maxCount` |
| `restrictions_match`, `restrictions_description` | `sh:pattern` (anchored) and `sh:message` |
| EA type `String`, `int`; untyped attributes | `xsd:string`, `xsd:integer`; untyped attributes are `xsd:string` (their Chronos `db_data_type` is `VARCHAR(255)`) |
| Package | `dafi:Package` individual; classes link to it with `dafi:containedInPackage` |
| Alias, Author, Status, Version | `dafi:sourceAlias`, `dafi:sourceAuthor`, `dafi:sourceStatus`, `dafi:sourceVersion` |
| Other Chronos tagged values (`display_value`, `input_type`, `db_data_type`, ...) | annotation properties in the `chi:` namespace (`https://freetakteam.github.io/DAF/referenceModels/chronos#`) |
| EA GUIDs | `dafm:eaGuid` |

The object properties are deliberately not sub-properties of `dafpred:dModelClassAssociatesModelClass`. That predicate's domain and range are `daf:dModelClass`, so every movie, genre or user linked through them would be inferred to be a model class. The DAF link is stated between the classes (the model level), and the object properties relate the instances.

Not converted: diagrams, the per-object audit tags (`created`, `creator`, `last_editor`, `modified`, `rsa_guid`) and the `ChiBase` stereotype, which only carries those audit tags.
## Regenerating

The converter has no dependencies beyond Python 3:

```powershell
python referenceModels/tools/chronos_xmi_to_owl.py <path>/Filmology2026.xmi.xml referenceModels/filmology/filmology-2026.ttl --name filmology --title "Filmology reference model 2026"
```

It prints the counts above, and a warning for anything it could not map.
