"""Prepare page-marked texts for blind reading: drop the reference list, leave images out, split into blocks of about 8,000 tokens.

python prepare_text.py my-review R00001 R00002 [--strip "Downloaded from .*"]
Writes reading/blind/<id>/ and keeps what it removed in texts/removed/<id>.md. A page is dropped only if it holds no running text of its own, so appendices, tables and figures after the bibliography stay.
Look at reading/removed_report.csv, and open a sample of texts/removed/, before the first reading.
"""
import argparse, csv, re, shutil
from common import load_jsonl, log, pages, review

MARKS = re.compile(r"\b(?:1[89]|20)\d\d[a-z]?\b|\b[A-Z]\.(?=[\s,;A-Z-])|arXiv|\bpp?\. ?\d|\bvol\.|\bno\.|\bdoi\b|https?://|\d+\s*\(\d+\)|\d+\s*[-\u2013]+\s*\d+|\bet al|\bIn Proc|Proceedings|Conference|Journal|\bJ\. |Trans\.|\bPhys\.|Univ|Press\b|Springer|Elsevier|Wiley|IEEE|Thesis|\beds?\.", re.I)
SPEECH = set("is are was were be been we our us that which this these those it has have had can could may will would they their he she but then if so there thus hence son que se fue nos esta este pero cuando como est sont qui nous ce cette ne pas mais ist sind wird wir dass nicht".split())
DATED = re.compile(r"\b(?:1[89]|20)\d\d[a-z]?\b|arXiv|\bdoi\b", re.I)
ENTRY = re.compile(r"^\s*(?:[-*]\s+)?(?:<[^>]+>\s*)*(?:\[\s*[\w+.-]{1,12}\s*\]|\(\d+\)|\d{1,4}[.)]?\s|[A-Z][\w'\u2019-]+,?\s+(?:[A-Z]\.|[A-Z]{1,3}\b)|(?:[A-Z]\.[\s-]?){1,3}\s*[A-Z])")
FOREIGN = re.compile(r"ProQuest Number|INFORMATION TO ALL USERS|Creative Commons|E-mail address|received (?:his|her|the|a) (?:B|Ph|M)|(?:his|her|their) research interests|Publisher.s Note", re.I)
KEYPART = re.compile(r"^\s*(?:<span[^>]*></span>\s*)*(?:\*\*)?(?:Appendix|Supplementa|Figure|Fig\.|Table|Theorem|Proof|Lemma|Proposition|A\.?\d|S\d)|!\[|\$\$|^\|", re.I | re.M)
REF = re.compile(r"^[ \t]*(?:#{1,6}[ \t]*)?(?:<span[^>]*></span>[ \t]*)*\**[ \t]*(?:(?:\d+|[IVX]+)\.?[ \t]+)?(?:references?(?: and notes)?|bibliography|literature cited|works cited|referencias|bibliograf[ií]a|r[ée]f[ée]rences|bibliographie|literatur(?:verzeichnis)?)[ \t]*:?\**[ \t]*$", re.I | re.M)
HEAD = re.compile(r"^(?:#{1,6}\s+\S|(?:Appendix|Appendices|Supplementary)\b)", re.M)
SPLIT = re.compile(r"\n\s*\n|\n(?=\s*(?:\[\w{1,8}\]|[-*] |\d+\. ))")


def is_entry(p):
    """Does this paragraph look like an item, or a whole run, of a reference list? Its marks (years, pages, initials, journals) come close together. Running text that cites has long stretches without them."""
    p = " ".join(p.split()); K = [m.start() for m in MARKS.finditer(p)]
    if not K: return False
    if len(p) < 500: return ENTRY.search(p) is not None or 100 * len(K) / len(p) >= .8
    return 100 * len(K) / len(p) >= .7 and max(b - a for a, b in zip([0] + K, K + [len(p)])) < 400


def speaks(x, words=60, enough=4):
    """Running text gives itself away by words such as 'we', 'is' or 'which', which a reference list hardly uses, however many works the text cites."""
    W = [w.lower() for w in re.findall(r"[^\W\d_]+", x)]; H = [w in SPEECH for w in W]
    return any(sum(H[k:k + words]) >= enough for k in range(0, max(len(W) - words, 0) + 1, 10))


def own(x):
    """Is there text of the paper itself in x, and not only a list of references? With a table, figure, equation or appendix mark, a little text is enough."""
    x = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>", "", x); x = re.sub(r"[ \t|_-]{3,}", " ", x); least = 120 if KEYPART.search(x) else 400; buf = ""
    for p in [p for p in SPLIT.split(x) if p.strip()] + [None]:
        if p is not None and not is_entry(p) and (len(p) >= 15 or buf): buf += " " + p; continue
        W = re.findall(r"[^\W\d_]{2,}", buf)
        if len(buf) >= least and sum(w[0].isupper() for w in W) < .6 * len(W) and not FOREIGN.search(buf): return True          # a list of names is not text
        buf = ""
    return speaks(FOREIGN.sub("", x))


def entries(x): return sum(len(DATED.findall(p)) for p in SPLIT.split(x) if p.strip() and is_entry(p))


