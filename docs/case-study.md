# The review behind this skill

A scoping review in an engineering field, run by one researcher with several AI models. It is still open and has not been published, so the field is not named and the figures are rounded. The exact ones will be added when the article comes out.

## In numbers

| | |
|---|---|
| Seeds used to calibrate the search | About 35. Some three in five came from the researcher's own starting plan (papers already known and the groups behind them); the rest were found by the first searches, by citations or during the scoping |
| Records from databases, before and after joining duplicates | About 6,000, then 3,500, from open indexes and subscription databases; some 400 more from two later searches |
| Records screened from citations | About 20,000, in three rounds |
| Studies included | About 450: two in five from the search, three in five from citations |
| Quotes checked on their page | Several thousand, all found, with a checker that was itself tested with spoiled quotes |
| Still open | Ties at title level, some texts not obtained, a handful of papers for the researcher to decide |

## How it went

1. **Pilot, one day.** Several agents explored in parallel and one read without context. The aim was to be able to say "stop". It narrowed the question instead.
2. **Search.** The string was tuned until it found every seed. That looked like success and was not: the same seeds had been used for tuning.
3. **Screening.** Up to five models read each title and abstract. The protocol said that the researcher would decide every record. That did not happen, and the departure had to be declared.
4. **Full texts.** Open copies first, then the library's subscriptions, one at a time from an approved list, then a second library and full-text aggregators. All of it converted on an ordinary computer.
5. **Reading.** A quick pass to discard, a second one to decide, and the strongest readers kept for extraction. Partway through, texts began to be given in blocks without images or reference lists, to save context. Two readers from different companies; a third, blind, for exclusions.
6. **Open cases.** About forty doubtful papers came down to two new questions and a list of cases already covered by earlier answers.
7. **Extraction.** Two strong models were tried on fewer than twenty studies against a limit set beforehand. One passed.
8. **Citations.** Three rounds in both directions. The first two gave about one study for every sixty records screened; the third gave some three and a half times fewer. It stopped at the maximum allowed by the protocol, not because nothing was left.
9. **Map.** The included studies form about twenty lines of work; some thirty studies share no citation with the others.

## What failed, and what it taught

| What happened | What to do |
|---|---|
| A script that removed reference lists also removed appendices and tables in about 6 % of the documents. All readers got the same damaged text, so they agreed. No decision changed in the documents that were reread. Later, a better rule tried on all the texts found a few more pages, again without consequences. | Inspect what a cleaning step removes before the first reading |
| Nearly all the sessions of one reader had called the same adviser model, and about seven in ten got an answer, so three "independent" readers were not independent | Look in the session logs at what each reader used |
| Some seventy works were never read: the first round set them aside because their seed did not enter, and the second took them for known | Keep a list of what was set aside unread and go over it every round |
| A tool cut long inputs silently; some forty records had been read only in part | Check what the reader received, not only what it answered |
| The human calibration was done after screening and nothing proves that it was blind | Do it first, with a dated sheet, or do not call it blind |
| The third citation round began before the second was finished | More than a dozen late batches: close one round first |
| What to do when a paper leaves out a basic fact needed to judge it was settled last, and touched about a hundred papers | Decide the minimum evidence before screening |
| When an index ran out of daily credits, its silence was stored as "not found" | Treat no answer as no answer |
| A cheaper setting of one model failed its own test and was used anyway | Report the failed test with the result |
| The project folder had no version control and a script erased a file | `git init` on the first day |

## What it does not show

There is no gold standard for the whole review, so nobody knows how many studies are still missing. The three rounds suggest that there are some. Agreement between models is not proof of correctness, and the researcher has not read every paper.
