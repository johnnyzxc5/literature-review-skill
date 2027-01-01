"""Count every stage and draw a PRISMA-style diagram. If the numbers do not add up it says why and writes nothing.

python funnel.py my-review
Reads records/imports.json, records/records.jsonl, decisions.csv and versions.csv (two versions of a study are two reports and one study). Writes counts/funnel.json and counts/flow.svg.
"""
import argparse, csv
from collections import Counter
from html import escape
from common import load, load_jsonl, read_csv, review, save, versions

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); o = a.parse_args(); f, cfg = review(o.folder); R = {r["id"]: r for r in load_jsonl(f / "records/records.jsonl")}; I = load(f / "records/imports.json") if (f / "records/imports.json").exists() else []
D = {"screening": {}, "retrieval": {}, "quick": {}, "reading": {}}; V = versions(f); counted = set()
for r in read_csv(f / "decisions.csv"): D[r["stage"]][r["id"]] = r
P = [f"{i}: decided in {s} but not in the list" for s in D for i in D[s] if i not in R] + [f"{i}: versions.csv links it to {j}, which is not in the list" for i, j in V.items() if j not in R]
for i, r in D["quick"].items():
    if r["decision"] == "exclude": D["reading"].setdefault(i, r)          # what the quick pass discards counts as read and excluded
goes = lambda i: i in D["screening"] and D["screening"][i]["decision"] in ("pass", "include", "unclear")
P += [f"{i}: read in full although screening did not let it pass" for i in D["reading"] if i in R and not goes(i)] + [f"{i}: read, but marked as not obtained" for i in D["reading"] if D["retrieval"].get(i, {}).get("decision") == "not_obtained"]


def way(name, ids, imps):
    ids = [i for i in ids if i not in V or i in D["screening"]]          # a version linked before screening is a repeat, not a record to screen
    rows, untitled = sum(x["rows"] for x in imps), sum(x["without_title"] for x in imps); n = {"name": name, "rows": rows, "by_source": dict(sum((Counter({x["source"]: x["rows"]}) for x in imps), Counter())), "without_title": untitled, "duplicates": rows - untitled - len(ids), "records": len(ids)}
    if n["duplicates"] < 0: P.append(f"{name}: more records ({len(ids)}) than imported rows ({rows})")
    s = {i: D["screening"][i] for i in ids if i in D["screening"]}; t = [i for i in ids if goes(i)]; rd = {i: D["reading"][i] for i in t if i in D["reading"]}; no = [i for i in t if D["retrieval"].get(i, {}).get("decision") == "not_obtained"]
    n["screening"] = {"decided": len(s), "pending": len(ids) - len(s), "excluded": sum(x["decision"] == "exclude" for x in s.values()), "without_abstract": sum(x["decision"] == "no_abstract" for x in s.values()), "to_full_text": len(t)}
    n["full_text"] = {"not_obtained": len(no), "read": len(rd), "pending": len(t) - len(no) - len(rd), "excluded_by_reason": dict(Counter(x["reason"] for x in rd.values() if x["decision"] == "exclude").most_common()), "outcomes": dict(Counter(x["decision"] for x in rd.values()).most_common())}
    inc = {V.get(i, i) for i, x in rd.items() if x["decision"] == "include"}; n["reports_included"] = n["full_text"]["outcomes"].get("include", 0); n["included"] = len(inc - counted); counted.update(inc)
    if len(s) != n["screening"]["excluded"] + n["screening"]["without_abstract"] + len(t): P.append(f"{name}: the screening decisions do not add up")
    return n


W = [way("Databases", [i for i, r in R.items() if not r["round"]], [x for x in I if not x["round"]])] + [way(f"Citations, round {k}", [i for i, r in R.items() if r["round"] == k], [x for x in I if x["round"] == k]) for k in sorted({r["round"] for r in R.values() if r["round"]})]
if P: raise SystemExit("The numbers do not add up. Nothing was written.\n" + "\n".join(P[:25]))
out = {"ways": W, "included": sum(w["included"] for w in W), "pending": sum(w["screening"]["pending"] + w["screening"]["without_abstract"] + w["full_text"]["pending"] for w in W)}; save(f / "counts/funnel.json", out)
box = lambda x, y, w, L, side=False: f'<rect x="{x}" y="{y}" width="{w}" height="{16 + 17 * len(L)}" rx="6" fill="{"#fff" if side else "#eef4fc"}" stroke="{"#8a94a3" if side else "#257de0"}"/>' + "".join(f'<text x="{x + 10}" y="{y + 21 + 17 * k}"{" font-weight=" + chr(34) + "500" + chr(34) if not k else ""}>{escape(str(t))}</text>' for k, t in enumerate(L))
G, CW, H = [], 520, 0
for c, w in enumerate(W):
    x, y, s, t = 20 + c * CW, 50, w["screening"], w["full_text"]; G.append(f'<text x="{x}" y="32" font-size="16" font-weight="500">{escape(w["name"])}</text>')
    steps = [([f"Rows found: {w['rows']}"] + [f"{k}: {v}" for k, v in w["by_source"].items()][:8], [f"Repeated: {w['duplicates']}"] + ([f"Without title: {w['without_title']}"] if w["without_title"] else [])),
             ([f"Records screened: {s['decided']} of {w['records']}"], [f"Excluded: {s['excluded']}"] + ([f"Waiting for an abstract: {s['without_abstract']}"] if s["without_abstract"] else [])),
             ([f"Full texts sought: {s['to_full_text']}"], [f"Not obtained: {t['not_obtained']}"]),
             ([f"Full texts read: {t['read']}"] + ([f"Still to read: {t['pending']}"] if t["pending"] else []), [f"Excluded: {sum(t['excluded_by_reason'].values())}"] + [f"{k}: {v} ({cfg['exclusion_reasons'].get(k, '')[:26]})" for k, v in list(t["excluded_by_reason"].items())[:8]] + [f"{k}: {v}" for k, v in t["outcomes"].items() if k not in ("include", "exclude")]),
             ([f"Studies included: {w['included']}"] + ([f"in {w['reports_included']} reports"] if w["reports_included"] != w["included"] else []), None)]
    for k, (L, S) in enumerate(steps):
        h = 16 + 17 * max(len(L), len(S or [])); G.append(box(x, y, 230, L)); mid = y + 14
        if S: G += [box(x + 265, y, 225, S, True), f'<path d="M{x + 230} {mid}H{x + 263}" stroke="#8a94a3" marker-end="url(#m)"/>']
        if k < len(steps) - 1: G.append(f'<path d="M{x + 115} {y + 16 + 17 * len(L)}V{y + h + 24}" stroke="#257de0" marker-end="url(#m)"/>')
        y += h + 26; H = max(H, y)
(f / "counts/flow.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(W) * CW + 10} {H + 30}" font-family="system-ui,sans-serif" font-size="13" fill="none"><defs><marker id="m" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="#5b6675"/></marker><style>text{{fill:#1c2430}}</style></defs><rect width="100%" height="100%" fill="#fff"/>' + "".join(G) + f'<text x="20" y="{H + 14}" font-size="14" font-weight="500">Total included: {out["included"]}. Still open: {out["pending"]}.</text></svg>\n', encoding="utf-8", newline="\n")
for w in W: print(f"{w['name']}: {w['rows']} rows, {w['duplicates']} repeated, {w['records']} records | screening: {w['screening']} | full text: {w['full_text']}")
print(f"Included: {out['included']}. Still open: {out['pending']}. Diagram in {f / 'counts/flow.svg'}")
