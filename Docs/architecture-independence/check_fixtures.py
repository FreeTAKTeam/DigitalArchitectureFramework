"""Checks rules CS-02, CS-03, SY-01, SY-03 and TR-01 of rules.json.

Usage: python3 check_fixtures.py [concepts.json checklist.sync trace.json [graph.json]]
With no arguments it checks the reference fixtures, and checks that the cyclic DSM fixture
breaks CS-02. Exit code 1 when any error-severity rule fails.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent / "fixtures"


def check(concepts, sync_text, trace, graph=None):
    found = []  # (rule, message)
    owner = {}
    for c in concepts["concepts"]:
        for mc in c["state"]:
            if mc in owner:
                found.append(("CS-02", f"{mc} is state of both {owner[mc]} and {c['name']}"))
            owner[mc] = c["name"]
        for a in c["actions"]:
            missing = [k for k in ("input", "output", "errors", "pre", "post") if k not in a]
            if missing:
                found.append(("CS-03", f"{c['name']}.{a['name']} lacks {', '.join(missing)}"))
    if graph:  # a controller controlling a model class it does not own breaks CS-02 too
        by_ctl = {c["controller"].split(":", 1)[1]: c["name"] for c in concepts["concepts"]}
        for e in graph["edges"]:
            if e["kind"] == "dControllerControlsModel":
                mc = "dModelClass:" + e["to"].split(":", 1)[1]
                who = by_ctl.get(e["from"].split(":", 1)[1])
                if mc in owner and who != owner[mc]:
                    found.append(("CS-02", f"{e['from']} controls {mc}, which is state of {owner[mc]}"))

    actions = {(c["name"], a["name"]): {x if isinstance(x, str) else x["code"] for x in a["errors"]}
               for c in concepts["concepts"] for a in c["actions"]}
    queries = {(c["name"], q["name"]) for c in concepts["concepts"] for q in c["queries"]}
    rules = re.split(r"\n(?=rule )", sync_text)[1:]
    names = set()
    for r in rules:
        rid = r.split()[1]
        names.add(rid)
        if "\n  trace " not in r:
            found.append(("SY-03", f"rule {rid} has no trace"))
        w = re.search(r"when (\w+)\.(\w+) (ok|err)(?: (\w+))?", r)
        if (w[1], w[2]) not in actions:
            found.append(("SY-01", f"rule {rid}: when {w[1]}.{w[2]} is not a declared action"))
        elif w[4] and w[4] not in actions[(w[1], w[2])]:
            found.append(("SY-01", f"rule {rid}: {w[4]} is not an error of {w[1]}.{w[2]}"))
        for q in re.findall(r"where (\w+)\.(\w+)\(", r):
            if q not in queries:
                found.append(("SY-01", f"rule {rid}: query {q[0]}.{q[1]} is not declared"))
        t = re.search(r"then (\w+)\.(\w+)\(", r)
        if (t[1], t[2]) not in actions:
            found.append(("SY-01", f"rule {rid}: then {t[1]}.{t[2]} is not a declared action"))

    for link in trace["links"]:
        req = link["requirement"]
        for k in ("concept", "implementation"):
            if not link.get(k):
                found.append(("TR-01", f"{req} has no {k}"))
        if not link.get("tests"):
            found.append(("TR-01", f"{req} has no dTest"))
        for s in link["synchronizations"]:
            if s not in names:
                found.append(("TR-01", f"{req} names synchronization {s}, which the rule file lacks"))
    return found


def load(p):
    return json.loads(Path(p).read_text())


if __name__ == "__main__":
    severity = {r["id"]: r["severity"] for r in load(Path(__file__).parent / "rules.json")["rules"]}
    if len(sys.argv) > 1:
        g = load(sys.argv[4]) if len(sys.argv) > 4 else None
        found = check(load(sys.argv[1]), Path(sys.argv[2]).read_text(), load(sys.argv[3]), g)
    else:
        c, s, t = load(HERE / "concepts/concepts.json"), (HERE / "concepts/checklist.sync").read_text(), load(HERE / "concepts/trace.json")
        found = check(c, s, t, load(HERE / "dsm/modular.json"))
        assert found == [], found
        bad = check(c, s, t, load(HERE / "dsm/cyclic.json"))
        assert [r for r, _ in bad] == ["CS-02"], bad  # notify also controls Task
        print("ok: reference fixtures pass; cyclic.json breaks CS-02 as expected")
    for rule, msg in found:
        print(f"{severity[rule]}: {rule}: {msg}")
    sys.exit(1 if any(severity[r] == "error" for r, _ in found) else 0)
