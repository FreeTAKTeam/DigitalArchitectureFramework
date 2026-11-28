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
    name = lambda ref: ref.rsplit(":", 1)[-1]  # graph ids and concept refs join on the last part
    owner = {}
    for c in concepts["concepts"]:
        for mc in c["state"]:
            if name(mc) in owner:
                found.append(("CS-02", f"{mc} is state of both {owner[name(mc)]} and {c['name']}"))
            owner[name(mc)] = c["name"]
        for a in c["actions"]:
            missing = [k for k in ("input", "output", "errors", "pre", "post") if k not in a]
            if missing:
                found.append(("CS-03", f"{c['name']}.{a['name']} lacks {', '.join(missing)}"))
    if graph:  # a controller controlling a model class it does not own breaks CS-02 too
        by_ctl = {name(c["controller"]): c["name"] for c in concepts["concepts"]}
        for e in graph["edges"]:
            if e["kind"] == "dControllerControlsModel":
                mc = name(e["to"])
                if mc in owner and by_ctl.get(name(e["from"])) != owner[mc]:
                    found.append(("CS-02", f"{e['from']} controls {e['to']}, which is state of {owner[mc]}"))

    spec = {(c["name"], a["name"]): a for c in concepts["concepts"] for a in c["actions"]}
    queries = {(c["name"], q["name"]): q for c in concepts["concepts"] for q in c["queries"]}
    errors = lambda a: {x if isinstance(x, str) else x["code"] for x in a["errors"]}
    arg_names = lambda args: re.findall(r"(?:^|,)\s*(\w+)=", args)
    names = set()
    if not sync_text.startswith("synchronization 1\n"):
        found.append(("SY-01", "the rule file does not start with the line `synchronization 1`"))
    for r in re.split(r"\n(?=rule )", sync_text):
        if not r.startswith("rule "):
            continue  # the header and anything before the first rule
        rid = r.split()[1]
        names.add(rid)
        r = re.sub(r'"(?:[^"\\]|\\.)*"', '""', r)  # text inside literals is not a reference
        if "\n  trace " not in r:
            found.append(("SY-03", f"rule {rid} has no trace"))
        w = re.search(r"\n  when (\w+)\.(\w+) (ok|err)(?: (\w+))?", r)
        t = re.search(r"\n  then (\w+)\.(\w+)\(([^)]*)\)", r)
        if not w or not t:
            found.append(("SY-01", f"rule {rid} has no {'when' if not w else 'then'} clause"))
            continue
        when = spec.get((w[1], w[2]))
        if when is None:
            found.append(("SY-01", f"rule {rid}: when {w[1]}.{w[2]} is not a declared action"))
        else:
            if w[4] and w[4] not in errors(when):
                found.append(("SY-01", f"rule {rid}: {w[4]} is not an error of {w[1]}.{w[2]}"))
            for side, f in re.findall(r"\b(input|output)\.(\w+)", r):
                if side == "output" and w[3] == "err":
                    found.append(("SY-01", f"rule {rid}: a rule matching err may not read output.{f}"))
                elif f not in when[side]:
                    found.append(("SY-01", f"rule {rid}: {side}.{f} is not an {side} of {w[1]}.{w[2]}"))
        for qc, qn, args in re.findall(r"\n  where (\w+)\.(\w+)\(([^)]*)\)", r):
            q = queries.get((qc, qn))
            if q is None:
                found.append(("SY-01", f"rule {rid}: query {qc}.{qn} is not declared"))
                continue
            for k in arg_names(args):
                if k not in q["input"]:
                    found.append(("SY-01", f"rule {rid}: {k} is not an input of query {qc}.{qn}"))
        then = spec.get((t[1], t[2]))
        if then is None:
            found.append(("SY-01", f"rule {rid}: then {t[1]}.{t[2]} is not a declared action"))
            continue
        for k in arg_names(t[3]):
            if k not in then["input"]:
                found.append(("SY-01", f"rule {rid}: {k} is not an input of {t[1]}.{t[2]}"))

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
    if len(sys.argv) not in (1, 4, 5):
        sys.exit(__doc__)
    if len(sys.argv) > 1:
        g = load(sys.argv[4]) if len(sys.argv) > 4 else None
        found = check(load(sys.argv[1]), Path(sys.argv[2]).read_text(), load(sys.argv[3]), g)
    else:
        c, s, t = load(HERE / "concepts/concepts.json"), (HERE / "concepts/checklist.sync").read_text(), load(HERE / "concepts/trace.json")
        found = check(c, s, t, load(HERE / "dsm/modular.json"))
        assert found == [], found
        bad = check(c, s, t, load(HERE / "dsm/cyclic.json"))
        assert [r for r, _ in bad] == ["CS-02"], bad  # notify also controls Task
        typo = check(c, s.replace("send(team=output.team", "send(teem=output.tem"), t)
        assert [m for _, m in typo] == [
            "rule notify-team-on-completion: output.tem is not an output of checklist.complete",
            "rule notify-team-on-completion: teem is not an input of notify.send"], typo
        no_when = check(c, s.replace("  when checklist.complete ok\n  where", "  where"), t)
        assert ("SY-01", "rule notify-team-on-completion has no when clause") in no_when, no_when
        no_header = check(c, s.replace("synchronization 1\n\n", "").replace("audit.record(", "audit.recrod(", 1), t)
        assert [m for _, m in no_header] == [
            "the rule file does not start with the line `synchronization 1`",
            "rule audit-notification-sent: then audit.recrod is not a declared action"], no_header
        g = json.loads(json.dumps(load(HERE / "dsm/cyclic.json")).replace("ctl:", "").replace("mc:", ""))
        assert [r for r, _ in check(c, s, t, g)] == ["CS-02"]  # ids without a colon join whole
        bare = json.loads(json.dumps(c).replace('"dModelClass:', '"'))
        assert [r for r, _ in check(bare, s, t, load(HERE / "dsm/cyclic.json"))] == ["CS-02"]  # bare state names
        twice = json.loads(json.dumps(c).replace('"dModelClass:Message"', '"mc:Task"'))
        assert [r for r, _ in check(twice, s, t)] == ["CS-02"]  # Task in two concepts, written two ways
        print("ok: reference fixtures pass; cyclic.json breaks CS-02; a field typo and a missing when break SY-01")
    for rule, msg in found:
        print(f"{severity[rule]}: {rule}: {msg}")
    sys.exit(1 if any(severity[r] == "error" for r, _ in found) else 0)
