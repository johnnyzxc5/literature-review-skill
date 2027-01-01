"""One round of citation tracking with OpenAlex: what the seeds cite and who cites them.

python snowball.py my-review --round 1 --seeds seeds.txt [--only references]
seeds.txt has one record id per line; without it, every study whose latest reading decision is 'include' and that was not tracked before.
Set OPENALEX_API_KEY (free key from openalex.org): without it the allowance is about a hundred requests a day. An interrupted run resumes: a seed is marked as done only when all its answers arrived.
Writes citations/round<N>/found.jsonl (ready for import_records.py --round N), set_aside.jsonl (not to be read, with the reason), not_received.txt (works listed whose details never arrived) and citations/relations.csv for the map.
"""
import argparse, csv, json, os, re, time, urllib.error, urllib.parse, urllib.request
from datetime import date
from pathlib import Path
from common import load, load_jsonl, locate, log, norm_doi, norm_title, read_csv, review, save, save_jsonl

KEY = os.environ.get("OPENALEX_API_KEY", ""); FIELDS = "id,doi,title,publication_date,publication_year,type,abstract_inverted_index,authorships,primary_location"


class NoAnswer(Exception): "The service did not answer. This is not the same as 'not found'."


def get(route, **q):
    if KEY: q["api_key"] = KEY
    u = "https://api.openalex.org/" + route + ("?" + urllib.parse.urlencode(q, safe=":|,*") if q else "")
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "literature-review-client"}), timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code in (401, 403): raise NoAnswer(f"OpenAlex refused the request ({e.code}). Check OPENALEX_API_KEY.")
            why = f"HTTP {e.code}"
        except Exception as e: why = type(e).__name__
        time.sleep(2 * (k + 1))
    raise NoAnswer(f"OpenAlex does not answer ({why}). Daily credits may be used up; run the same command later" + ("." if KEY else ", or set OPENALEX_API_KEY: without a key the allowance is about a hundred requests a day."))


def every(**q):
    """All the results of a list, page after page. Without a key OpenAlex refuses the cursor (401) and numbered pages end at 10,000 results."""
    cur, n = "*", 1
    while True:
        x = get("works", **q, **({"cursor": cur} if KEY else {"page": n}), **{"per-page": 200}) or {}; Y, m = x.get("results") or [], x.get("meta") or {}; cur = m.get("next_cursor")
        if not KEY and (m.get("count") or 0) > 10000: raise NoAnswer(f"The list has {m['count']} results and without a key OpenAlex gives only the first 10,000. Set OPENALEX_API_KEY.")
        yield from Y
        if not Y or (not cur if KEY else n * 200 >= (m.get("count") or 0)): return
        n += 1


short = lambda w: str(w or "").split("/")[-1]


def resolve(r):
    W = {short(w) for w in re.findall(r"W\d+", str(r.get("openalex") or ""))}
    for d in [r["doi"]] * bool(r["doi"]) + ["10.48550/arxiv." + r["arxiv"]] * bool(r["arxiv"]):
        x = get("works/doi:" + urllib.parse.quote(d, safe="/.:()"), select="id"); W |= {short(x["id"])} if x else set()
    if not W:
        x = get("works", filter="title.search:" + re.sub(r"[,|:&?]", " ", r["title"])[:180], select="id,title", **{"per-page": 5})
        W |= {short(y["id"]) for y in (x or {}).get("results", []) if norm_title(y["title"]) == norm_title(r["title"])}
    return sorted(W)


