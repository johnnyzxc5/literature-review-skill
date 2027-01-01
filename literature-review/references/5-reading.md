# Phase 5. Reading and deciding

Goal: a decision per paper, with its reason and page.

## Two passes

**Quick pass, only to discard.** The reader goes through the whole text and may exclude only on facts: another subject, no data, not a study. It gives the page and a quote of at most 15 words. Anything doubtful passes.

**In-depth pass, to decide.** Each criterion is judged separately (`met`, `not_met`, `unclear`) with page and a one-line note, then the decision follows. All criteria must hold for the same method. Useful outcomes: `include`, `comparator` (meets all but one, worth a table), `neighbour` (outside the core, goes on the map), `review`, `unclear`, `exclude`.

Do not mix deciding with extracting. Deciding needs many careful but short answers; extraction needs the strongest reader and only for included studies.

## Readers

1. Prepare a *gold set* of 30–40 papers: clear includes, clear excludes, hard ones and some random. Each reader must include every clear one before it is used. If a model or the text format changes midway, repeat the gold set.
2. First reader reads all; second reader, from another company, reads all in the in-depth pass, and in the quick pass at least everything the first excluded.
3. An exclusion by both for the *same* reason still gets a third blind reading when the review is meant for publication. Different reasons do not confirm each other.
4. Use a reader with minimal tools: read and write only. A general agent carries tens of thousands of extra tokens at each step, and may consult others.
5. One new session per document. Very long theses may exceed the reader's memory: have it write the answer as soon as it finishes the last block, and check that answer with another reader.

## Disagreements

- Both include: in.
- Only one includes: the researcher decides, helped by precedents. Do not let a model that was a party break the tie.
- Nobody includes but reasons differ: `unclear`, with the missing fact.

Present open cases by shared question, as described in SKILL.md. After every new rule: put it in **all** reader briefs that apply (`update_criteria.py`), and look again at papers already decided, in their full text rather than their abstract. A new rule also reaches papers that are already in.

## After each batch

Check by program that every page was read and codes are allowed (`check_reading.py --stage quick` or `reading`) and that quotes exist (`check_quotes.py`). Record with `apply_decisions.py --stage quick` or `reading`. Check in the session log which files were opened. Then update counts with `funnel.py` and write in `log.md`.
