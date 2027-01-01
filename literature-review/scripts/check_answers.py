"""Check the screening answers of one reader: every record once, codes allowed, evidence really in the title or abstract.

python check_answers.py my-review --reader modelA [--set main]
"""
import argparse
from collections import Counter
from common import load, load_jsonl, norm_text, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--reader", required=True); a.add_argument("--set", default="main")
o = a.parse_args(); f, cfg = review(o.folder); R = {r["id"]: r for r in load_jsonl(f / "records/records.jsonl")}
M = load(f / "screening" / f"batches_{o.set}.json"); good = bad = 0; missing = []; n = Counter()
for b, ids in M.items():
    p = f / "screening/answers" / o.reader / f"{o.set}_{b}.jsonl"
    if not p.exists(): missing.append(b); continue
    A = load_jsonl(p); P, c = [], Counter(x.get("id") for x in A)
    P += [f"{i}: missing" for i in ids if not c[i]] + [f"{i}: answered {k} times" for i, k in c.items() if k > 1] + [f"{i}: not in this batch" for i in c if i not in ids]
    if not P and [x["id"] for x in A] != ids: P.append("order differs from the batch (possible mix-up)")
    for x in A:
        i, d = x.get("id"), x.get("decision")
        if i not in ids: continue
        n[d] += 1
        if d not in cfg["screening_decisions"]: P.append(f"{i}: decision {d!r} not allowed"); continue
        if d == "exclude":
            if x.get("reason") not in cfg["exclusion_reasons"]: P.append(f"{i}: reason {x.get('reason')!r} not in the list")
            e = norm_text(x.get("evidence"))
            if len(e) < 8: P.append(f"{i}: excluded without evidence")
            elif e not in norm_text(R[i]["title"] + " " + R[i]["abstract"]): P.append(f"{i}: evidence is not in the title or abstract")
        if d == "no_abstract" and R[i]["abstract"]: P.append(f"{i}: says no_abstract but there is one")
    good += not P; bad += bool(P)
    if P: print(f"{b}: " + "; ".join(P[:12]) + (f"; and {len(P) - 12} more" if len(P) > 12 else ""))
print(f"{o.reader}: {good} batches fine, {bad} with problems, {len(missing)} not done{' (' + ', '.join(missing[:15]) + ')' if missing else ''} | {dict(n)}")
raise SystemExit(1 if bad else 0)