def cut(P):
    """[(page, text)] -> (what stays, what goes). A heading 'References' counts only if entries follow it, so a table of contents removes nothing."""
    stay, gone, inside = [], [], False
    for k, (n, c) in enumerate(P):
        m = None if inside else next((q for q in REF.finditer(c) if entries(c[q.end():]) >= 3 or (len(c) - q.end() < 600 and entries(c[q.end():]) + (entries(P[k + 1][1]) if k + 1 < len(P) else 0) >= 3)), None)
        if m:
            inside, tail = True, c[m.end():]; h = HEAD.search(tail)
            if not own(tail): gone.append((n, c[m.start():])); c = c[:m.start()].rstrip() + "\n\n[Reference list removed.]"
            elif h and not own(tail[:h.start()]):
                gone.append((n, c[m.start():m.end() + h.start()])); c = c[:m.start()].rstrip() + "\n\n[Reference list removed.]\n\n" + tail[h.start():]; inside = False
        elif inside and HEAD.search(c): inside = False
        elif inside and not own(c): gone.append((n, c)); continue
        stay.append((n, c))
    return stay, gone


def blocks(P, size):
    out, cur = [], ""
    for n, c in P:
        parts, buf = [], ""
        for q in re.split(r"(?<=\n)\s*\n", c.strip()):
            if buf and len(buf) + len(q) > size: parts.append(buf); buf = ""
            buf += ("\n\n" if buf else "") + q.strip()
        for q in parts + [buf]:
            q = f"<!-- page {n} -->\n\n{q}\n\n"
            if cur and len(cur) + len(q) > size: out.append(cur); cur = ""
            cur += q
    return out + ([cur] if cur else [])


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("folder"); a.add_argument("ids", nargs="+"); a.add_argument("--tokens", type=int, default=8000); a.add_argument("--strip", action="append", default=[], help="regular expression of lines to remove, such as a download stamp")
    o = a.parse_args(); f, _ = review(o.folder); T = {r["id"]: r["title"] for r in load_jsonl(f / "records/records.jsonl")}; rep = f / "reading/removed_report.csv"; new = not rep.exists(); rows = []; (f / "texts/removed").mkdir(exist_ok=True)
    for i in o.ids:
        src, d = f / "texts/md" / f"{i}.md", f / "reading/blind" / i
        if not src.exists(): print(f"{i}: there is no {src}"); continue
        if d.exists(): print(f"{i}: already prepared, left as it is"); continue
        P = pages(src.read_text(encoding="utf-8", errors="replace"))
        if not P: print(f"{i}: the text has no '<!-- page N -->' marks. Convert it again keeping the pages."); continue
        stamps, long = [], 0
        for s in o.strip:
            for n, c in P:
                for line in re.findall(rf"^.*(?:{s}).*$", c, re.M):
                    if len(line) <= 200: stamps.append((n, line))
                    else: long += 1
            P = [(n, re.sub(rf"^(?=.{{0,200}}$).*(?:{s}).*$", "", c, flags=re.M)) for n, c in P]
        stay, gone = cut(P); stay = [(n, re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"[figure \1]", re.sub(r"</?span[^>]*>", "", c))) for n, c in stay]
        B = blocks(stay, int(o.tokens * 3.5)); d.mkdir(parents=True); shutil.copy(f / "criteria.md", d / "criteria.md")
        for k, b in enumerate(B, 1): (d / f"b{k:02d}.md").write_text(b, encoding="utf-8", newline="\n")
        (d / "README.txt").write_text(f"Document {i}: {T.get(i, '')}\n{len(P)} pages, {len(B)} blocks. Read criteria.md and then, in order and whole: {', '.join(f'b{k:02d}.md' for k in range(1, len(B) + 1))}\n" + (f"The reference list was removed (pages {', '.join(str(n) for n, _ in gone)}).\n" if gone else ""), encoding="utf-8", newline="\n")
        if gone or stamps: (f / "texts/removed" / f"{i}.md").write_text("".join(f"<!-- page {n} -->\n\n{c}\n\n" for n, c in gone) + ("\n# Lines removed with --strip\n\n" + "".join(f"page {n}: {c}\n" for n, c in stamps) if stamps else ""), encoding="utf-8", newline="\n")
        g, t = sum(len(c) for _, c in gone), sum(len(c) for _, c in P); share = g / max(t, 1); note = "CHECK: more than 40 % removed" if share > .4 else "" if gone else "no reference list found"
        rows.append([i, len(P), len(B), len(gone), f"{share:.2f}", note]); full = [n for n, c in gone if c == dict(P)[n]]
        print(f"{i}: {len(P)} pages, {len(B)} blocks, {share:.0%} removed" + (f" (whole pages: {', '.join(map(str, full))})" if full else "") + (f", {len(stamps)} stamp lines removed" if stamps else "") + (f", {long} long lines with the stamp left in place" if long else "") + f". {note}")
    with open(rep, "a", encoding="utf-8", newline="") as h:
        w = csv.writer(h); w.writerows(([["id", "pages", "blocks", "pages_with_removed_text", "share_removed", "note"]] if new else []) + rows)
    log(f, f"{len(rows)} texts prepared for reading.")
