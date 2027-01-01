"""Page-marked text from the text layer of a PDF. Good for a quick reading; for equations, tables and scans use a real converter and keep the same '<!-- page N -->' marks.

python pdf_to_text.py my-review texts/pdf/R00001.pdf [more.pdf ...]      (needs: pip install pymupdf)
"""
import argparse
from common import locate, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("pdf", nargs="+"); a.add_argument("--force", action="store_true", help="replace an existing text")
o = a.parse_args(); f, _ = review(o.folder)
try: import pymupdf
except ImportError: raise SystemExit("PyMuPDF is missing: pip install pymupdf")
bad = 0
for p in locate(f, o.pdf):
    raw = p.read_bytes()
    if raw[:1024].find(b"%PDF") < 0: print(f"{p.name}: not a PDF"); bad += 1; continue
    out = f / "texts/md" / f"{p.stem}.md"
    if out.exists() and not o.force: print(f"{p.name}: {out.name} exists, left as it is"); continue
    d = pymupdf.open(p); T = ["\n\n".join(b[4].strip() for b in g.get_text("blocks") if b[6] == 0 and b[4].strip()) for g in d]
    empty = [n for n, t in enumerate(T, 1) if len(t) < 100]
    out.write_text("".join(f"<!-- page {n} -->\n\n{t}\n\n" for n, t in enumerate(T, 1)), encoding="utf-8", newline="\n")
    w = ([] if b"%%EOF" in raw[-2048:] else ["the file may be cut (no end mark)"]) + ([f"{len(empty)} pages almost without text: {empty[:10]}"] if empty else []) + (["looks scanned: use OCR"] if len(empty) > len(T) / 2 else [])
    print(f"{p.name}: {len(T)} pages, {sum(map(len, T))} characters | begins: {' '.join(T[0].split())[:90] if T else ''}" + (" | CHECK: " + "; ".join(w) if w else ""))
raise SystemExit(1 if bad else 0)
