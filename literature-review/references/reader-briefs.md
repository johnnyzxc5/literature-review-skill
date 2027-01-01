# Briefs for blind readers

Copy, fill in the brackets, and test on two or three documents before using at scale. A brief is short, says what to read and what not to open, and fixes the output format. Keep the criteria in a separate file so that all readers share the same one and a change reaches everybody.

## Rules for every brief

- Name the folder and the files. "Read only these. Do not search the disk or the web. Do not consult any other tool or model."
- Never mention seeds, expected results, other readers, or an example taken from a paper under review.
- One output file per batch or document, one JSON object per line, closed lists for every code.
- Final reply: one word. Long reports from readers fill the coordinator's memory.
- Record at launch: reader, model and version, date, brief version (hash).

## Screening by title and abstract

> You are a reader in a literature review. Work only with the files named here and only with your read and write tools.
> 1. Read `criteria.md` completely.
> 2. Read `records.md` in this folder, all [N] records. Judge each one separately and only by what the record says, not by what you may remember about the paper or its authors.
> 3. For each record write one JSON line in `[answers path]`, in the same order:
>    `{"id": "...", "decision": "include|unclear|exclude|no_abstract", "reason": "[code or empty]", "evidence": "[up to 15 words copied from the title or abstract]"}`
> 4. `exclude` needs a reason from the list in `criteria.md` and evidence. If the abstract does not say, the answer is `unclear`.
> 5. Do not open anything else. Final reply: "done".

## Quick pass on the full text

Answers go to `reading/answers/<reader>/quick_<id>.json`.

> You are a reader in a literature review. Your document is in `[folder]`. Read `README.txt` and then every block (`b01.md`, `b02.md`, ...) in order, each one whole and once.
> Your task is only to discard what clearly cannot be in the review. Exclude only for a fact you can point to; any doubt passes.
> Write one JSON object in `[answers path]`:
> `{"id": "...", "pages_read": N, "decision": "pass|exclude", "reason": "[code or empty]", "criteria": {"C1": {"value": "met|not_met|unclear", "page": "...", "note": "..."}, ...}, "quotes": [{"page": 3, "quote": "[up to 15 words]"}]}`
> Final reply: "done".

## In-depth pass

Same as above, with answers in `reading/answers/<reader>/reading_<id>.json` and:

> Judge each criterion on its own first and then decide. All criteria must be met by the same method within the paper; say which one.
> `decision`: `include`, `comparator` (all but [Cx]), `neighbour`, `review`, `unclear` (name the missing fact in `reason`) or `exclude`.
> Before `exclude` for [Cx], check [the exception most often missed, stated as a rule and without naming a paper].

## Third reader of an exclusion

Same brief as the in-depth pass, unchanged. The reader is not told that two others excluded the paper.

## Tie-break

The answers go to `answers.jsonl` inside the batch folder.

> Two readers disagree on these records. You see both answers, unnamed and in random order. Decide each record from `criteria.md` and the text, not by which answer is better written. Add `"why"`: one sentence.

## Extraction

> Read `extraction.md` (field definitions) and then the whole document. For each field give `value`, `page`, `place` (section, table or equation) and `quote` (up to 25 words, copied exactly).
> `not_reported` when the paper is silent; `not_applicable` when the field makes no sense here. Do not infer. If two places contradict each other, give both and set `"doubt"`.
> Write the general fields first, save, and then add each method, saving again. Do not wait until the end.

The last line matters: services cut readers that go several minutes without writing.
