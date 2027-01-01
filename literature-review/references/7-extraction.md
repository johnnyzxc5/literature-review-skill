# Phase 7. Extraction

Goal: a table in which every value can be traced to a sentence.

## Design the sheet from the question

Start from the tables and figures the review needs and extract only what feeds them. Per field, define: allowed values, what counts as evidence, and what to write when the paper is silent (`not_reported`) or the field does not apply (`not_applicable`). Those two are different results.

Each value carries **page, place (section, table, equation) and a short quote**. If a paper has several methods that differ in what you study, extract one row per method.

## Try the instructions before using them

1. A new reader applies the instructions to two papers and lists every place where it had to guess.
2. Fix them and try again with a different new reader. In the source review each round of fixes introduced new contradictions, and several versions were needed.
3. Trial on 10–20 studies with two readers and a pass mark set in advance. The source review used: at least 95 % of quotes on their page and at most 15 % of wrong cells in the decisive columns. One of two strong models passed. The mark was not moved afterwards.

## Run

- The strongest reader available, one session per study.
- `check_quotes.py` on every answer. Try the checker too: spoil a few quotes on purpose and see that it complains. In the source review every quote, several thousand, ended up on its page, also when checked again with a stricter program; the reader that failed the trial *also* had all its quotes on their page, and about a quarter of its cells were wrong. Quotes do not replace a check of meaning.
- Extraction judges entry again with more care. Expect a few included studies to look wrong now. List them for the researcher; do not remove them silently.

## Check meaning

Pick the cells the conclusions rest on and have them checked by a person or a model from another company, blind to who wrote them. A second session of the same model corrected very few of the first one's errors.

If the review is registered, publish changes to the protocol before extracting: afterwards the dates no longer show that the rules came first.

## Sheets for the researcher

One page per study: what it is, the decisive values first, the quote beside each, doubts marked as questions with a recommendation. They must be able to confirm a study in a few minutes with the PDF open.
