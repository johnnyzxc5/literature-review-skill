"""Search OpenAlex by title and abstract, save the answer as a file and note the query.

python search_openalex.py my-review --query '("tactile sensing" OR "tactile sensor") AND (slip OR "incipient slip") AND learning' --name Q1 --count
python search_openalex.py my-review --query '...' --name Q1 [--from 2015-01-01] [--to 2026-06-30]
Writes records/exports/openalex_Q1.jsonl, ready for import_records.py. AND, OR and NOT go in capitals; phrases in double quotes. OpenAlex matches word stems and accepts no wildcards.
Set OPENALEX_API_KEY (free key from openalex.org). Without it a search stops at 10,000 results and the allowance is about a hundred requests a day.
"""
import argparse
from common import log, review, save_jsonl
from snowball import FIELDS, NoAnswer, card, every, get

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--query", required=True); a.add_argument("--name", default="Q1"); a.add_argument("--from", dest="since"); a.add_argument("--to", dest="until"); a.add_argument("--count", action="store_true", help="only say how many there are"); a.add_argument("--max", type=int, default=5000)
o = a.parse_args(); f, cfg = review(o.folder); until = o.until or cfg.get("cutoff")
if "*" in o.query or "?" in o.query: raise SystemExit("OpenAlex accepts no wildcards: write the variants with OR.")
F = "title_and_abstract.search:" + o.query.replace(",", " ") + (f",from_publication_date:{o.since}" if o.since else "") + (f",to_publication_date:{until}" if until else ""); out = f / "records/exports" / f"openalex_{o.name}.jsonl"
try:
    total = (get("works", filter=F, select="id", **{"per-page": 1}) or {}).get("meta", {}).get("count")
    if total is None: raise SystemExit("OpenAlex did not accept the query. Check the brackets and the quotes.")
    print(f"{total} works")
    if o.count: raise SystemExit(0)
    if total > o.max: raise SystemExit(f"More than --max {o.max}. Narrow the query or raise the limit. Nothing was saved.")
    if out.exists(): raise SystemExit(f"{out} already exists. Use another --name.")
    X = list({x["openalex"]: x for x in map(card, every(filter=F, select=FIELDS))}.values())          # a work repeated on two pages must not hide a missing one
except NoAnswer as e: raise SystemExit(f"NOT FINISHED, nothing was saved. {e}")
save_jsonl(out, X); note = "" if len(X) == total else f" The service announced {total}: search again before importing."
log(f, f"Search {o.name} in OpenAlex{f' from {o.since}' if o.since else ''}{f' to {until}' if until else ''}: {len(X)} works. Query: {o.query}.{note}"); print(f"{len(X)} saved in {out}.{note}")
print(f"Next: python import_records.py {o.folder} {out} --source OpenAlex --query {o.name} --expected {total}"); raise SystemExit(1 if note else 0)
