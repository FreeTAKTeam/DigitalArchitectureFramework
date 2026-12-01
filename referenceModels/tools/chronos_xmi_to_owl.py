"""Convert a Chronos (EA XMI 2.1) domain model into a DAF 7 ontology (OWL + SHACL, Turtle).

Usage:
    python chronos_xmi_to_owl.py <model.xmi.xml> <out.ttl> --name <slug> --title <title>

Every Chronos construct is converted to DAF 7. Nothing Chronos-specific is kept: no Chronos
namespace, stereotype names or Chronos-generated identifiers appear in the output.

    ChiNode (and ChiManyToMany) class -> owl:Class, also an instance of daf:dModelClass (punning)
    ChiValue / ChiValueRef attribute  -> owl:DatatypeProperty, also daf:dValue / daf:dValueRef
    ChiAssociation                    -> owl:ObjectProperty per navigable end, plus a
                                         dafpred:dModelClassAssociatesModelClass link between the classes
    Generalization                    -> rdfs:subClassOf
    Package                           -> dafi:Package (label, EA GUID, description, parent)

Element and attribute fields and tagged values go to the DAF 7 properties, the way the DAF RDF
exporter (VB scripts/DAF_model_RDF_Exporter.vbs) writes them:
    GUID -> dafp:id (lowercase, no braces) and dafm:eaGuid; name -> dafp:name; notes -> dafp:notes;
    Author, Status, Version, Alias -> dafp:author, dafp:status, dafp:version, dafp:alias;
    creator, last_editor -> dafp:createdBy, dafp:modifiedBy; created, modified -> dafp:createdAt,
    dafp:modifiedAt (falling back to the EA dates); phase, complexity, visibility -> dafp:*;
    abstract -> uml:isAbstract; initial value -> uml:defaultValue and sh:defaultValue;
    Chronos node tags -> dafp:dModelClass__<tag>; Chronos value tags -> dafp:dValue__<tag>.
Values that are Chronos-generated identifiers (Chi..., ChiNode:n) and tags with no DAF 7 property
(rsa_guid, reference_type, keywords) are dropped and listed in the run report.

No third-party dependencies: the Turtle is written directly.
"""
import argparse
import collections
import datetime
import html
import json
import re
import sys
import xml.etree.ElementTree as ET

XMI = "{http://schema.omg.org/spec/XMI/2.1}"
CHRONOS_NS = "http://www.sparxsystems.com/profiles/Chronos/"
CUSTOM_NS = "http://www.sparxsystems.com/profiles/thecustomprofile/"
DAF_VERSION = "7.0.0 Beta 7"
CONVERTER_VERSION = "2.0.0"
ASSOC_REL = "dafrel:dModelClassAssociatesModelClass"
ASSOC_PRED = "dafpred:dModelClassAssociatesModelClass"

# Tagged values that map onto DAF 7 base properties (daf:DAFBase), by lowercase tag name.
BASE_TAGS = {"alias": "dafp:alias", "author": "dafp:author", "status": "dafp:status",
             "version": "dafp:version", "creator": "dafp:createdBy", "last_editor": "dafp:modifiedBy",
             "created": "dafp:createdAt", "modified": "dafp:modifiedAt"}
DATETIME_PROPS = {"dafp:createdAt", "dafp:modifiedAt"}
# Chronos tags with a dedicated DAF 7 property: tag -> (property, datatype).
MODELCLASS_TAGS = {t: (f"dafp:dModelClass__{t}", "boolean" if t in ("is_searchable", "is_soap") else "string")
                   for t in ("child_order", "display_value", "initparams", "is_searchable", "is_soap",
                             "orderby", "parent_order", "pk_name", "table_name")}
VALUE_TAGS = {t: (f"dafp:dValue__{t}", "boolean" if t == "is_editable" else "string")
              for t in ("app_data_type", "db_data_type", "is_editable", "input_type", "display_type",
                        "restrictions_match", "restrictions_not_match", "restrictions_description",
                        "column_name")}
