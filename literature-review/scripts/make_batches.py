"""Write blind batches of titles and abstracts for screening.

python make_batches.py my-review --size 50 [--round 1] [--only ids.txt] [--set first]
python make_batches.py my-review --set second --after modelA            second reader checks only what modelA excluded, mixed with decoys it let pass
Each batch is a folder with the brief, the criteria and the records in random order (fixed seed). It carries no sources, flags or earlier answers. Records already in a batch of the same set, and those listed as a version of another in versions.csv, are skipped.
"""
import argparse, random, shutil
from common import load, load_jsonl, locate, log, review, save, versions

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--size", type=int, default=50); a.add_argument("--round", type=int)
a.add_argument("--only", help="text file with one id per line"); a.add_argument("--set", default="main"); a.add_argument("--seed", type=int, default=20260101)
a.add_argument("--after", help="reader whose exclusions are to be checked"); a.add_argument("--from-set", default="main", help="set that reader answered"); a.add_argument("--decoys", type=float, default=.25, help="share of records that reader let pass")
o = a.parse_args(); f, cfg = review(o.folder)
if "- **C1** \n" in (f / "criteria.md").read_text(encoding="utf-8"): raise SystemExit("criteria.md is still empty. Write the criteria first.")
B = f / "screening/blind" / o.set; mf = f / "screening" / f"batches_{o.set}.json"; M = load(mf) if mf.exists() else {}; note = ""
done = {i for v in M.values() for i in v}; every = {r["id"]: r for r in load_jsonl(f / "records/records.jsonl")}; only = set(locate(f, o.only)[0].read_text(encoding="utf-8-sig").split()) if o.only else None
if only and only - set(every): raise SystemExit("These ids are not in the list: " + ", ".join(sorted(only - set(every))[:15]))
rnd = random.Random(o.seed + len(M))
if o.after:
    if o.set == o.from_set: raise SystemExit("Give the second reader a set of its own, for example --set second.")
    A = {x["id"]: x["decision"] for b in load(f / "screening" / f"batches_{o.from_set}.json") for x in load_jsonl(f / "screening/answers" / o.after / f"{o.from_set}_{b}.jsonl")}
    out = [i for i, d in A.items() if d == "exclude" and i not in done]; rest = sorted(i for i, d in A.items() if d != "exclude" and i not in done)
    if not out: raise SystemExit(f"{o.after} excluded nothing new in the set {o.from_set}.")
    k = min(len(rest), round(len(out) * o.decoys / (1 - o.decoys))); decoys = rnd.sample(rest, k); only = set(out) | set(decoys); note = f" They hold {len(out)} exclusions of {o.after} and {k} decoys; do not tell the reader."
V = versions(f); R = [r for i, r in every.items() if i not in done and i not in V and (o.round is None or r["round"] == o.round) and (only is None or i in only)]
if not R: raise SystemExit("No new records for this set.")
rnd.shuffle(R); n0 = len(M)
for k in range(0, len(R), o.size):
    b, part = f"B{len(M) + 1:03d}", R[k:k + o.size]; d = B / b; d.mkdir(parents=True, exist_ok=False)
    shutil.copy(f / "criteria.md", d / "criteria.md")
    (d / "records.md").write_text(f"# Batch {b}: {len(part)} records\n\n" + "\n".join(f"## {r['id']}\n**Title:** {r['title']}\n**Year:** {r['year'] or 'not given'}\n**Abstract:** {r['abstract'] or '(no abstract)'}\n" for r in part), encoding="utf-8", newline="\n")
    (d / "README.txt").write_text(f"Batch {b}: {len(part)} records.\n1. Read criteria.md completely.\n2. Read records.md completely. Judge each record separately and only by what it says.\n3. Write one JSON line per record, in the same order:\n"
        '   {"id": "...", "decision": "' + "|".join(cfg["screening_decisions"]) + '", "reason": "", "evidence": ""}\n'
        "4. 'exclude' needs a reason (" + ", ".join(cfg["exclusion_reasons"]) + ") and evidence: up to 15 words copied from the title or abstract.\n5. If the record does not say, the answer is 'unclear'. Open nothing else.\n", encoding="utf-8", newline="\n")
    M[b] = [r["id"] for r in part]
save(mf, M); log(f, f"{len(M) - n0} batches ({len(R)} records) in screening/blind/{o.set}, seed {o.seed}.{note}")
print(f"{len(M) - n0} batches in {B}. Answers go to screening/answers/<reader>/{o.set}_<batch>.jsonl.{note}")
