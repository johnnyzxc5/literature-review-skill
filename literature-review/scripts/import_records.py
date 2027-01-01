"""Import search exports and join duplicates. Nothing is deleted: a record keeps every source that brought it.

python import_records.py my-review exports/scopus.csv --source Scopus --query Q1 --expected 1137
python import_records.py my-review seeds.csv --source "Known papers"              the papers you already had
python import_records.py my-review found_abstracts.csv --fill                      only fill empty fields of records already in the list (id, DOI, arXiv id or title)
Reads CSV and TSV with a title column, RIS, BibTeX, JSONL, PubMed text and Web of Science text. A file it does not recognise is refused.
Two records are joined when DOI, arXiv id, OpenAlex id or a long title agree and nothing contradicts it. If something does (same title with another DOI, same DOI with another title), both stay and are listed in records/to_check.csv; write the real repeats in versions.csv.
Use --round 1 (2, 3...) for records found by citation tracking. Rows already imported from the same source and query are not counted again.
"""
import argparse, csv, difflib, hashlib, json, re, shutil, unicodedata
from collections import Counter
from datetime import date
from io import StringIO
from pathlib import Path
from common import load, load_jsonl, log, norm_arxiv, norm_doi, norm_title, review, save, save_jsonl

NAMES = {"title": ["title", "document title", "article title", "ti", "t1"], "abstract": ["abstract", "ab", "n2"], "doi": ["doi", "do", "di"],
         "year": ["year", "publication year", "publication_year", "py", "y1", "dp"], "authors": ["authors", "author", "author full names", "au", "a1", "fau"],
         "venue": ["source title", "publication title", "journal", "journaltitle", "booktitle", "venue", "t2", "jo", "jf", "jt", "so"], "type": ["document type", "type", "ty", "dt"], "arxiv": ["arxiv", "eprint"], "openalex": ["openalex"]}
