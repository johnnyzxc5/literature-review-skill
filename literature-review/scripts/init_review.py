"""Create the folder of a new review.

python init_review.py my-review --title "Learning-based grasping under contact uncertainty"
"""
import argparse
from datetime import date
from pathlib import Path
from common import log, save

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder")
a.add_argument("--title", required=True)
o = a.parse_args()
f = Path(o.folder)
if (f / "review.json").exists():
    raise SystemExit(f"{f} is already a review. Nothing was changed.")
for d in ("records/exports", "screening/blind", "screening/answers", "texts/pdf", "texts/md", "texts/removed", "reading/blind", "reading/answers", "citations", "extraction", "counts"):
    (f / d).mkdir(parents=True, exist_ok=True)
save(f / "review.json", {
    "title": o.title, "created": f"{date.today()}", "question": "", "cutoff": "",
    "criteria": {"C1": "", "C2": "", "C3": ""},
    "exclusion_reasons": {"X1": "C1 not met", "X2": "C2 not met", "X3": "C3 not met", "X9": "not a study"},
    "cutoff_note": "date of first public version, YYYY-MM-DD", "screening_decisions": ["include", "unclear", "exclude", "no_abstract"],
    "reading_decisions": ["include", "comparator", "neighbour", "review", "unclear", "exclude"]})
(f / "criteria.md").write_text(f"# Criteria: {o.title}\n\n## Question\n\n## A study enters if, for the same method\n- **C1** \n- **C2** \n- **C3** \n\n"
    "## Reasons to exclude\n- **X1** C1 not met\n- **X2** C2 not met\n- **X3** C3 not met\n- **X9** not a study\n\n## When in doubt\n`unclear`. Silence in an abstract is not evidence.\n", encoding="utf-8", newline="\n")
(f / "seeds.csv").write_text("title,authors,doi,arxiv,origin,held_back,verified_on\n", encoding="utf-8", newline="\n")
(f / "versions.csv").write_text("id,version_of,note\n", encoding="utf-8", newline="\n")
(f / "decisions.csv").write_text("id,stage,decision,reason,who,date\n", encoding="utf-8", newline="\n")
(f / "log.md").write_text(f"# Log: {o.title}\n\nOne line per decision: when, who, what, why, and what it changes.\n\n", encoding="utf-8", newline="\n")
(f / ".gitignore").write_text("texts/\nreading/blind/\nrecords/exports/\n*.pdf\n.env\n*.key\n*api_key*\n", encoding="utf-8", newline="\n")
(f / "README.md").write_text(f"""# {o.title}

What you will use:

| File | For |
|---|---|
| `criteria.md` | The question and the rules a paper must meet. Yours to approve and change |
| `records/exports/` | Put here the files you export from the databases |
| `texts/pdf/` | Put here the PDFs, each named after its record (`R00012.pdf`) |
| `log.md` | What was decided, when and why. The methods section comes out of it |

What the assistant keeps: `review.json` (the same rules, for the programs), `seeds.csv` (the papers you started from), `records/` (the list of papers found), `decisions.csv` (what was decided on each), `versions.csv` (papers that are the same study), `screening/`, `reading/` and `extraction/` (the readers' answers), `citations/` (who cites whom) and `counts/` (the numbers for the flow diagram). Many of them stay empty until their phase begins.
""", encoding="utf-8", newline="\n")
log(f, "Folder created (init_review.py).")
print(f"Created {f}. Next: fill in criteria.md and review.json, add the seeds, and run 'git init' inside the folder.")
