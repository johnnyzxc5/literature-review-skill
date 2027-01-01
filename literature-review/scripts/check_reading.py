"""Check the full-text answers of one reader: every prepared document answered, all pages read, codes allowed, exclusions with reason, page and quote.

python check_reading.py my-review --reader modelA [--stage quick|reading]
Expects one JSON object per document in reading/answers/<reader>/<stage>_<id>.json, with id, pages_read, decision, reason, criteria and quotes (see references/reader-briefs.md). The quotes themselves are checked with check_quotes.py.
"""
import argparse, json
from collections import Counter
from common import load, pages, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--reader", required=True); a.add_argument("--stage", choices=["quick", "reading"], default="reading"); a.add_argument("--only", nargs="*", help="ids expected; by default every prepared document")
o = a.parse_args(); f, cfg = review(o.folder); ok = {"quick": ["pass", "exclude"], "reading": cfg["reading_decisions"]}[o.stage]; ids = o.only or sorted(p.name for p in (f / "reading/blind").iterdir() if p.is_dir()); good, bad, missing, n = 0, 0, [], Counter()
for i in ids:
    p, P = f / "reading/answers" / o.reader / f"{o.stage}_{i}.json", []
    if not p.exists(): missing.append(i); continue
    try: x = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError as e: print(f"{i}: not valid JSON ({e})"); bad += 1; continue
    if x.get("id") != i: P.append(f"the answer is about {x.get('id')!r}")
    total = len(pages((f / "texts/md" / f"{i}.md").read_text(encoding="utf-8", errors="replace"))); given = "".join(q.read_text(encoding="utf-8") for q in sorted((f / "reading/blind" / i).glob("b*.md"))); inside = len(pages(given))
    if x.get("pages_read") not in (total, inside): P.append(f"says {x.get('pages_read')} pages read; the document has {total}, {inside} of them in the blocks")
    n[x.get("decision")] += 1
    if x.get("decision") not in ok: P.append(f"decision {x.get('decision')!r} not allowed at this stage ({', '.join(ok)})")
    for c in cfg["criteria"]:
        v = (x.get("criteria") or {}).get(c) or {}
        if v.get("value") not in ("met", "not_met", "unclear"): P.append(f"{c}: {v.get('value')!r}")
        elif v["value"] != "unclear" and not str(v.get("page") or "").strip(): P.append(f"{c}: no page")
    if x.get("decision") == "exclude":
        if x.get("reason") not in cfg["exclusion_reasons"]: P.append(f"reason {x.get('reason')!r} not in the list")
        if not any(q.get("quote") and q.get("page") for q in x.get("quotes") or []): P.append("excluded without a quote and its page")
    if x.get("decision") == "include" and (lack := [c for c in cfg["criteria"] if ((x.get("criteria") or {}).get(c) or {}).get("value") != "met"]): P.append(f"included although {', '.join(lack)} is not met")
    if x.get("decision") == "unclear" and not x.get("reason"): P.append("unclear without naming the missing fact")
    good += not P; bad += bool(P)
    if P: print(f"{i}: " + "; ".join(P))
print(f"{o.reader}, {o.stage}: {good} fine, {bad} with problems, {len(missing)} not done{' (' + ', '.join(missing[:15]) + ')' if missing else ''} | {dict(n)}"); raise SystemExit(1 if bad else 0)
