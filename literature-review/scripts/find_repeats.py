"""Find the same work under two records by the passages they share. It only proposes pairs: a thesis also shares passages with its articles, so a person decides.

python find_repeats.py my-review [--min 0.3]
Writes reading/repeats.csv with the share of the shorter text found in the other. The reference lists are not compared.
"""
import argparse, csv, re, zlib
from collections import Counter, defaultdict
from common import load_jsonl, norm_title, pages, review
from prepare_text import cut

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--min", type=float, default=.3); o = a.parse_args(); f, _ = review(o.folder); T = {r["id"]: r["title"] for r in load_jsonl(f / "records/records.jsonl")}; S = {}
for p in sorted((f / "texts/md").glob("*.md")):
    t = p.read_text(encoding="utf-8", errors="replace"); t = " ".join(c for _, c in cut(pages(t))[0]) or t; w = re.findall(r"[^\W\d_]{2,}", re.sub(r"<[^>]+>", " ", t.lower()))
    S[p.stem] = {h for h in (zlib.crc32(" ".join(w[k:k + 8]).encode()) for k in range(len(w) - 7)) if h % 4 == 0}
inv, C = defaultdict(list), Counter()
for i, s in S.items():
    for h in s: inv[h].append(i)
for l in inv.values():
    if 1 < len(l) <= 8:
        for x in range(len(l)):
            for y in range(x + 1, len(l)): C[l[x], l[y]] += 1
rows = sorted(([round(n / min(len(S[x]), len(S[y])), 3), x, y, T.get(x, ""), T.get(y, "")] for (x, y), n in C.items() if min(len(S[x]), len(S[y])) >= 25 and n / min(len(S[x]), len(S[y])) >= o.min), reverse=True)
N = defaultdict(list)
for i, t in T.items(): N[norm_title(t)].append(i)
known = {frozenset(r[1:3]) for r in rows}; rows += [["same title", l[0], y, T[l[0]], T[y]] for k, l in N.items() if len(k) >= 12 for y in l[1:] if frozenset((l[0], y)) not in known]
with open(f / "reading/repeats.csv", "w", encoding="utf-8-sig", newline="") as h: w = csv.writer(h); w.writerow(["shared", "a", "b", "title_a", "title_b"]); w.writerows(rows)
few = [i for i, s in S.items() if len(s) < 25]; print(f"{len(S)} texts compared, {len(rows)} pairs to look at." + (f" Too little text to compare: {', '.join(few[:15])}" if few else ""))
for r in rows[:40]: print(f"{r[0]}  {r[1]} {r[3][:60]!r}  ~  {r[2]} {r[4][:60]!r}")
