"""Check that every quote is on the page it claims. Finds, anywhere in the answers, objects with the fields 'page' and 'quote'.

python check_quotes.py my-review "reading/answers/modelA/*.json" "extraction/*.json"
Each answer needs 'id'. Paths may be relative to the review folder. A quote may start on its page and end on the next one. An answer without any quote is an error.
A quote in its place proves that the sentence exists, not that it supports the value.
"""
import argparse, json, re
from collections import Counter
from common import load_jsonl, locate, norm_text, pages, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("answers", nargs="+"); o = a.parse_args(); f, _ = review(o.folder)


def walk(x, path=""):
    if isinstance(x, dict):
        if "quote" in x: yield path or "answer", x
        for k, v in x.items(): yield from walk(v, f"{path}.{k}".strip("."))
    elif isinstance(x, list):
        for k, v in enumerate(x): yield from walk(v, f"{path}[{k}]")


def on_page(c, P, g):
    here, after = P.get(g, ""), P.get(g + 1, "")
    return c in here or (len(c) > 1 and c in here[-(len(c) - 1):] + after[:len(c) - 1])


n, docs = Counter(), 0
for p in locate(f, o.answers):
    A = load_jsonl(p) if p.suffix == ".jsonl" else json.loads(p.read_text(encoding="utf-8-sig")); A = A if isinstance(A, list) else [A]
    for x in A:
        i = x.get("id"); src = f / "texts/md" / f"{i}.md"; docs += 1
        if not src.exists(): print(f"{p.name}, {i}: there is no text to check against"); n["no text"] += 1; continue
        T = pages(src.read_text(encoding="utf-8", errors="replace")); P = {k: norm_text(v) for k, v in T}; Q = list(walk(x))
        if not Q: print(f"{i}: the answer has no quotes at all"); n["answer without quotes"] += 1
        for where, q in Q:
            c = norm_text(q["quote"]); G = [int(y) for y in re.findall(r"\d+", str(q.get("page", "")))]
            if not c:
                if str(q.get("value", "")) in ("not_reported", "not_applicable"): n["silent"] += 1
                else: n["empty"] += 1; print(f"{i} {where}: no quote")
            elif len(c) < 12: n["too short"] += 1; print(f"{i} {where}: too short to prove anything: {q['quote']!r}")
            elif not G: n["no page"] += 1; print(f"{i} {where}: no page number")
            elif any(on_page(c, P, g) for g in G): n["in place"] += 1
            else:
                E = [k for k, v in P.items() if c in v]; L = {k: norm_text(v, False) for k, v in T}; loose = not E and any(on_page(norm_text(q["quote"], False), L, g) for g in G)
                n["other page" if E else "number differs" if loose else "not found"] += 1
                print(f"{i} {where}: " + (f"page {q['page']} should be {E[:4]}" if E else f"the words are there, but a decimal point, comma or sign differs (page {q['page']})" if loose else f"not in the text (page {q['page']})") + f": {q['quote'][:90]!r}")
print(f"{docs} answers | {dict(n)}")
raise SystemExit(1 if set(n) - {"in place", "silent"} else 0)
