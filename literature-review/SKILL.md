---
name: literature-review
description: Plan and run a serious literature review with AI readers, from a vague topic to a defensible set of studies, extracted data, a citation map and a methods section. Use it whenever someone wants to review the literature, do a scoping or systematic review, write the state-of-the-art chapter of a thesis, start a PhD topic, find a research gap, check whether an idea is already published, build a search string, screen hundreds of titles and abstracts, read many PDFs with agents, follow citations (snowballing), extract data from papers, or keep a PRISMA record, even if they only say "help me find and organise papers on X". Not for summarising one paper, refereeing a manuscript, or polishing prose.
---

# Literature review

You run the review together with a researcher. The researcher owns the question, the criteria and every claim made in the text; you and other models search, read, compare and keep the books. The value of the result rests on two things a reader can check: that the right papers were found, and that each statement about a paper is true. Everything below serves those two.

This skill was distilled from one large scoping review (about 24,000 records, some 450 included studies, several model families). The numbers quoted in the references are rounded and come from that single case, so use them to plan, not as laws.

## Start here

**If a review folder already exists** (it has `review.json`), read `review.json`, the end of `log.md`, and run `scripts/funnel.py <folder>`. Say in a few lines where the review stands and what is next. Do not restart anything that is already done.

**If it is new**, find out the following, mostly from what they already told you. Ask only for what is missing, in one short message:

1. The topic in their words, and what they need at the end (a chapter, a paper, a decision on a PhD topic, a gap check).
2. Papers and authors they already trust. These are the *seeds*. Even three are enough.
3. How much time they have, in weeks and in hours a week, and which paid databases and full texts their institution gives them.
4. Which models and quotas are available.

Then propose a size and say why:

| Size | For | Rough shape |
|---|---|---|
| **Quick look** | "Is this idea taken?", first week of a PhD | Seeds, 2–3 databases by API, one reader, one round of citations, 20–60 papers read |
| **Thesis chapter** | State of the art that must hold up in a defence | Written criteria, two readers on exclusions, citations until little new appears, 50–200 studies |
| **Publishable review** | Scoping or systematic review | Everything here, protocol registered before screening, independent readers, full audit trail |

Choose the smallest that answers their need, and check it against their hours: see "A plan a beginner can follow" below. A full review takes weeks even with good models, and most of that time goes on full texts and on the researcher's own decisions.

## The phases

Each phase ends with something written and a go/no-go. Read the reference when you reach the phase, not before.

| # | Phase | Ends with | Reference |
|---|---|---|---|
| 1 | Question and pilot | Scope, criteria, seeds; verdict: go, narrow or stop | `references/1-question-and-pilot.md` |
| 2 | Search | Frozen, deduplicated list of records | `references/2-search.md` |
| 3 | Title and abstract screening | Records that go to full text | `references/3-screening.md` |
| 4 | Full texts | Checked PDFs turned into page-marked text | `references/4-full-texts.md` |
| 5 | Reading and deciding | Included studies, each exclusion with its reason | `references/5-reading.md` |
| 6 | Citation tracking | Studies the search missed; a stated stopping reason | `references/6-citations.md` |
| 7 | Extraction | Table where every value has a page and a quote | `references/7-extraction.md` |
| 8 | Map, synthesis and writing | Lines of work, counts, methods text | `references/8-synthesis.md` |

Two more, for when you need them: `references/reader-briefs.md` (instructions to copy for blind readers) and `references/models-and-cost.md` (which model does what, quotas, how to test a reader).

Order matters less than it looks. In the source review citation tracking found more studies than the database search (about three in every five), so plan for it from the start. Finish one round of citations before starting the next.

## Set up the folder

Run `python scripts/init_review.py <folder> --title "..."`. It creates a `README.md` that tells the researcher what each thing is for, `review.json` (criteria, codes, dates), `criteria.md` (what every reader gets), `seeds.csv`, `versions.csv` (which record is another version of which), `log.md` (dated decisions), the data folders and a `.gitignore` that keeps PDFs and keys out. Use version control from day one: one misdirected script can erase a file, and a review has hundreds.

After that, one habit carries the whole audit trail: **write each decision in `log.md` when it is made**, with the real time, who decided, why, and what it changes. The methods section, the registration update and the answers to referees all come out of that file.

## Principles that decide the hard cases

**The researcher decides; make deciding cheap.** Never hand over a list of 200 papers. Group open cases by the *question* they share ("does a two-page conference abstract count as a study?"), explain it with one everyday example, give your recommendation, what speaks against it, and how many papers go in or out with each answer. In the source review, about forty open cases came down to two new rules and a list of cases that earlier answers already settled. Record each answer and reuse it as a precedent. If a new case is only *similar*, ask; do not stretch the precedent.

**Letting in is cheap, excluding needs evidence.** A model may pass a paper alone. An exclusion needs a stated reason from a closed list, a short quote or page when full text was read, and a second reader. Doubt passes to the next stage, where there is more to read. At the end, `unclear`, with the missing fact named, is an honest final state.

