"""Convert a Chronos (EA XMI 2.1) domain model into a DAF-aligned OWL + SHACL ontology.

Usage:
    python chronos_xmi_to_owl.py <model.xmi.xml> <out.ttl> --name <slug> --title <title>

Mapping (Chronos profile -> DAF 7.0):
    ChiNode            -> owl:Class typed daf:dModelClass (punning); ChiManyToMany classes are ChiNodes too
    ChiValue           -> owl:DatatypeProperty typed daf:dValue
    ChiValueRef        -> owl:DatatypeProperty typed daf:dValueRef
    ChiAssociation     -> owl:ObjectProperty per navigable end (owl:inverseOf when bi-directional),
                          and a dafpred:dModelClassAssociatesModelClass link between the two classes
    Generalization     -> rdfs:subClassOf
    Package            -> dafi:Package individual, classes linked with dafi:containedInPackage
    Multiplicities     -> OWL cardinality restrictions and SHACL sh:minCount / sh:maxCount
    restrictions_match -> SHACL sh:pattern
    Chronos tagged values are kept as chi:* annotation properties.

No third-party dependencies: the Turtle is written directly.
"""
import argparse
import datetime
import html
import re
import sys
import xml.etree.ElementTree as ET

XMI = "{http://schema.omg.org/spec/XMI/2.1}"
CHRONOS_NS = "http://www.sparxsystems.com/profiles/Chronos/"
CUSTOM_NS = "http://www.sparxsystems.com/profiles/thecustomprofile/"
DAF_VERSION = "7.0.0 Beta 7"
CONVERTER_VERSION = "1.1.0"
ASSOC_REL = "dafrel:dModelClassAssociatesModelClass"
ASSOC_PRED = "dafpred:dModelClassAssociatesModelClass"

# Tags mapped onto the dafi source-metadata vocabulary used by the industry packs.
SOURCE_TAGS = {"alias": "dafi:sourceAlias", "author": "dafi:sourceAuthor",
               "status": "dafi:sourceStatus", "version": "dafi:sourceVersion"}
# Chronos audit tags (instance-level defaults, not schema) that are not worth carrying.
SKIP_TAGS = {"rsa_guid", "created", "creator", "last_editor", "modified"}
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
        return datetime.datetime.strptime(raw, "%Y-%m-%d %H:%M:%S").isoformat()
    except (TypeError, ValueError):
        return None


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
        self.stereotypes = {}
        for el in self.root.iter():
            tag = el.tag
            if not (tag.startswith("{" + CHRONOS_NS) or tag.startswith("{" + CUSTOM_NS)):
                continue
            base = next((v for k, v in el.attrib.items() if k.startswith("base_")), None)
            if base:
                profile = "Chronos" if tag.startswith("{" + CHRONOS_NS) else "custom"
                self.stereotypes.setdefault(base, []).append((profile, tag.split("}")[1], el))

        self.packages = []   # (id, name, parent_id, ext)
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

    def chronos(self, xmi_id, stereo):
        for profile, name, el in self.stereotypes.get(xmi_id, []):
            if profile == "Chronos" and name == stereo:
                return el
        return None

    def chronos_names(self, xmi_id):
        return [name for profile, name, _ in self.stereotypes.get(xmi_id, []) if profile == "Chronos"]


class Writer:
    def __init__(self):
        self.blocks = []

    def subject(self, subj, pairs, comment=None):
        pairs = [(p, o) for p, o in pairs if o is not None]
        if not pairs:
            return
        lines = [f"# {comment}"] if comment else []
        lines.append(subj)
        for i, (p, o) in enumerate(pairs):
            end = " ." if i == len(pairs) - 1 else " ;"
            lines.append(f"    {p} {o}{end}")
        self.blocks.append("\n".join(lines))

    def raw(self, text):
        self.blocks.append(text)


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


