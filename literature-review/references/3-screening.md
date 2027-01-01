# Phase 3. Title and abstract screening

Goal: a shorter list that still contains everything relevant.

## Answers allowed

`include`, `unclear`, `exclude`, `no_abstract`. An exclusion carries one code from the closed list in `review.json` and the words in the abstract that support it. Silence is not evidence: if the abstract does not mention something a paper in the core would normally have, the answer is `unclear`.

With only a title, allow `exclude` when the title alone makes it impossible, otherwise `no_abstract`.

## Procedure

1. `make_batches.py` writes blind batches (about 50 records; larger ones made some readers skip or hang).
2. Trial on two batches with a few known relevant papers hidden among the rest. No reader may exclude a known one.
3. Two readers, separate folders, ideally from different companies.
4. `check_answers.py` after every batch, not at the end.
5. `compare_readers.py` gives agreement, kappa and four lists: both pass, both exclude, disputed, and records waiting for an abstract.

**Answers made elsewhere** (the researcher arrives with two files of decisions): import the records, fill in the codes in `review.json`, save the ids in their order as `screening/batches_main.json`, `{"M001": ["R00001", ...]}`, and copy each file to `screening/answers/<reader>/main_M001.jsonl`. The import numbers the records itself, so first match the ids in the answers with the new ones by title, and change them if they differ. Then run steps 4 and 5 as usual. Both see only what the files say: a record one reader skipped shows up as missing, not as a pass.

## What to do with each list

- **Both pass:** full text.
- **Both exclude:** out. The researcher looks at a random sample (say 100–300 titles) before it is final. Decide beforehand what error rate would trigger a full reread.
- **Disputed:** work out the cost first. Options are: everything goes to full text (safest, most downloads); a third model decides, seeing both answers unnamed and in random order; or the researcher decides in groups by reason. The third model is an adjudicator, not an independent reader; describe it that way.

In the source review, records that four of four models passed became studies about one time in four; with one to three votes, about one in fifty. So do not spend much on the doubtful tail, but do not drop it silently either.

## Two readers cheaply

If only what *both* exclude goes out, the second reader needs to read only what the first excluded, mixed with some decoys (one in four) so it cannot assume the answer:

```sh
python make_batches.py my-review --set second --after modelA
python compare_readers.py my-review --a modelA --b modelB --set-b second --serial
```

The kappa of such a chosen sample is not the agreement of the two readers. If you want to report agreement, let both read the same random sample as well.

## When a criterion changes

Edit `criteria.md`, run `update_criteria.py`, and look at its list of what was read with the old version. Only the records the change can affect need another look.

## Traps

- Document types and abstracts from an index can belong to another item (a repository, an editorial). Never exclude on type alone.
- Some tools cut long outputs before the model sees them. Check in the session log that the reader received whole batches.
- Preprints and published versions: decide the rule once (usually one study, latest version counts) and do not exclude old preprints for being preprints.