def card(x):
    inv = x.get("abstract_inverted_index") or {}; d = norm_doi(x.get("doi")); loc = x.get("primary_location") or {}
    return {"openalex": short(x["id"]), "title": x.get("title") or "", "doi": d, "year": x.get("publication_year"), "date": x.get("publication_date"), "type": x.get("type") or "", "venue": (loc.get("source") or {}).get("display_name") or "",
            "authors": "; ".join((y.get("author") or {}).get("display_name") or "" for y in (x.get("authorships") or [])[:10]), "abstract": " ".join(w for _, w in sorted((n, w) for w, ns in inv.items() for n in ns))}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("--round", type=int, required=True); a.add_argument("--seeds"); a.add_argument("--only", choices=["references", "citations"]); a.add_argument("--count", action="store_true", help="only say how many relations there would be")
    o = a.parse_args(); f, cfg = review(o.folder); C = f / "citations"; D = C / f"round{o.round}"; D.mkdir(parents=True, exist_ok=True); R = {r["id"]: r for r in load_jsonl(f / "records/records.jsonl")}
    ids = load(C / "ids.json") if (C / "ids.json").exists() else {}; done = load(C / "tracked.json") if (C / "tracked.json").exists() else {}
    if o.seeds: S = locate(f, o.seeds)[0].read_text(encoding="utf-8-sig").split()
    else: S = [i for i, d in {r["id"]: r["decision"] for r in read_csv(f / "decisions.csv") if r["stage"] == "reading"}.items() if d == "include"]
    if bad := [i for i in S if i not in R]: raise SystemExit("Unknown ids: " + ", ".join(bad[:10]))
    want = ["references", "citations"] if not o.only else [o.only]; todo = [i for i in S if not set(want) <= set(done.get(i, {}))]; seen = {(x["from"], x["to"]) for x in read_csv(C / "relations.csv")} if (C / "relations.csv").exists() else set()
    print(f"{len(S)} seeds, {len(todo)} to track"); lost, no_refs, gap, total = [], [], [], 0; failed = None
    try:
        for n, i in enumerate(todo, 1):
            if i not in ids: ids[i] = resolve(R[i]); save(C / "ids.json", ids)
            if not ids[i]: lost.append(i); continue
            X = [x for w in ids[i] if (x := get("works/" + w, select="id,referenced_works,cited_by_count"))]; refs = {short(y) for x in X for y in x.get("referenced_works") or []}; no_refs += [i] * (not refs)
            if o.count: k = len(refs) + sum(x["cited_by_count"] for x in X); total += k; print(f"{i}: {k}"); continue
            new = [(w, y, "references") for w in ids[i][:1] for y in refs] if "references" in want else []
            if "citations" in want:
                for w in ids[i]: new += [(short(y["id"]), ids[i][0], "citations") for y in every(filter="cites:" + w, select="id")]
            head = not (C / "relations.csv").exists()
            with open(C / "relations.csv", "a", encoding="utf-8", newline="") as h:
                w = csv.writer(h, lineterminator="\n"); w.writerows([["from", "to", "seed", "way", "index", "round", "date"]] * head + [[p, q, i, way, "OpenAlex", o.round, f"{date.today()}"] for p, q, way in new if (p, q) not in seen]); seen |= {(p, q) for p, q, _ in new}
            done.setdefault(i, {}).update({k: f"{date.today()}" for k in want}); save(C / "tracked.json", done); print(f"{n}/{len(todo)} {i}: {len(new)} relations")
        if o.count: print(f"{total} relations in all. Nothing was collected."); return 0
        have = {x["openalex"] for x in load_jsonl(D / "found.jsonl")} | {x["openalex"] for x in load_jsonl(D / "set_aside.jsonl")}; seedW = {w for v in ids.values() for w in v}
        need = sorted({w for x in read_csv(C / "relations.csv") if int(x["round"]) == o.round for w in (x["from"], x["to"])} - have - seedW) if (C / "relations.csv").exists() else []
        for k in range(0, len(need), 50):
            x = get("works", filter="openalex:" + "|".join(need[k:k + 50]), select=FIELDS, **{"per-page": 50}) or {}; G = [card(y) for y in x.get("results", [])]
            for y in G: y["why"] = "after the cut-off date" if cfg.get("cutoff") and (y["date"] or "") > cfg["cutoff"] else "no title" if not y["title"] else ""
            save_jsonl(D / "found.jsonl", load_jsonl(D / "found.jsonl") + [{q: v for q, v in y.items() if q != "why"} for y in G if not y["why"]]); save_jsonl(D / "set_aside.jsonl", load_jsonl(D / "set_aside.jsonl") + [y for y in G if y["why"]])
            if (k // 50) % 10 == 9: print(f"details of {k + 50} of {len(need)} works")
        got = {x["openalex"] for x in load_jsonl(D / "found.jsonl")} | {x["openalex"] for x in load_jsonl(D / "set_aside.jsonl")}; gap = [w for w in need if w not in got]; (D / "not_received.txt").write_text("".join(w + "\n" for w in gap), encoding="utf-8", newline="\n")
    except NoAnswer as e: failed = str(e)
    F, A = load_jsonl(D / "found.jsonl"), load_jsonl(D / "set_aside.jsonl"); msg = f"Citation round {o.round}: {len(S)} seeds, {len(F)} works found, {len(A)} set aside unread (see set_aside.jsonl)"
    if lost: msg += f"; {len(lost)} seeds are not in OpenAlex: {', '.join(lost[:20])}"
    if no_refs: msg += f"; {len(no_refs)} have no references there, take them from the text: {', '.join(no_refs[:20])}"
    if gap: msg += f"; the details of {len(gap)} works did not arrive (see not_received.txt; the same command asks for them again)"
    if failed: print("NOT FINISHED. " + failed); log(f, msg + ". Not finished: the service stopped answering."); return 2
    log(f, msg + "."); print(msg); print(f"Next: python import_records.py {o.folder} {D / 'found.jsonl'} --source OpenAlex --query round{o.round} --round {o.round}"); return 0


if __name__ == "__main__": raise SystemExit(main())
