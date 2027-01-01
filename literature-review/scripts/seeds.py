"""The papers you already trust: check that they exist, and measure how many the search finds.

python seeds.py my-review --verify            look each one up in OpenAlex by DOI, arXiv id or title; fills verified_on, and the DOI if it was empty, in seeds.csv
python seeds.py my-review --recall            how many of the verified ones are in the list of records thanks to a search (tuning seeds and held-back seeds apart)
seeds.csv has the columns title, authors, doi, arxiv, origin, held_back (yes or empty) and verified_on. Fill in the authors as you were given them: a real title with other people's names is a mistake or an invention, and is only noticed by comparing them. To screen the seeds too, or to use them in snowball.py, import them: import_records.py my-review seeds.csv --source "Known papers"
"""
import argparse, csv, difflib, re, shutil, unicodedata
from datetime import date
from common import load_jsonl, log, norm_arxiv, norm_doi, norm_title, read_csv, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--verify", action="store_true"); a.add_argument("--recall", action="store_true"); a.add_argument("--seed-source", default="Known papers", help="records brought only by this source do not count as found")
o = a.parse_args(); f, _ = review(o.folder); p = f / "seeds.csv"; S = read_csv(p); bad = 0
if not S: raise SystemExit("seeds.csv is empty.")
if not (o.verify or o.recall): raise SystemExit("Choose --verify or --recall.")
names = lambda s: set(re.findall(r"[a-z]{3,}", unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower())) - {"and"}
if o.verify:
    from snowball import FIELDS, NoAnswer, card, get
    for s in S:
        if s.get("verified_on"): continue
        t, d, ax = norm_title(s["title"]), norm_doi(s.get("doi")), norm_arxiv(s.get("arxiv")); X = []
        try:
            for q in ([d] if d else []) + (["10.48550/arxiv." + ax] if ax else []):
                if x := get("works/doi:" + q, select=FIELDS): X.append(card(x))
            if not X: X = [card(x) for x in (get("works", filter="title.search:" + "".join(c if c.isalnum() else " " for c in s["title"])[:180], select=FIELDS, **{"per-page": 5}) or {}).get("results", [])]
        except NoAnswer as e: raise SystemExit(f"NOT FINISHED. {e} What was already verified is not saved; run it again.")
        best = max(X, key=lambda x: difflib.SequenceMatcher(None, t, norm_title(x["title"])).ratio(), default=None); r = difflib.SequenceMatcher(None, t, norm_title(best["title"])).ratio() if best else 0
        who = "; ".join(best["authors"].split("; ")[:4]) if best else ""
        if r > .9 and names(s.get("authors")) and names(best["authors"]) and not names(s.get("authors")) & names(best["authors"]): bad += 1; print(f"OTHER AUTHORS  {best['title'][:80]} | you were given: {s['authors'][:80]} | the index says: {who} | {best['doi']}. Look at it by hand.")
        elif r > .9:
            s["verified_on"] = f"{date.today()}"; print(f"ok         {best['title'][:80]} | {best['year']} | {who} | {best['doi'] or 'no DOI'}" + ("" if s.get("authors") else " | authors not given: compare them yourself"))
            if "doi" in s and not d and not ax: s["doi"] = best["doi"]
        else: bad += 1; print(f"NOT FOUND  {s['title'][:80]}" + (f" | the identifier or the closest title is: {best['title'][:80]}" if best else "") + ". Look for it by hand; it may not exist.")
    shutil.copy(p, f / "seeds.before.csv")
    with open(p, "w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(S[0]), extrasaction="ignore"); w.writeheader(); w.writerows(S)
    log(f, f"Seeds verified in OpenAlex: {len(S) - bad} of {len(S)}{'; the rest were not found and need a person' if bad else ''}.")
if o.recall:
    doubt = [s for s in S if not s.get("verified_on")]
    if doubt and len(doubt) < len(S): S = [s for s in S if s.get("verified_on")]; print("Left out, because --verify did not confirm that they exist: " + "; ".join(s["title"][:80] for s in doubt))
    elif doubt: print("No seed has been verified yet. Run --verify first: an invented paper lowers the recall of a good search.")
    R = [r for r in load_jsonl(f / "records/records.jsonl") if any(x[0] != o.seed_source for x in r["sources"]) and not r["round"]]; K = {k for r in R for k in ("d" + r["doi"] if r["doi"] else "", "a" + r["arxiv"] if r["arxiv"] else "", "t" + norm_title(r["title"])) if k}
    for name, G in (("tuning", [s for s in S if not s.get("held_back")]), ("held back", [s for s in S if s.get("held_back")])):
        miss = [s["title"] for s in G if not {"d" + norm_doi(s.get("doi")), "a" + norm_arxiv(s.get("arxiv")), "t" + norm_title(s["title"])} - {"d", "a", "t"} & K]
        print(f"{name}: {len(G) - len(miss)} of {len(G)} found by a search" + "".join(f"\n   missing: {t[:100]}" for t in miss))
        if G: log(f, f"Recall, {name} seeds: {len(G) - len(miss)} of {len(G)}.")
    print("Only the held-back ones say something about the search, and only the first time you look.")
raise SystemExit(1 if bad else 0)
