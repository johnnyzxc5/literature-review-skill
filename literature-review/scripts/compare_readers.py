"""Compare two readers: agreement, kappa, and who passes, leaves or is disputed.

python compare_readers.py my-review --a modelA --b modelB [--set main] [--tiebreak]
python compare_readers.py my-review --a modelA --b modelB --set-b second --serial      when modelB only checked what modelA excluded (make_batches.py --after)
Kappa is for 'exclude' against anything else. With --tiebreak, disputed records go to screening/tiebreak/ with both answers unnamed and in random order; the key stays outside that folder. The third reader writes answers.jsonl inside its batch folder (id, decision, reason, why); record it with apply_decisions.py.
"""
import argparse, csv, random
from collections import Counter
from common import load, load_jsonl, log, review, save

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument("folder"); a.add_argument("--a", required=True); a.add_argument("--b", required=True); a.add_argument("--set", default="main"); a.add_argument("--set-b", help="set of the second reader, if it is another one"); a.add_argument("--serial", action="store_true")
a.add_argument("--tiebreak", action="store_true"); a.add_argument("--size", type=int, default=20); a.add_argument("--seed", type=int, default=20260101)
o = a.parse_args(); f, cfg = review(o.folder); o.set_b = o.set_b or o.set; name = f"{o.set}_{o.a}_{o.b}"


def answers(reader, which):
    X = [x for b in load(f / "screening" / f"batches_{which}.json") for x in load_jsonl(f / "screening/answers" / reader / f"{which}_{b}.jsonl")]
    if bad := [f"{x.get('id')}: {x.get('decision')!r}" for x in X if x.get("decision") not in cfg["screening_decisions"]]: raise SystemExit(f"{reader} has answers that are not allowed; run check_answers.py first. {'; '.join(bad[:8])}")
    if twice := [i for i, n in Counter(x["id"] for x in X).items() if n > 1]: raise SystemExit(f"{reader} answered some records twice; run check_answers.py first: {', '.join(twice[:8])}")
    return {x["id"]: x for x in X}


def kappa(p):
    n = len(p); po = sum(x == y for x, y in p) / n; ca, cb = Counter(x for x, _ in p), Counter(y for _, y in p)
    pe = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


A, B = answers(o.a, o.set), answers(o.b, o.set_b); both = [i for i in A if i in B]
if not both: raise SystemExit("There is no record answered by both readers." + ("" if o.set_b != o.set else " If they read different sets, use --set-b."))
out = {"pass": [], "exclude": [], "no_abstract": [], "disputed": []}; diff = 0; gone = lambda X, i: X[i]["decision"] == "exclude"
for i in both:
    x, y = gone(A, i), gone(B, i)
    if x and y: out["exclude"].append(i); diff += A[i].get("reason") != B[i].get("reason")
    elif x != y and not o.serial: out["disputed"].append(i)
    else: out["no_abstract" if "no_abstract" in (A[i]["decision"], B[i]["decision"]) else "pass"].append(i)
missing = sorted(set(A) - set(B))
if o.serial:
    if lack := [i for i in missing if gone(A, i)]: print(f"{len(lack)} records that {o.a} excludes have not been read by {o.b}; they stay open: {', '.join(lack[:10])}")
    for i in missing:
        if not gone(A, i): out["no_abstract" if A[i]["decision"] == "no_abstract" else "pass"].append(i)
po, k = kappa([(gone(A, i), gone(B, i)) for i in both]); p4, k4 = kappa([(A[i]["decision"], B[i]["decision"]) for i in both])
res = {"a": o.a, "b": o.b, "set": o.set, "set_b": o.set_b, "serial": o.serial, "compared": len(both), "only_a": len(missing), "only_b": len(set(B) - set(A)), "exclude_or_not": {"agreement": round(po, 3), "kappa": round(k, 3)}, "all_answers": {"agreement": round(p4, 3), "kappa": round(k4, 3)}, "both_exclude_for_different_reasons": diff, **out}
if o.serial:
    ex, de = [i for i in both if gone(A, i)], [i for i in both if not gone(A, i)]; res["exclusions_confirmed"] = f"{sum(gone(B, i) for i in ex)} of {len(ex)}"; res["decoys_the_second_reader_excluded"] = f"{sum(gone(B, i) for i in de)} of {len(de)}"; res["exclude_or_not"]["note"] = "chosen sample: do not report this kappa as the agreement of the readers"
save(f / "screening" / f"compare_{name}.json", res)
print({q: (len(v) if isinstance(v, list) else v) for q, v in res.items()})
g = f / "screening" / f"agreed_{name}.csv"
with open(g, "w", encoding="utf-8", newline="") as h:
    w = csv.writer(h); w.writerow(["id", "decision", "reason"])
    w.writerows([[i, "pass", ""] for i in out["pass"]] + [[i, "no_abstract", ""] for i in out["no_abstract"]] + [[i, "exclude", "/".join(sorted({A[i].get("reason") or "", B[i].get("reason") or ""}))] for i in out["exclude"]])
print(f"What is settled is in {g}. Record it with apply_decisions.py after the researcher has looked at a sample of the exclusions.")
if o.tiebreak and out["disputed"]:
    R = {r["id"]: r for r in load_jsonl(f / "records/records.jsonl")}; rnd = random.Random(o.seed); D = out["disputed"][:]; rnd.shuffle(D); K = {}
    T = f / "screening/tiebreak" / name
    if T.exists(): raise SystemExit(f"{T} already exists. Move it if you want to make it again.")
    for n in range(0, len(D), o.size):
        d = T / f"T{n // o.size + 1:03d}"; d.mkdir(parents=True); part, txt = D[n:n + o.size], []
        for i in part:
            two = [(o.a, A[i]), (o.b, B[i])]; rnd.shuffle(two); K[i] = [q for q, _ in two]
            txt.append(f"## {i}\n**Title:** {R[i]['title']}\n**Abstract:** {R[i]['abstract'] or '(no abstract)'}\n" + "".join(f"- Reader {j}: {x['decision']} {x.get('reason') or ''} | {x.get('evidence') or ''}\n" for j, (_, x) in enumerate(two, 1)))
        (d / "records.md").write_text(f"# {len(part)} records on which two readers disagree\n\n" + "\n".join(txt), encoding="utf-8", newline="\n"); (d / "criteria.md").write_bytes((f / "criteria.md").read_bytes())
    save(f / "screening" / f"tiebreak_key_{name}.json", K); print(f"{len(D)} disputed records written to {T}")
log(f, f"Compared {o.a} and {o.b} ({o.set}{'' if o.set_b == o.set else ', ' + o.set_b}): {len(both)} records in common, kappa {k:.2f}{' (chosen sample)' if o.serial else ''}, pass {len(out['pass'])}, exclude {len(out['exclude'])}, waiting for an abstract {len(out['no_abstract'])}, disputed {len(out['disputed'])}.")