def convert(path, slug, title):
    m = Model(path)
    ns = f"https://freetakteam.github.io/DAF/referenceModels/{slug}#"
    onto_iri = f"https://freetakteam.github.io/DAF/referenceModels/{slug}"
    w = Writer()
    stats = {"dModelClass": 0, "dValue": 0, "dValueRef": 0, "objectProperties": 0, "subClassOf": 0, "packages": 0,
             "dModelClassAssociatesModelClass": 0}
    warnings = []

    prefixes = [
        ("rdf", "http://www.w3.org/1999/02/22-rdf-syntax-ns#"),
        ("rdfs", "http://www.w3.org/2000/01/rdf-schema#"),
        ("owl", "http://www.w3.org/2002/07/owl#"),
        ("xsd", "http://www.w3.org/2001/XMLSchema#"),
        ("sh", "http://www.w3.org/ns/shacl#"),
        ("skos", "http://www.w3.org/2004/02/skos/core#"),
        ("dcterms", "http://purl.org/dc/terms/"),
        ("daf", "https://freetakteam.github.io/DAF/model#"),
        ("dafm", "https://freetakteam.github.io/DAF/metamodel#"),
        ("dafi", "https://freetakteam.github.io/DAF/instance#"),
        ("dafrel", "https://freetakteam.github.io/DAF/relationship#"),
        ("dafpred", "https://freetakteam.github.io/DAF/predicate#"),
        ("uml", "https://freetakteam.github.io/DAF/uml#"),
        ("chi", "https://freetakteam.github.io/DAF/referenceModels/chronos#"),
        ("m", ns),
        ("mshape", f"https://freetakteam.github.io/DAF/referenceModels/{slug}/shape#"),
    ]
    w.raw("\n".join(f"@prefix {p + ':':<9} <{iri}> ." for p, iri in prefixes))

    # ---- ontology header ------------------------------------------------------
    root_pkg = m.packages[0][0] if m.packages else None
    pkg_iri = {}
    used = set()
    for pid, pname, _ in m.packages:
        name = f"package_{local(pname)}"
        if name in used:
            name = f"{name}_{pid[-12:]}"
        used.add(name)
        pkg_iri[pid] = f"m:{name}"

    w.subject(f"<{onto_iri}>", [
        ("a", "owl:Ontology"),
        ("owl:imports", "<https://freetakteam.github.io/DAF/ontology>"),
        ("owl:versionInfo", lit(DAF_VERSION)),
        ("dcterms:title", lit(title)),
        ("dcterms:description", lit(
            "Domain ontology converted from a Chronos UML model (Enterprise Architect XMI 2.1). "
            "Chronos ChiNode classes are DAF dModelClass; ChiValue and ChiValueRef attributes are DAF dValue and dValueRef.")),
        ("dcterms:source", lit(path.replace("\\", "/").split("/")[-1])),
        ("dcterms:created", lit(datetime.datetime.now().replace(microsecond=0).isoformat()) + "^^xsd:dateTime"),
        ("dafi:dafVersion", lit(DAF_VERSION)),
        ("dafi:exporterVersion", lit(CONVERTER_VERSION)),
        ("dafi:sourceProfile", lit("Chronos")),
        ("dafi:rootPackage", pkg_iri.get(root_pkg)),
    ])

    # ---- vocabulary declarations ---------------------------------------------
    w.raw('dafi:Package a owl:Class ; rdfs:label "Model package" .')

    annotation_props = ["dafi:rootPackage", "dafi:parentPackage", "dafi:containedInPackage", "dafi:dafVersion",
                        "dafi:exporterVersion", "dafi:sourceProfile", "dafi:sourceElementType", "dafi:sourceFQStereotype",
                        "dafi:sourceConnectorType", "dafi:sourceConnectorName", "dafi:sourceDirection",
                        "dafi:sourceAlias", "dafi:sourceAuthor", "dafi:sourceStatus", "dafi:sourceVersion",
                        "dafi:resolvedDAFType", "dafi:semanticDirectionReversed",
                        "dafm:eaGuid"]
    chi_props = set(["chi:isAbstract", "chi:defaultValue", "chi:aggregation", "chi:sourceType"])

    # ---- packages -----------------------------------------------------------
    for pid, pname, parent in m.packages:
        ext = m.ext_elements.get(pid)
        props = ext.find("properties") if ext is not None else None
        stereo = props.get("stereotype") if props is not None else None
        w.subject(pkg_iri[pid], [
            ("a", "dafi:Package"),
            ("rdfs:label", lit(pname)),
            ("rdfs:comment", lit(clean_doc(props.get("documentation"))) if props is not None and clean_doc(props.get("documentation")) else None),
            ("dafi:parentPackage", pkg_iri.get(parent)),
            ("dafi:sourceFQStereotype", lit(f"Chronos::{stereo}") if stereo else None),
            ("dafm:eaGuid", lit(guid(pid))),
        ])
        stats["packages"] += 1

    # ---- classes --------------------------------------------------------------
    class_iri = {}
    used = set()
    for cid, cname, _, _ in m.classes:
        name = local(cname)
        if name in used:
            warnings.append(f"duplicate class name {cname!r}; suffixed with its id")
            name = f"{name}_{cid[-12:]}"
        used.add(name)
        class_iri[cid] = f"m:{name}"

    # Property naming must be unique across the whole ontology.
    prop_used = set()

    def prop_name(base):
        name, n = base, 2
        while name in prop_used:
            name, n = f"{base}_{n}", n + 1
        prop_used.add(name)
        return f"m:{name}"

    shapes = {cid: [] for cid, *_ in m.classes}   # property shapes per class
    restrictions = {cid: [] for cid, *_ in m.classes}
    supers = {cid: [] for cid, *_ in m.classes}
    attr_blocks = []

    for cid, cname, pkg, el in m.classes:
        for g in el.findall("generalization"):
            if g.get("general") in class_iri:
                supers[cid].append(class_iri[g.get("general")])
                stats["subClassOf"] += 1
            else:
                warnings.append(f"{cname}: generalization target {g.get('general')} not in model")

        for a in el.findall("ownedAttribute"):
            if a.get("association"):
                continue  # association end, handled with the associations
            aid, aname = a.get(XMI + "id"), a.get("name")
            ext = m.ext_attributes.get(aid)
            stereos = m.chronos_names(aid)
            is_ref = "ChiValueRef" in stereos
            app = m.chronos(aid, "ChiValueRef" if is_ref else "ChiValue")
            if app is None:
                warnings.append(f"{cname}.{aname}: no ChiValue/ChiValueRef stereotype, mapped as dValue")
            ea_type = ext.find("properties").get("type") if ext is not None else None
            if not ea_type:
                t = a.find("type")
                ea_type = None if t is None else t.get(XMI + "idref", "").replace("EAJava_", "")
            xsd = XSD_BY_EA_TYPE.get((ea_type or "").lower(), "xsd:string")
            p = prop_name(f"{local(cname)}_{local(aname)}")
            daf_type = "daf:dValueRef" if is_ref else "daf:dValue"
            stats["dValueRef" if is_ref else "dValue"] += 1

            pairs = [("a", f"owl:DatatypeProperty, {daf_type}"), ("rdfs:label", lit(aname)),
                     ("rdfs:domain", class_iri[cid]), ("rdfs:range", xsd)]
            if ext is not None:
                d = ext.find("documentation")
                doc = clean_doc(d.get("value")) if d is not None else None
                pairs.append(("rdfs:comment", lit(doc) if doc else None))
                ini = ext.find("initial")
                if ini is not None and ini.get("body"):
                    pairs.append(("chi:defaultValue", lit(ini.get("body"))))
            pairs.append(("chi:sourceType", lit(ea_type) if ea_type else None))
            pairs.append(("dafi:sourceFQStereotype", lit("Chronos::" + ("ChiValueRef" if is_ref else "ChiValue"))))
            pattern = message = None
            if app is not None:
                for k in sorted(app.attrib):
                    if k.startswith("base_"):
                        continue
                    v = tag_value(app.get(k))
                    if not v:
                        continue
                    if k == "restrictions_match":
                        pattern = v
                    if k == "restrictions_description":
                        message = v
                    cp = f"chi:{local(k)}"
                    chi_props.add(cp)
                    pairs.append((cp, lit(v)))
            pairs.append(("dafm:eaGuid", lit(guid(aid))))
            attr_blocks.append((p, pairs))

            lo = a.find("lowerValue")
            hi = a.find("upperValue")
            lo = int(lo.get("value", "0")) if lo is not None else 1
            hi_v = hi.get("value") if hi is not None else "1"
            hi = None if hi_v in ("-1", "*") else int(hi_v)
            if ext is not None and ext.find("bounds") is not None:
                b = ext.find("bounds")
                lo = int(b.get("lower")) if b.get("lower", "").isdigit() else lo
                hi = None if b.get("upper") in ("*", "-1") else (int(b.get("upper")) if b.get("upper", "").isdigit() else hi)
            restrictions[cid] += cardinality_restriction(p, lo, hi)
            sp = [f"sh:path {p}", f"sh:datatype {xsd}"]
            if lo:
                sp.append(f"sh:minCount {lo}")
            if hi is not None:
                sp.append(f"sh:maxCount {hi}")
            if pattern:
                sp.append(f"sh:pattern {lit('^' + pattern + '$')}")
                if message:
                    sp.append(f"sh:message {lit(message)}")
            shapes[cid].append(sp)

    # ---- associations ---------------------------------------------------------
    assoc_blocks = []
    m1_links = []   # (source class, target class) for dModelClassAssociatesModelClass
    for assoc in m.associations:
        aid = assoc.get(XMI + "id")
        c = m.ext_connectors.get(aid)
        if c is None:
            warnings.append(f"association {aid} has no EA connector record; skipped")
            continue
        props = c.find("properties")
        src, tgt = c.find("source"), c.find("target")
        src_id, tgt_id = src.get(XMI + "idref"), tgt.get(XMI + "idref")
        if src_id not in class_iri or tgt_id not in class_iri:
            warnings.append(f"association {aid}: endpoint outside the model; skipped")
            continue

        def end(e):
            role = e.find("role")
            ty = e.find("type")
            return {"cls": e.get(XMI + "idref"),
                    "role": (role.get("name") or "").strip() if role is not None else "",
                    "mult": ty.get("multiplicity") if ty is not None else None,
                    "agg": ty.get("aggregation") if ty is not None else "none"}

        s, t = end(src), end(tgt)
        direction = props.get("direction") or "Unspecified"
        if direction == "Destination -> Source":
            hops = [(t, s)]
        elif direction == "Bi-Directional":
            hops = [(s, t), (t, s)]
        else:
            hops = [(s, t)]
        agg = next((e["agg"] for e in (s, t) if e["agg"] not in (None, "none")), "none")
        cname = (c.get("name") or assoc.get("name") or "").strip()
        made = []
        link = (class_iri[s["cls"]], class_iri[t["cls"]])
        if link not in m1_links:
            m1_links.append(link)
        for frm, to in hops:
            from_name = m.ext_elements[frm["cls"]].get("name").strip()
            to_name = m.ext_elements[to["cls"]].get("name").strip()
            label = to["role"] or f"has {to_name}"
            p = prop_name(f"{local(from_name)}_{local(to['role']) if to['role'] else 'has' + local(to_name)}")
            whole = "whole" if frm["agg"] not in (None, "none") else ("part" if to["agg"] not in (None, "none") else None)
            pairs = [("a", "owl:ObjectProperty"), ("rdfs:label", lit(label)),
                     ("rdfs:domain", class_iri[frm["cls"]]), ("rdfs:range", class_iri[to["cls"]]),
                     ("chi:aggregation", lit(f"{agg} ({whole} side)") if agg != "none" and whole else None),
                     ("dafi:sourceConnectorType", lit("Association")),
                     ("dafi:sourceConnectorName", lit(cname) if cname else None),
                     ("dafi:sourceDirection", lit(direction)),
                     ("dafi:sourceFQStereotype", lit("Chronos::ChiAssociation") if "ChiAssociation" in (props.get("stereotype") or "") else None),
                     ("dafi:resolvedDAFType", ASSOC_REL),
                     ("dafi:semanticDirectionReversed", "false" if frm is s else "true"),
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
            stats["objectProperties"] += 1
        if len(made) == 2:
            made[0][1].append(("owl:inverseOf", made[1][0]))
        assoc_blocks += made

    # ---- emit annotation property declarations --------------------------------
    w.raw("\n".join(f"{p} a owl:AnnotationProperty ." for p in annotation_props + sorted(chi_props)))

    w.raw("# ---------------------------------------------------------------------\n# Packages\n# ---------------------------------------------------------------------")
    # (package blocks were emitted above; move them after the declarations for readability)
    pkg_blocks = [b for b in w.blocks if b.startswith("m:package_")]
    w.blocks = [b for b in w.blocks if not b.startswith("m:package_")] + pkg_blocks

    w.raw("# ---------------------------------------------------------------------\n# Model classes (Chronos ChiNode -> DAF dModelClass)\n# ---------------------------------------------------------------------")
    for cid, cname, pkg, el in m.classes:
        ext = m.ext_elements.get(cid)
        props = ext.find("properties") if ext is not None else None
        project = ext.find("project") if ext is not None else None
        stereos = m.chronos_names(cid)
        if "ChiNode" not in stereos:
            warnings.append(f"{cname}: no ChiNode stereotype (has {stereos}); still mapped to dModelClass")
        types = "owl:Class, daf:dModelClass"
        stats["dModelClass"] += 1
        pairs = [("a", types), ("rdfs:label", lit(cname.strip()))]
        doc = clean_doc(props.get("documentation")) if props is not None else None
        pairs.append(("rdfs:comment", lit(doc) if doc else None))
        if supers[cid]:
            pairs.append(("rdfs:subClassOf", ", ".join(supers[cid])))
        if restrictions[cid]:
            pairs.append(("rdfs:subClassOf", ",\n        ".join(restrictions[cid])))
        pairs.append(("dafi:containedInPackage", pkg_iri.get(pkg)))
        pairs.append(("dafi:sourceElementType", lit("Class")))
        pairs.append(("dafi:sourceFQStereotype", ", ".join(lit("Chronos::" + s) for s in stereos if s != "ChiBase") or None))
        if el.get("isAbstract") == "true" or (props is not None and props.get("isAbstract") == "true"):
            pairs.append(("chi:isAbstract", "true"))
        tags = {}
        if ext is not None and ext.find("tags") is not None:
            for t in ext.find("tags"):
                tags[t.get("name")] = tag_value(t.get("value"))
        for k in sorted(tags, key=str.lower):
            v = tags[k]
            if not v or k.lower() in SKIP_TAGS:
                continue
            if k.lower() in SOURCE_TAGS:
                pairs.append((SOURCE_TAGS[k.lower()], lit(v)))
            else:
                cp = f"chi:{local(k)}"
                if cp not in chi_props:
                    chi_props.add(cp)
                    annotation_props.append(cp)
                pairs.append((cp, lit(v)))
        if project is not None:
            created = ea_datetime(project.get("created"))
            modified = ea_datetime(project.get("modified"))
            pairs.append(("dcterms:created", lit(created) + "^^xsd:dateTime" if created else None))
            pairs.append(("dcterms:modified", lit(modified) + "^^xsd:dateTime" if modified else None))
        pairs.append(("dafm:eaGuid", lit(guid(cid))))
        w.subject(class_iri[cid], pairs)

    # chi tags discovered while writing classes need declarations too
    declared = next(i for i, b in enumerate(w.blocks) if b.startswith("dafi:rootPackage a owl:AnnotationProperty"))
    w.blocks[declared] = "\n".join(f"{p} a owl:AnnotationProperty ." for p in
                                   [p for p in annotation_props if p.startswith("dafi:") or p.startswith("dafm:")] + sorted(chi_props))

    w.raw("# ---------------------------------------------------------------------\n# Values (Chronos ChiValue / ChiValueRef -> DAF dValue / dValueRef)\n# ---------------------------------------------------------------------")
    for p, pairs in attr_blocks:
        w.subject(p, pairs)

    w.raw("# ---------------------------------------------------------------------\n# Associations (Chronos ChiAssociation)\n# ---------------------------------------------------------------------")
    for p, pairs in assoc_blocks:
        w.subject(p, pairs)

    # Every ChiNode is a dModelClass, so each association is also a DAF
    # dModelClassAssociatesModelClass link between the model classes themselves
    # (asserted on the punned class IRIs, source -> target as drawn in EA, plus the
    # inverse predicate, as the industry packs do). Making the object properties
    # sub-properties of dafpred:* instead would wrongly type every movie or genre
    # instance as a dModelClass through the predicate's domain and range.
    w.raw("# ---------------------------------------------------------------------\n# DAF relationships: dModelClassAssociatesModelClass between the model classes\n# ---------------------------------------------------------------------")
    lines = []
    for src_c, tgt_c in m1_links:
        lines.append(f"{src_c} {ASSOC_PRED} {tgt_c} .")
        lines.append(f"{tgt_c} {ASSOC_PRED}_inverse {src_c} .")
        stats["dModelClassAssociatesModelClass"] += 1
    if lines:
        w.raw("\n".join(lines))

    w.raw("# ---------------------------------------------------------------------\n# SHACL shapes\n# ---------------------------------------------------------------------")
    for cid, cname, _, _ in m.classes:
        pairs = [("a", "sh:NodeShape"), ("sh:targetClass", class_iri[cid])]
        if shapes[cid]:
            pairs.append(("sh:property", ",\n        ".join("[ " + " ; ".join(sp) + " ]" for sp in shapes[cid])))
        w.subject(f"mshape:{class_iri[cid][2:]}Shape", pairs)

    return "\n\n".join(w.blocks) + "\n", stats, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xmi")
    ap.add_argument("out")
    ap.add_argument("--name", required=True, help="slug used in the ontology IRI, e.g. filmology")
    ap.add_argument("--title", required=True)
    args = ap.parse_args()
    ttl, stats, warnings = convert(args.xmi, args.name, args.title)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write(ttl)
    print("written", args.out)
    for k, v in stats.items():
        print(f"  {k}: {v}")
    for wmsg in warnings:
        print("  WARNING:", wmsg, file=sys.stderr)


if __name__ == "__main__":
    main()