CHRONOS_ID = re.compile(r"Chi[A-Z0-9]")
XSD_BY_EA_TYPE = {"string": "xsd:string", "int": "xsd:integer", "integer": "xsd:integer",
                  "boolean": "xsd:boolean", "date": "xsd:date", "datetime": "xsd:dateTime",
                  "float": "xsd:decimal", "double": "xsd:double", "long": "xsd:long"}


def lit(value):
    s = str(value)
    s = (s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
          .replace("\r", "\\r").replace("\t", "\\t"))
    return f'"{s}"'


def local(name):
    """Safe Turtle local name: letters, digits, underscore; never starts with a digit."""
    parts = re.split(r"[^A-Za-z0-9]+", name.strip())
    out = parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:] if p)
    if not out:
        out = "unnamed"
    if out[0].isdigit():
        out = "_" + out
    return out


def guid(xmi_id):
    """EAID_871EEEEC_08BA_4c0b_B402_C23E06032D8E -> {871EEEEC-08BA-4c0b-B402-C23E06032D8E}"""
    m = re.match(r"EA(?:ID|PK)_([0-9A-Fa-f]{8})_([0-9A-Fa-f]{4})_([0-9A-Fa-f]{4})_([0-9A-Fa-f]{4})_([0-9A-Fa-f]{12})$", xmi_id or "")
    return "{" + "-".join(m.groups()) + "}" if m else None


def dafp_id(ea_guid):
    return ea_guid.strip("{}").lower() if ea_guid else None


def tag_value(raw):
    return (raw or "").split("#NOTES#")[0].strip()


