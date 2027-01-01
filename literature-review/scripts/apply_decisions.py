"""Record decisions in decisions.csv: checks the codes, keeps a copy of the previous file, never overwrites an earlier line. The last line for an id and stage counts.

python apply_decisions.py my-review screening/agreed_main_modelA_modelB.csv --stage screening --who "modelA + modelB"
Accepts .csv, .jsonl or .json files with the fields id, decision and, optionally, reason. Paths may be relative to the review folder.
Stages: screening (pass or a screening decision), retrieval (obtained, not_obtained), quick (first reading: pass, exclude), reading (in-depth: a reading decision).
"""
import argparse, csv, shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
from common import ends_with_newline, load, load_jsonl, locate, log, read_csv, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("table", nargs="+"); a.add_argument("--stage", required=True, choices=["screening", "retrieval", "quick", "reading"]); a.add_argument("--who", required=True)
o = a.parse_args(); f, cfg = review(o.folder); R = {r["id"] for r in load_jsonl(f / "records/records.jsonl")}
ok = {"screening": ["pass"] + cfg["screening_decisions"], "retrieval": ["obtained", "not_obtained"], "quick": ["pass", "exclude"], "reading": cfg["reading_decisions"]}[o.stage]
X = []
for t in locate(o.folder, o.table):
    X += load_jsonl(t) if t.suffix == ".jsonl" else [load(t)] if t.suffix == ".json" else read_csv(t)
P = [f"{x.get('id')}: unknown id" for x in X if x.get("id") not in R] + [f"{x.get('id')}: {x.get('decision')!r} is not a decision of this stage" for x in X if x.get("decision") not in ok]
P += [f"{i}: appears {n} times" for i, n in Counter(x.get("id") for x in X).items() if n > 1]
P += [f"{x['id']}: excluded without a reason from the list" for x in X if x.get("decision") == "exclude" and not (x.get("reason") and set(x["reason"].split("/")) <= set(cfg["exclusion_reasons"]))]
if P or not X: raise SystemExit("Nothing was recorded.\n" + "\n".join(P[:20] or ["The table is empty."]))
D = f / "decisions.csv"; old = {(r["id"], r["stage"]): r["decision"] for r in read_csv(D)}
shutil.copy(D, f / "decisions.before.csv"); ends_with_newline(D); now = f"{datetime.now():%Y-%m-%d %H:%M}"; changed = [x["id"] for x in X if old.get((x["id"], o.stage), x["decision"]) != x["decision"]]
with open(D, "a", encoding="utf-8", newline="") as h: csv.writer(h, lineterminator="\n").writerows([x["id"], o.stage, x["decision"], x.get("reason") or "", o.who, now] for x in X)
msg = f"{len(X)} decisions of {o.stage} recorded, by {o.who}: {dict(Counter(x['decision'] for x in X))}" + (f". They change {len(changed)} earlier ones: {', '.join(changed[:20])}" if changed else ""); log(f, msg + "."); print(msg)
