"""Shared helpers. Plain Python, no packages."""
import csv, glob, json, re, sys, unicodedata
from datetime import datetime
from pathlib import Path

csv.field_size_limit(10 ** 8)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

PAGE = re.compile(r"<!--\s*page\s+(\d+)\s*-->", re.I)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def save(path, obj):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)


def load_jsonl(path):
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for n, line in enumerate(p.read_text(encoding="utf-8-sig").split("\n"), 1):
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise SystemExit(f"{p}: line {n} is not valid JSON ({e})")
    return out


def save_jsonl(path, rows):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8", newline="\n")
    tmp.replace(p)


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as h:
        return list(csv.DictReader(h))


def review(folder):
    f = Path(folder)
    if not (f / "review.json").exists():
        raise SystemExit(f"{f} has no review.json. Create the folder with init_review.py first.")
    return f, load(f / "review.json")


def norm_title(s):
    s = unicodedata.normalize("NFKD", re.sub(r"<[^>]+>", " ", str(s or ""))).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def norm_doi(s):
    s = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", str(s or "").strip().lower())
    return s if s.startswith("10.") else ""


def norm_arxiv(s):
    m = re.search(r"(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[a-z]{2})?/\d{7})", str(s or "").lower())
    return m.group(1) if m else ""


def norm_text(s, numbers=True):
    """Letters, digits and Greek only, so line breaks, ligatures and LaTeX spacing do not matter. Decimal points and minus signs stay: 1.5 is not 15."""
    s = unicodedata.normalize("NFKD", str(s or "")).lower()
    if numbers:
        s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s)                                  # 1,000 = 1000
        s = re.sub(r"(?<=\d)[.,](?=\d)", "\uE000", s)                                  # 1.5
        s = re.sub(r"(?<=\d)\s*[-\u2010-\u2015\u2212]+\s*(?=\d)", "\uE001", s)          # 10-20
        s = re.sub(r"(?<![a-z0-9)\]])[-\u2010-\u2015\u2212]\s*(?=\d)", "\uE002", s)      # -3
    s = re.sub(r"\\(?:mathrm|mathbb|mathbf|mathcal|text|boldsymbol|operatorname|left|right|hat|tilde|bar|dot)\b", "", s)
    return re.sub(r"[^a-z0-9α-ω\uE000-\uE002]+", "", s)


def pages(text):
    """[(page number, text)] from a text with <!-- page N --> marks. Anything before the first mark goes to that page."""
    x = PAGE.split(text)
    if len(x) < 3:
        return []
    out = {int(x[1]): x[0]} if x[0].strip() else {}
    for k in range(1, len(x), 2):
        out[int(x[k])] = out.get(int(x[k]), "") + x[k + 1]
    return sorted(out.items())


def log(folder, text):
    with open(Path(folder) / "log.md", "a", encoding="utf-8", newline="\n") as h:
        h.write(f"- {datetime.now():%Y-%m-%d %H:%M} · {text}\n")


def locate(folder, patterns):
    """Files given as they are, relative to the review folder, or with wildcards."""
    out = []
    for p in patterns if isinstance(patterns, (list, tuple)) else [patterns]:
        hits = next((h for base in (Path("."), Path(folder)) if (h := sorted(glob.glob(str(base / p))) or ([str(base / p)] if (base / p).exists() else []))), None)
        if not hits:
            raise SystemExit(f"There is no file {p}, neither here nor inside {folder}.")
        out += [Path(h) for h in hits if Path(h) not in out]
    return out


def ends_with_newline(path):
    """Add the final newline if it is missing, so that an appended line does not merge with the last one."""
    p = Path(path)
    b = p.read_bytes()
    if b and not b.endswith(b"\n"):
        p.write_bytes(b + b"\n")


def versions(folder):
    """{record id: id of the study it is a version of}, from versions.csv."""
    p = Path(folder) / "versions.csv"
    V = {r["id"]: r["version_of"] for r in read_csv(p) if r.get("id") and r.get("version_of")} if p.exists() else {}
    for i in V:
        seen, j = {i}, V[i]
        while j in V:
            if j in seen: raise SystemExit(f"versions.csv goes round in circles at {i}.")
            seen.add(j); j = V[j]
        V[i] = j
    return V