def clean_doc(raw):
    if not raw:
        return None
    s = re.sub(r"<br\s*/?>", "\n", raw, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = "\n".join(line.strip() for line in s.splitlines()).strip()
    return None if s in ("", "?") else s


def ea_datetime(raw):
    try:
        return datetime.datetime.strptime(raw.strip(), "%Y-%m-%d %H:%M:%S").isoformat()
    except (AttributeError, TypeError, ValueError):
        return None


def typed(value, datatype):
    """Literal for a DAF property; None when the value does not fit the datatype."""
    if datatype == "boolean":
        v = value.strip().lower()
        return v if v in ("true", "false") else None
    if datatype == "dateTime":
        iso = ea_datetime(value)
        return f"{lit(iso)}^^xsd:dateTime" if iso else None
    return lit(value)


class Model:
    def __init__(self, path):
        self.root = ET.parse(path).getroot()
        self.uml = self.root.find("{http://schema.omg.org/spec/UML/2.1}Model")
        ext = self.root.find(XMI + "Extension")
        self.ext_elements = {e.get(XMI + "idref"): e for e in ext.find("elements")}
        self.ext_connectors = {c.get(XMI + "idref"): c for c in ext.find("connectors")}
        self.ext_attributes = {}
        for e in ext.find("elements"):
            attrs = e.find("attributes")
            if attrs is not None:
                for a in attrs:
                    self.ext_attributes[a.get(XMI + "idref")] = a
        # Stereotype applications, keyed by base element id.
        self.stereotypes = collections.defaultdict(list)
        for el in self.root.iter():
            tag = el.tag
            if tag.startswith("{" + CHRONOS_NS) or tag.startswith("{" + CUSTOM_NS):
                base = next((v for k, v in el.attrib.items() if k.startswith("base_")), None)
                if base and tag.startswith("{" + CHRONOS_NS):
                    self.stereotypes[base].append(tag.split("}")[1])

        self.packages = []   # (id, name, parent_id)
        self.classes = []    # (id, name, package_id, uml element)
        self.associations = []
        self._walk(self.uml, None)

    def _walk(self, node, pkg_id):
        for child in node:
            if child.tag != "packagedElement":
                continue
            kind = child.get(XMI + "type")
            cid = child.get(XMI + "id")
            if kind == "uml:Package":
                self.packages.append((cid, child.get("name"), pkg_id))
                self._walk(child, cid)
            elif kind == "uml:Class":
                self.classes.append((cid, child.get("name"), pkg_id, child))
            elif kind == "uml:Association":
                self.associations.append(child)


def tags_of(node):
    out = []
    tags = node.find("tags") if node is not None else None
    if tags is not None:
        for t in tags:
            out.append((t.get("name") or "", tag_value(t.get("value"))))
    return out


class Writer:
    def __init__(self):
        self.blocks = []

    def subject(self, subj, pairs):
        pairs = [(p, o) for p, o in pairs if o is not None]
        if not pairs:
            return
        lines = [subj]
        for i, (p, o) in enumerate(pairs):
            end = " ." if i == len(pairs) - 1 else " ;"
            lines.append(f"    {p} {o}{end}")
        self.blocks.append("\n".join(lines))

    def raw(self, text):
        self.blocks.append(text)

    def heading(self, text):
        bar = "# " + "-" * 69
        self.blocks.append(f"{bar}\n# {text}\n{bar}")


def multiplicity(raw):
    """'0..*' -> (0, None); '1..1' / '1' -> (1, 1); None -> (None, None)."""
    if not raw:
        return None, None
    lo, _, hi = raw.partition("..")
    hi = hi or lo
    to_int = lambda v: None if v in ("*", "-1", "") else int(v)
    return to_int(lo), to_int(hi)


def cardinality_restriction(prop, lo, hi, on_class=None):
    q = on_class is not None
    def axiom(kind, n):
        kind = ("owl:qualified" + kind[4].upper() + kind[5:]) if q else kind
        extra = f" ; owl:onClass {on_class}" if q else ""
        return f"[ a owl:Restriction ; owl:onProperty {prop} ; {kind} {lit(n)}^^xsd:nonNegativeInteger{extra} ]"
    if lo is not None and lo == hi:
        return [axiom("owl:cardinality", lo)]
    out = []
    if lo:
        out.append(axiom("owl:minCardinality", lo))
    if hi is not None:
        out.append(axiom("owl:maxCardinality", hi))
    return out


class Report:
    def __init__(self):
        self.stats = collections.Counter()
        self.mapped = collections.Counter()      # DAF property -> values written
        self.dropped = collections.Counter()     # reason -> values dropped
        self.warnings = []


def map_tags(tags, specific, report, owner):
    """Tagged values -> list of (DAF property, literal). Unmapped ones are recorded in the report."""
    pairs, seen = [], set()
    for name, value in tags:
        key = name.lower()
        if not value:
            continue  # declared but never filled in
        if key in BASE_TAGS:
            prop = BASE_TAGS[key]
            datatype = "dateTime" if prop in DATETIME_PROPS else "string"
        elif key in specific:
            prop, datatype = specific[key]
        else:
            report.dropped[f"tag '{name}' (no DAF 7 property)"] += 1
            continue
        if CHRONOS_ID.search(value):
            report.dropped[f"tag '{name}' (Chronos-generated identifier)"] += 1
            continue
        if prop in seen:
            continue
        literal = typed(value, datatype)
        if literal is None:
            report.warnings.append(f"{owner}: tag {name}={value!r} is not a valid {datatype}; dropped")
            report.dropped[f"tag '{name}' (invalid {datatype})"] += 1
            continue
        seen.add(prop)
        pairs.append((prop, literal))
        report.mapped[prop] += 1
    return pairs


def convert(path, slug, title, reference_values=None):
    reference_values = reference_values or {}
    m = Model(path)
    rep = Report()
    ns = f"https://freetakteam.github.io/DAF/referenceModels/{slug}#"
    onto_iri = f"https://freetakteam.github.io/DAF/referenceModels/{slug}"
    w = Writer()

    prefixes = [
        ("rdf", "http://www.w3.org/1999/02/22-rdf-syntax-ns#"),
        ("rdfs", "http://www.w3.org/2000/01/rdf-schema#"),
        ("owl", "http://www.w3.org/2002/07/owl#"),
        ("xsd", "http://www.w3.org/2001/XMLSchema#"),
        ("sh", "http://www.w3.org/ns/shacl#"),
        ("dcterms", "http://purl.org/dc/terms/"),
        ("daf", "https://freetakteam.github.io/DAF/model#"),
        ("dafp", "https://freetakteam.github.io/DAF/property#"),
        ("dafm", "https://freetakteam.github.io/DAF/metamodel#"),
        ("dafi", "https://freetakteam.github.io/DAF/instance#"),
        ("dafrel", "https://freetakteam.github.io/DAF/relationship#"),
        ("dafpred", "https://freetakteam.github.io/DAF/predicate#"),
        ("uml", "https://freetakteam.github.io/DAF/uml#"),
        ("m", ns),
        ("mshape", f"https://freetakteam.github.io/DAF/referenceModels/{slug}/shape#"),
    ]
    w.raw("\n".join(f"@prefix {p + ':':<9} <{iri}> ." for p, iri in prefixes))

    # ---- IRIs -----------------------------------------------------------------
    pkg_iri, used = {}, set()
    for pid, pname, _ in m.packages:
        name = f"package_{local(pname)}"
        if name in used:
            name = f"{name}_{pid[-12:]}"
        used.add(name)
        pkg_iri[pid] = f"m:{name}"
    class_iri, used = {}, set()
    for cid, cname, _, _ in m.classes:
        name = local(cname)
        if name in used:
            rep.warnings.append(f"duplicate class name {cname!r}; suffixed with its id")
            name = f"{name}_{cid[-12:]}"
        used.add(name)
        class_iri[cid] = f"m:{name}"
    prop_used = set()

    def prop_name(base):
        name, n = base, 2
        while name in prop_used:
            name, n = f"{base}_{n}", n + 1
        prop_used.add(name)
        return f"m:{name}"

    # ---- ontology header ------------------------------------------------------------
    w.subject(f"<{onto_iri}>", [
        ("a", "owl:Ontology"),
        ("owl:imports", "<https://freetakteam.github.io/DAF/ontology>"),
        ("owl:versionInfo", lit(DAF_VERSION)),
        ("dcterms:title", lit(title)),
        ("dcterms:description", lit(
            "DAF 7 domain ontology converted from a Chronos UML model (Enterprise Architect XMI 2.1). "
            "Classes are DAF model classes (dModelClass), attributes are DAF values (dValue, dValueRef), "
            "and associations are DAF dModelClassAssociatesModelClass links.")),
        ("dcterms:source", lit(path.replace("\\", "/").split("/")[-1])),
        ("dcterms:created", lit(datetime.datetime.now().replace(microsecond=0).isoformat()) + "^^xsd:dateTime"),
        ("dafi:dafVersion", lit(DAF_VERSION)),
        ("dafi:exporterVersion", lit(CONVERTER_VERSION)),
        ("dafi:sourceProfile", lit("Chronos")),
        ("dafi:rootPackage", pkg_iri.get(m.packages[0][0]) if m.packages else None),
    ])

    # Only the dafi provenance vocabulary is declared here; dafp, dafm and uml come from the import.
    w.raw('dafi:Package a owl:Class ; rdfs:label "Model package" .\n' + "\n".join(
        f"dafi:{p} a owl:AnnotationProperty ." for p in (
            "rootPackage", "parentPackage", "containedInPackage", "dafVersion", "exporterVersion",
            "sourceProfile", "sourceElementType", "sourceConnectorType", "sourceConnectorName",
            "sourceDirection", "resolvedDAFType", "semanticDirectionReversed")))

    # ---- packages ---------------------------------------------------------------
    w.heading("Packages")
    for pid, pname, parent in m.packages:
        ext = m.ext_elements.get(pid)
        props = ext.find("properties") if ext is not None else None
        doc = clean_doc(props.get("documentation")) if props is not None else None
        for name, value in tags_of(ext):
            if value:
                rep.dropped[f"package tag '{name}' (packages carry no DAF properties)"] += 1
        w.subject(pkg_iri[pid], [
            ("a", "dafi:Package"),
            ("rdfs:label", lit(pname)),
            ("dafm:eaGuid", lit(guid(pid))),
            ("dcterms:description", lit(doc) if doc else None),
            ("dafi:parentPackage", pkg_iri.get(parent)),
        ])
        rep.stats["packages"] += 1

    # ---- attributes (values) and generalizations ---------------------------------
    shapes = {cid: [] for cid, *_ in m.classes}
    restrictions = {cid: [] for cid, *_ in m.classes}
    supers = {cid: [] for cid, *_ in m.classes}
    attr_blocks = []
    attr_iri = {}      # "Class.attribute" -> property IRI
    value_refs = []    # ("Class.attribute", pairs, reference_type)
    for cid, cname, pkg, el in m.classes:
        for g in el.findall("generalization"):
            if g.get("general") in class_iri:
                supers[cid].append(class_iri[g.get("general")])
                rep.stats["subClassOf"] += 1
            else:
                rep.warnings.append(f"{cname}: generalization target {g.get('general')} not in model")

        for a in el.findall("ownedAttribute"):
            if a.get("association"):
                continue  # association end, handled with the associations
            aid, aname = a.get(XMI + "id"), a.get("name")
            ext = m.ext_attributes.get(aid)
            stereos = m.stereotypes.get(aid, [])
            is_ref = "ChiValueRef" in stereos
            if not is_ref and "ChiValue" not in stereos:
                rep.warnings.append(f"{cname}.{aname}: no ChiValue/ChiValueRef stereotype, mapped as dValue")
            daf_stereo = "dValueRef" if is_ref else "dValue"
            ea_type = ext.find("properties").get("type") if ext is not None else None
            if not ea_type:
                t = a.find("type")
                ea_type = None if t is None else t.get(XMI + "idref", "").replace("EAJava_", "")
            xsd = XSD_BY_EA_TYPE.get((ea_type or "").lower(), "xsd:string")
            p = prop_name(f"{local(cname)}_{local(aname)}")
            rep.stats[daf_stereo] += 1

            model = ext.find("model") if ext is not None else None
            ea_guid = model.get("ea_guid") if model is not None else guid(aid)
            d = ext.find("documentation") if ext is not None else None
            doc = clean_doc(d.get("value")) if d is not None else None
            ini = ext.find("initial") if ext is not None else None
            default = ini.get("body") if ini is not None and ini.get("body") else None
            scope = ext.get("scope") if ext is not None else None

            pairs = [("a", f"owl:DatatypeProperty, daf:{daf_stereo}"),
                     ("rdfs:label", lit(aname)), ("rdfs:domain", class_iri[cid]), ("rdfs:range", xsd),
                     ("rdfs:comment", lit(doc) if doc else None),
                     ("dafp:id", lit(dafp_id(ea_guid))), ("dafp:name", lit(aname)),
                     ("dafp:stereotype", lit(daf_stereo)), ("dafp:modelType", lit("Attribute")),
                     ("dafp:notes", lit(doc) if doc else None),
                     ("dafp:visibility", lit(scope) if scope else None),
                     ("uml:defaultValue", lit(default) if default else None)]
            tag_pairs = map_tags(tags_of(ext), VALUE_TAGS, rep, f"{cname}.{aname}")
            pairs += tag_pairs
            pairs += [("dafi:sourceElementType", lit("Attribute")), ("dafm:eaGuid", lit(ea_guid))]
            attr_blocks.append((p, pairs))
            attr_iri[f"{cname.strip()}.{aname}"] = p
            if is_ref:
                ref_type = next((v for k, v in tags_of(ext) if k == "reference_type"), "")
                value_refs.append((f"{cname.strip()}.{aname}", pairs, ref_type))

            lo, hi = 1, 1
            b = ext.find("bounds") if ext is not None else None
            if b is not None:
                lo = int(b.get("lower")) if (b.get("lower") or "").isdigit() else lo
                hi = None if b.get("upper") in ("*", "-1") else (int(b.get("upper")) if (b.get("upper") or "").isdigit() else hi)
            restrictions[cid] += cardinality_restriction(p, lo, hi)
            tags = dict(tag_pairs)
            sp = [f"sh:path {p}", f"sh:datatype {xsd}"]
            if lo:
                sp.append(f"sh:minCount {lo}")
            if hi is not None:
                sp.append(f"sh:maxCount {hi}")
            if default:
                sp.append(f"sh:defaultValue {lit(default)}")
            if "dafp:dValue__restrictions_match" in tags:
                pattern = tags["dafp:dValue__restrictions_match"][1:-1]
                sp.append(f'sh:pattern "^{pattern}$"')
                if "dafp:dValue__restrictions_description" in tags:
                    sp.append(f"sh:message {tags['dafp:dValue__restrictions_description']}")
            shapes[cid].append(sp)

    # ---- value refs: dafp:dValueRef__reference_value -------------------------------
    # The source names only the referenced node (reference_type, a source identifier); the
    # referenced value comes from the --reference-values file. A target must be a value of the
    # referenced node or of one of its superclasses.
    node_by_source_id = {}
    for cid, cname, _, _ in m.classes:
        project = m.ext_elements[cid].find("project")
        kw = (project.get("keywords") or "") if project is not None else ""
        if ":" in kw:
            node_by_source_id["Node:" + kw.rsplit(":", 1)[1]] = cname.strip()
    parents = {cname.strip(): [n.strip() for g in el.findall("generalization")
                               for i, n, _, _ in m.classes if i == g.get("general")]
               for cid, cname, _, el in m.classes}

    def ancestors(name):
        out, todo = [], [name]
        while todo:
            n = todo.pop()
            if n not in out:
                out.append(n)
                todo += parents.get(n, [])
        return out

    for key, pairs, ref_type in value_refs:
        target = reference_values.get(key)
        if not target:
            rep.warnings.append(f"{key}: no reference_value given; DAF 7 requires one")
            continue
        if target not in attr_iri:
            rep.warnings.append(f"{key}: reference_value {target!r} is not an attribute of the model")
            continue
        node = node_by_source_id.get("Node:" + ref_type.rsplit(":", 1)[-1]) if ref_type else None
        if node and target.split(".")[0] not in ancestors(node):
            rep.warnings.append(f"{key}: {target} is not a value of the referenced class {node} or its superclasses")
        pairs.insert(-2, ("dafp:dValueRef__reference_value", attr_iri[target]))
        rep.mapped["dafp:dValueRef__reference_value"] += 1

    # ---- associations ---------------------------------------------------------
    assoc_blocks, m1_links = [], []
    for assoc in m.associations:
        aid = assoc.get(XMI + "id")
        c = m.ext_connectors.get(aid)
        if c is None:
            rep.warnings.append(f"association {aid} has no EA connector record; skipped")
            continue
        props = c.find("properties")
        src, tgt = c.find("source"), c.find("target")
        if src.get(XMI + "idref") not in class_iri or tgt.get(XMI + "idref") not in class_iri:
            rep.warnings.append(f"association {aid}: endpoint outside the model; skipped")
            continue
        for name, value in tags_of(c):
            if value:
                rep.dropped[f"connector tag '{name}' (no DAF 7 property)"] += 1

        def end(e):
            role = e.find("role")
            ty = e.find("type")
            return {"cls": e.get(XMI + "idref"),
                    "role": (role.get("name") or "").strip() if role is not None else "",
                    "mult": ty.get("multiplicity") if ty is not None else None,
                    "agg": (ty.get("aggregation") if ty is not None else None) or "none"}

        s, t = end(src), end(tgt)
        direction = props.get("direction") or "Unspecified"
        if direction == "Destination -> Source":
            hops = [(t, s)]
        elif direction == "Bi-Directional":
            hops = [(s, t), (t, s)]
        else:
            hops = [(s, t)]
        link = (class_iri[s["cls"]], class_iri[t["cls"]])
        if link not in m1_links:
            m1_links.append(link)
        cname = (c.get("name") or assoc.get("name") or "").strip()
        made = []
        for frm, to in hops:
            from_name = m.ext_elements[frm["cls"]].get("name").strip()
            to_name = m.ext_elements[to["cls"]].get("name").strip()
            label = to["role"] or f"has {to_name}"
            p = prop_name(f"{local(from_name)}_{local(to['role']) if to['role'] else 'has' + local(to_name)}")
            pairs = [("a", "owl:ObjectProperty"), ("rdfs:label", lit(label)),
                     ("rdfs:domain", class_iri[frm["cls"]]), ("rdfs:range", class_iri[to["cls"]]),
                     # The domain class is the whole (composite or shared) of the range class.
                     ("dafm:aggregation", lit(frm["agg"]) if frm["agg"] != "none" else None),
                     ("dafi:resolvedDAFType", ASSOC_REL),
                     ("dafi:semanticDirectionReversed", "false" if frm is s else "true"),
                     ("dafi:sourceConnectorType", lit("Association")),
                     ("dafi:sourceConnectorName", lit(cname) if cname else None),
                     ("dafi:sourceDirection", lit(direction)),
                     ("dafm:eaGuid", lit(guid(aid)))]
            made.append((p, pairs))
            lo, hi = multiplicity(to["mult"])
            restrictions[frm["cls"]] += cardinality_restriction(p, lo, hi, class_iri[to["cls"]])
            sp = [f"sh:path {p}", f"sh:class {class_iri[to['cls']]}"]
            if lo:
                sp.append(f"sh:minCount {lo}")
            if hi is not None:
                sp.append(f"sh:maxCount {hi}")
            shapes[frm["cls"]].append(sp)
            rep.stats["objectProperties"] += 1
        if len(made) == 2:
            made[0][1].append(("owl:inverseOf", made[1][0]))
        assoc_blocks += made

    # ---- model classes ------------------------------------------------------------
    w.heading("Model classes (dModelClass)")
    for cid, cname, pkg, el in m.classes:
        ext = m.ext_elements.get(cid)
        props = ext.find("properties") if ext is not None else None
        project = ext.find("project") if ext is not None else None
        if "ChiNode" not in m.stereotypes.get(cid, []):
            rep.warnings.append(f"{cname}: not a ChiNode; still mapped to dModelClass")
        rep.stats["dModelClass"] += 1
        name = cname.strip()
        doc = clean_doc(props.get("documentation")) if props is not None else None
        abstract = (props is not None and props.get("isAbstract") == "true") or el.get("isAbstract") == "true"
        pairs = [("a", "owl:Class, daf:dModelClass"), ("rdfs:label", lit(name)),
                 ("rdfs:comment", lit(doc) if doc else None)]
        if supers[cid]:
            pairs.append(("rdfs:subClassOf", ", ".join(supers[cid])))
        if restrictions[cid]:
            pairs.append(("rdfs:subClassOf", ",\n        ".join(restrictions[cid])))
        pairs += [("dafp:id", lit(dafp_id(guid(cid)))), ("dafp:name", lit(name)),
                  ("dafp:stereotype", lit("dModelClass")), ("dafp:modelType", lit("Class")),
                  # Mandatory in DAF 7; the DAF MDG default (the source has no equivalent).
                  ("dafp:dModelClass___metatype", lit("Model Class")),
                  ("dafp:notes", lit(doc) if doc else None),
                  ("dafp:visibility", lit(ext.get("scope")) if ext is not None and ext.get("scope") else None),
                  ("uml:isAbstract", "true" if abstract else "false")]
        tag_pairs = map_tags(tags_of(ext), MODELCLASS_TAGS, rep, cname)
        written = {p for p, _ in tag_pairs}
        pairs += tag_pairs
        if project is not None:
            # EA fields, used where the tagged values did not already give a value.
            for field, prop, datatype in (("author", "dafp:author", "string"), ("status", "dafp:status", "string"),
                                          ("version", "dafp:version", "string"), ("phase", "dafp:phase", "string"),
                                          ("complexity", "dafp:complexity", "string"),
                                          ("created", "dafp:createdAt", "dateTime"),
                                          ("modified", "dafp:modifiedAt", "dateTime")):
                value = (project.get(field) or "").strip()
                if value and prop not in written:
                    literal = typed(value, datatype)
                    if literal:
                        pairs.append((prop, literal))
                        written.add(prop)
            if (project.get("keywords") or "").strip():
                rep.dropped["EA keywords (Chronos-generated identifier)"] += 1
        pairs += [("dafi:containedInPackage", pkg_iri.get(pkg)), ("dafi:sourceElementType", lit("Class")),
                  ("dafm:eaGuid", lit(guid(cid)))]
        w.subject(class_iri[cid], pairs)

    w.heading("Values (dValue, dValueRef)")
    for p, pairs in attr_blocks:
        w.subject(p, pairs)

    w.heading("Associations")
    for p, pairs in assoc_blocks:
        w.subject(p, pairs)

    # Each association is also a DAF dModelClassAssociatesModelClass link between the model
    # classes themselves (on the punned class IRIs, source -> target as drawn in EA, plus the
    # inverse predicate, as the industry packs do). Making the object properties sub-properties
    # of dafpred:* instead would type every movie or genre instance as a dModelClass through the
    # predicate's domain and range.
    w.heading("DAF relationships: dModelClassAssociatesModelClass between the model classes")
    lines = []
    for src_c, tgt_c in m1_links:
        lines.append(f"{src_c} {ASSOC_PRED} {tgt_c} .")
        lines.append(f"{tgt_c} {ASSOC_PRED}_inverse {src_c} .")
        rep.stats["dModelClassAssociatesModelClass"] += 1
    if lines:
        w.raw("\n".join(lines))

    w.heading("SHACL shapes")
    for cid, cname, _, _ in m.classes:
        pairs = [("a", "sh:NodeShape"), ("sh:targetClass", class_iri[cid])]
        if shapes[cid]:
            pairs.append(("sh:property", ",\n        ".join("[ " + " ; ".join(sp) + " ]" for sp in shapes[cid])))
        w.subject(f"mshape:{class_iri[cid][2:]}Shape", pairs)

    return "\n\n".join(w.blocks) + "\n", rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xmi")
    ap.add_argument("out")
    ap.add_argument("--name", required=True, help="slug used in the ontology IRI, e.g. filmology")
    ap.add_argument("--title", required=True)
    ap.add_argument("--reference-values", help="JSON file mapping 'Class.attribute' of each value ref "
                                               "to the 'Class.attribute' it references")
    args = ap.parse_args()
    refs = {}
    if args.reference_values:
        with open(args.reference_values, encoding="utf-8") as f:
            refs = json.load(f)["references"]
    ttl, rep = convert(args.xmi, args.name, args.title, refs)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(ttl)
    print("written", args.out)
    for k, v in rep.stats.items():
        print(f"  {k}: {v}")
    print("tagged values written to DAF 7 properties:")
    for k, v in sorted(rep.mapped.items()):
        print(f"  {k}: {v}")
    print("not converted:")
    for k, v in sorted(rep.dropped.items()):
        print(f"  {k}: {v}")
    for wmsg in rep.warnings:
        print("  WARNING:", wmsg, file=sys.stderr)


if __name__ == "__main__":
    main()