FIELDS = ("abstract", "doi", "arxiv", "year", "authors", "venue", "type", "openalex")
ACCENT = {'"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302", "~": "\u0303", "=": "\u0304", ".": "\u0307", "u": "\u0306", "v": "\u030c", "H": "\u030b", "c": "\u0327", "k": "\u0328", "r": "\u030a", "d": "\u0323"}
LETTER = {"ss": "ß", "o": "ø", "O": "Ø", "ae": "æ", "AE": "Æ", "oe": "œ", "l": "ł", "L": "Ł", "aa": "å", "AA": "Å", "i": "i", "j": "j"}


def text(p):
    b = Path(p).read_bytes()
    return b.decode("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace").replace("\r\n", "\n").replace("\r", "\n")


def detex(s):
    s = re.sub(r"\\([\"'`^~=.])\s*\{?\s*\\?([A-Za-z])\s*\}?", lambda m: m.group(2) + ACCENT[m.group(1)], s)
    s = re.sub(r"\\([uvHckrd])(?:\s*\{\s*\\?([A-Za-z])\s*\}|\s+([A-Za-z]))", lambda m: (m.group(2) or m.group(3)) + ACCENT[m.group(1)], s)
    s = re.sub(r"\\(ss|ae|AE|oe|aa|AA|[oOlLij])(?![A-Za-z])\s?", lambda m: LETTER[m.group(1)], s)
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", re.sub(r"[{}]", "", re.sub(r"\\([&%_$#])", r"\1", s)))).strip()


def tagged(t, tag, more, start, end=None):
    """Formats with one tag per line: RIS, PubMed, Web of Science."""
    out, cur, last = [], None, None
    for line in t.split("\n"):
        m = re.match(tag, line)
        if m and m.group(1) == start: cur, last = {}, None; out.append(cur)
        if cur is None: continue
        if m and m.group(1) == end: cur = None; continue
        if m:
            last = m.group(1).lower(); v = (m.group(2) or "").strip()
            if last in ("au", "a1", "fau") and last in cur: cur[last] += "; " + v
            elif last in ("aid", "lid"): cur["doi"] = cur.get("doi") or (v[:-5].strip() if v.endswith("[doi]") else ""); last = None
            elif not cur.get(last): cur[last] = v
            else: last = None
        elif last and re.match(more, line): cur[last] += ("; " if last == "au" and start == "PT" else " ") + line.strip()
    return out


def bib(t):
    out, bad = [], []
    for m in re.finditer(r"^[ \t]*@[ \t]*(\w+)[ \t\n]*\{", t, re.M):
        if m.group(1).lower() in ("comment", "string", "preamble"): continue
        k = re.compile(r"([^,=]*),").match(t, m.end()); r, i, whole = {"type": m.group(1).lower()}, k.end() if k else len(t), False
        while i < len(t):
            if e := re.compile(r"[\s,]*\}").match(t, i): whole = True; break
            q = re.compile(r"[\s,]*([\w\-:.+]+)\s*=\s*").match(t, i)
            if not q: break
            i, v = q.end(), ""
            while i < len(t):
                if t[i] in '{"':
                    j, d, close = i + 1, 0, "}" if t[i] == "{" else '"'
                    while j < len(t) and not (t[j] == close and d == 0): d += (t[j] == "{") - (t[j] == "}"); j += 1
                    v += t[i + 1:j]; i = j + 1
                else: j = re.compile(r"[,}\n#]|$").search(t, i).start(); v += t[i:j].strip(); i = j
                if c := re.compile(r"\s*#\s*").match(t, i): i = c.end()
                else: break
            r[q.group(1).lower()] = detex(v)
        if r.get("author"): r["author"] = re.sub(r"\s+and\s+", "; ", r["author"])
        if whole and r.get("title"): out.append(r)
        else: bad.append((k.group(1).strip() if k else "?") + (" (no title)" if whole else " (cannot be read)"))
    if bad: raise SystemExit(f"BibTeX: {len(bad)} of {len(bad) + len(out)} entries cannot be used: {'; '.join(bad[:12])}. Nothing was imported.")
    return out


def read(p):
    s = Path(p).suffix.lower()
    if s == ".jsonl": return load_jsonl(p)
    t = text(p); head = t.lstrip().split("\n", 1)[0]
    if s == ".bib": X = bib(t)
    elif re.search(r"^TY  ?-", t, re.M):
        X = tagged(t, r"^([A-Z][A-Z0-9])  ?- ?(.*)$", r"\s*\S", "TY", "ER"); a, b = (len(re.findall(rf"^{q}  ?-", t, re.M)) for q in ("TY", "ER"))
        if a != b: raise SystemExit(f"{p}: {a} records begin and {b} end. The export looks cut. Nothing was imported.")
    elif re.search(r"^PMID- ", t, re.M): X = tagged(t, r"^([A-Z]{2,4}) *- (.*)$", r" {6}\S", "PMID")
    elif re.search(r"^PT [JCBSP]\b", t, re.M) and re.search(r"^ER\s*$", t, re.M): X = tagged(t, r"^([A-Z][A-Z0-9])(?: (.*)|\s*)$", r" {3}\S", "PT", "ER")
    elif s in (".csv", ".tsv") or (s == ".txt" and "\t" in head):
        X = list(csv.DictReader(StringIO(t.lstrip("\ufeff"), newline=""), delimiter="\t" if "\t" in head and head.count("\t") > head.count(",") else ";" if head.count(";") > head.count(",") else ","))
        if X and not {str(k).strip().lower() for k in X[0] if k} & set(NAMES["title"]): raise SystemExit(f"{p}: no title column. Columns found: {', '.join(map(str, X[0]))[:300]}. Nothing was imported.")
    else: raise SystemExit(f"{p}: format not recognised. Export it as CSV, RIS, BibTeX, PubMed or Web of Science text. Nothing was imported.")
    if not X: raise SystemExit(f"{p}: no records found in it. Nothing was imported.")
    return X


def clean(r):
    low = {str(k).strip().lower(): v for k, v in r.items() if k}
    x = {k: next((low[n] for n in ns if low.get(n)), "") for k, ns in NAMES.items()}
    x["authors"] = "; ".join(x["authors"]) if isinstance(x["authors"], list) else str(x["authors"])
    x["abstract"] = "" if re.match(r"\s*\[?no abstract", str(x["abstract"]), re.I) else re.sub(r"\s+", " ", str(x["abstract"])).strip()
    x["title"] = re.sub(r"\s+", " ", str(x["title"])).strip(); d = norm_doi(x["doi"])
    x["arxiv"] = norm_arxiv(d[15:]) if d.startswith("10.48550/arxiv.") else norm_arxiv(x["arxiv"]); x["doi"] = "" if d.startswith("10.48550/arxiv.") else d
    y = re.search(r"(1[89]|20)\d\d", str(x["year"])); x["year"] = int(y.group()) if y else None
    return x


def keys(r):
    t = norm_title(r["title"])
    return [k for k in (r["doi"] and "doi:" + r["doi"], r["arxiv"] and "ax:" + r["arxiv"], r.get("openalex") and "oa:" + str(r["openalex"]), len(t) >= 20 and "t:" + t) if k]


def against(h, x):
    """What contradicts that two records are the same work; empty if nothing does."""
    a, b = norm_title(h["title"]), norm_title(x["title"])
    if h["doi"] and x["doi"] and h["doi"] != x["doi"]: return "different DOI"
    if a and b and a not in b and b not in a and difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() < .6: return "different title"
    if not set(keys(h)) & {k for k in keys(x) if k[:2] != "t:"} and h["year"] and x["year"] and abs(h["year"] - x["year"]) > 2: return "years far apart"
    return ""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("files", nargs="+"); a.add_argument("--source"); a.add_argument("--query", default=""); a.add_argument("--expected", type=int, help="number of results shown by the database")
    a.add_argument("--round", type=int, default=0, help="0 = database search, 1.. = citation round"); a.add_argument("--fill", action="store_true", help="add nothing, only fill empty fields")
    o = a.parse_args(); f, cfg = review(o.folder); L = f / "records/records.jsonl"
    if not o.fill and not o.source: raise SystemExit("Say where these records come from with --source.")
    files = [Path(p) if Path(p).exists() else f / p for p in o.files]; I = load(f / "records/imports.json") if (f / "records/imports.json").exists() else []; rows, sha = [], []
    for p in files:
        if not p.exists(): raise SystemExit(f"{p} does not exist")
        sha.append(hashlib.sha256(p.read_bytes()).hexdigest())
        if not o.fill and any(sha[-1] in x["sha256"] for x in I): raise SystemExit(f"{p} was already imported. Nothing was changed.")
        x = read(p); rows += x; print(f"{p}: {len(x)} rows")
    if o.expected is not None and o.expected != len(rows): raise SystemExit(f"The files have {len(rows)} rows and you expected {o.expected}. Nothing was imported: check that the export is complete.")
    R = load_jsonl(L); idx, n = {}, Counter()
    for r in R:
        for k in keys(r) + ["id:" + r["id"]]: idx.setdefault(k, r)
    if o.fill:
        for raw in rows:
            x = clean(raw); i = str(raw.get("id") or raw.get("ID") or "").strip(); H = [idx["id:" + i]] if "id:" + i in idx else [idx[k] for k in keys(x) if k in idx][:1]
            if not H: n["not in the list"] += 1; continue
            if x["title"] and (why := against(H[0], x)): n["not filled: " + why] += 1; print(f"{H[0]['id']}: {why}, left as it is"); continue
            got = [k for k in FIELDS if not H[0].get(k) and x.get(k)]; H[0].update({k: x[k] for k in got}); n["filled"] += bool(got); n["nothing new"] += not got
        for r in R: r["flags"] = [q for q in r["flags"] if q != "no abstract"] + ([] if r["abstract"] else ["no abstract"])
        shutil.copy(L, f / "records/records.before.jsonl"); save_jsonl(L, R); log(f, f"Filled empty fields from {', '.join(p.name for p in files)}: {dict(n)}. {sum(not r['abstract'] for r in R)} records still without abstract."); print(dict(n)); return
    S = f / "records/rows_seen.txt"; tag = [o.source, o.query]; seen = set(S.read_text(encoding="utf-8").split()) if S.exists() else set(); H = [hashlib.sha256(json.dumps([tag, o.round, clean(r)], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20] for r in rows]
    old = sum(h in seen for h in H); rows = [r for r, h in zip(rows, H) if h not in seen]
    if not rows: raise SystemExit("Every row had already been imported from this source and query. Nothing was changed.")
    prefix = f"C{o.round}_" if o.round else "R"; num = max([int(re.search(r"(\d+)$", r["id"]).group(1)) for r in R if r["id"].startswith(prefix)] or [0]); C = []
    for raw in rows:
        x = clean(raw)
        if not x["title"]: n["without title, skipped"] += 1; continue
        hits = list({id(idx[k]): idx[k] for k in keys(x) if k in idx}.values()); same = [h for h in hits if not against(h, x)]; other = [(h, against(h, x)) for h in hits if against(h, x)]
        if same:
            h = same[0]; n["already known"] += 1
            if tag not in h["sources"]: h["sources"].append(tag)
            for k in FIELDS:
                if not h.get(k) and x.get(k): h[k] = x[k]
            C += [(h, q, "one row matches both") for q in same[1:]]
        else:
            num += 1; h = {"id": f"{prefix}{num:05d}", **x, "sources": [tag], "round": o.round, "flags": []}; R.append(h); n["new"] += 1; C += [(h, q, why) for q, why in other]
        for k in keys(h) + ["id:" + h["id"]]: idx.setdefault(k, h)
    for h, q, _ in C:
        for u, v in ((h, q), (q, h)): u["flags"] = sorted(set(u["flags"]) | {f"possible duplicate of {v['id']}"})
    for r in R: r["flags"] = [q for q in r["flags"] if q != "no abstract"] + ([] if r["abstract"] else ["no abstract"])
    if L.exists(): shutil.copy(L, f / "records/records.before.jsonl")
    save_jsonl(L, R); T = f / "records/to_check.csv"; new = not T.exists()
    if C:
        with open(T, "a", encoding="utf-8", newline="") as h:
            w = csv.writer(h); w.writerows(([["id", "maybe_same_as", "why_kept_apart", "title", "other_title", "doi", "other_doi", "year", "other_year"]] if new else []) + [[u["id"], v["id"], why, u["title"], v["title"], u["doi"], v["doi"], u["year"], v["year"]] for u, v, why in C])
        n["kept apart, to check"] = len(C)
    with open(S, "a", encoding="utf-8", newline="\n") as h: h.write("".join(q + "\n" for q in H if q not in seen))
    I.append({"date": f"{date.today()}", "source": o.source, "query": o.query, "round": o.round, "files": [p.name for p in files], "sha256": sha, "rows": len(rows), "rows_imported_before": old, "without_title": n["without title, skipped"], "new": n["new"], "known": n["already known"]}); save(f / "records/imports.json", I)
    log(f, f"Imported {len(rows)} rows from {o.source} {o.query}: {dict(n)}{f'; {old} more had been imported before' if old else ''}. The list has {len(R)} records, {sum(not r['abstract'] for r in R)} without abstract.")
    print(dict(n), f"| {old} imported before" if old else "", "| total", len(R), "| without abstract", sum(not r["abstract"] for r in R))
    if C: print(f"{len(C)} pairs may be the same work but something contradicts it. Look at {T} and write the real repeats in versions.csv.")


if __name__ == "__main__": main()
