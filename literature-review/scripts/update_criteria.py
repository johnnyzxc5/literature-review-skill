"""Send a changed criteria.md to every batch and document that is still unread, and list what was read with an older version.

python update_criteria.py my-review
Batches and documents that already have an answer keep the version they were read with, so that the record stays true.
"""
import argparse
from common import load, log, review

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("folder"); o = a.parse_args(); f, _ = review(o.folder); new = (f / "criteria.md").read_bytes(); sent, old = 0, []
for p in sorted((f / "screening/blind").glob("*/*/criteria.md")) + sorted((f / "reading/blind").glob("*/criteria.md")) + sorted((f / "screening/tiebreak").glob("*/*/criteria.md")):
    if p.read_bytes() == new: continue
    d = p.parent; kind = p.relative_to(f).parts[:2]
    done = list((f / "screening/answers").glob(f"*/{d.parent.name}_{d.name}.jsonl")) if kind[1] == "blind" and kind[0] == "screening" else list((f / "reading/answers").glob(f"*/*_{d.name}.json")) if kind[0] == "reading" else [q for q in d.iterdir() if q.name.startswith("answer")]
    if done: old.append(f"{'/'.join(p.relative_to(f).parts[:-1])} ({', '.join(q.parent.name for q in done)})")
    else: p.write_bytes(new); sent += 1
log(f, f"criteria.md sent to {sent} unread folders. {len(old)} were read with an earlier version.")
print(f"{sent} unread folders updated. {len(old)} already read with an earlier version" + (":\n  " + "\n  ".join(old[:40]) + "\nDecide which of them the change can affect, and look at those again." if old else "."))