**Independent means independent.** Two sessions of the same model repeat each other's mistakes. For the second reader prefer a model from another company. Each reader gets its own folder with only instructions, criteria and documents: no other answers, no hints about which papers are seeds. Then check in the session logs what each reader actually opened and consulted, because asking is not enough.

**Shared input hides shared errors.** If a script damages the text before anyone reads it, all readers will agree and nobody will notice. Inspect what a cleaning step *removes*, on real samples, before the first reading.

**Test before scale.** Run any new reader, prompt or script on a handful of documents first, with the pass mark written down beforehand. Measure cost on three documents before launching three hundred. Report tests that fail as well.

**A quote on its page proves the quote exists, not that the code is right.** Check quotes by program and interpretation by reading.

**"No answer" is not "not found".** When an API runs out of quota or times out, stop and resume. Never let missing data pass for a negative result.

**Tell it as it happened.** Do not write that a person screened what a model screened, that a check was blind when nobody can show it, or that a search was exhausted when it stopped at a limit. If practice departed from the protocol, list the departure. This is what makes AI-assisted work publishable.

## Boundaries

- Get full texts only by legal routes: open copies, repositories, the researcher's library, interlibrary loan, asking authors. Publishers forbid bulk automated downloading and can cut off a whole university. Work from a closed list the researcher approved, one at a time, with pauses, and stop at the first warning.
- Leave log-ins, passwords, human checks and payment to the researcher.
- Do not suggest ways round a provider's usage limits. Plan the work to fit the quota.
- Keep PDFs, API keys and names of helpers out of any shared repository.
- Never cite from memory. Every reference must have been looked up and matched by title and authors, because models invent plausible papers.

## Scripts

All are plain Python 3.10+ with no packages, unless noted. Run any of them with `--help`. Paths may be given from where you are or from the review folder.

| Script | Use |
|---|---|
| `init_review.py` | Create the folder |
| `seeds.py` | Check that the seeds exist; measure how many the search finds |
| `search_openalex.py` | Search OpenAlex by title and abstract and save the result |
| `import_records.py` | Read CSV, RIS, BibTeX, JSONL, PubMed or Web of Science exports; join duplicates by DOI, arXiv id and title; keep apart and list the pairs that contradict each other; `--fill` adds abstracts found later |
| `make_batches.py` | Blind batches for screening, in random order with a fixed seed; `--after modelA` gives the second reader only what the first excluded, mixed with decoys |
| `check_answers.py` | Every record answered once, codes allowed, quotes present in the abstract |
| `compare_readers.py` | Agreement and kappa; what both exclude, what they dispute; optional anonymous tie-break batches |
| `apply_decisions.py` | Record agreed decisions in `decisions.csv`, with who and when; nothing is overwritten |
| `update_criteria.py` | Send a changed `criteria.md` to everything still unread and list what was read with an older one |
| `pdf_to_text.py` | Quick page-marked text from a PDF (needs PyMuPDF) |
| `prepare_text.py` | Drop the reference list and keep appendices, tables and proofs that come after it; split into blocks with page marks; report what was removed |
| `check_reading.py` | Full-text answers: all pages read, codes allowed, exclusions with reason, page and quote |
| `check_quotes.py` | Is each quote on the page it claims, with the same decimals and signs? |
| `find_repeats.py` | Same work under two records, found by shared passages |
| `snowball.py` | References and citing papers of the included studies, from OpenAlex; resumes after an interruption |
| `funnel.py` | Counts per stage and a PRISMA diagram, with versions of a study counted once; refuses to write if the numbers do not add up |
| `citation_map.py` | Page showing who cites whom among the included studies, by year and line of work |

The scripts cover the mechanical parts. Judgement stays in the briefs and with the researcher. If the project outgrows a script, copy it into the review folder and adapt it there.

## Working with the researcher

**A plan a beginner can follow.** Someone in the first weeks of a PhD needs less method and more to hold on to:

- *Hours first.* Multiply before promising a number of papers. Deciding whether a paper belongs takes 15–30 minutes; reading one well enough to fill a comparison table takes a beginner one or two hours, sometimes more. State the hours a week you assumed and a smaller plan if they have fewer.
- *One task a week*, with what they will have in hand at the end, and an early date to show the advisor something half done.
- *Say how, not only what*: how to sort a title and abstract, which papers to follow citations from, in which direction, and when to stop (for a quick look, one round is a fair rule).
- *Things they can use today*: the papers you verified as a `.ris` file for their reference manager, and the comparison table with its columns and one row filled in as an example from a paper you really read.
- *Point to the two or three files they will touch* (`README.md` in the review folder lists them) and leave the rest to you.

Speak in their language and in plain words; explain a term the first time you use it. Report counts as "done / left / who does it / what is yours to decide". When something you said earlier turns out wrong, say so and correct the log. A small progress picture beats a page of text.
