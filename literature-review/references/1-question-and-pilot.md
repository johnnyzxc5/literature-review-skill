# Phase 1. Question and pilot

Goal: know, within a day or two, whether the review is worth doing and what exactly it asks.

## Steps

1. **Collect the seeds.** Papers the researcher brings, plus key authors and competing reviews. Write them in `seeds.csv`, with the authors as they were given, and run `seeds.py --verify`, which looks each one up and compares the authors; whatever it does not find or does not match, look for by hand, because models invent plausible papers. Record where each seed came from (researcher, model, search, citation), because you will need that later to judge the search.
2. **Read the competing reviews first.** What do they cover, up to what date, what do they leave out? If one already answers the question, say so.
3. **Small exploratory search.** A few queries in open indexes, one hop of citations from the seeds. Read about ten papers properly.
4. **Draft the criteria** as short tests that can fail for a concrete reason, for example: *C1 the paper models X; C2 it does Y; C3 with data; C4 and evaluates Z*. State whether all must hold for the same method inside the paper; many papers satisfy each test with a different method.
5. **Decide what the smallest admissible evidence is.** Which fact must a paper report to be judged at all (a size, a sample, a baseline)? Settle it now. In the source review this question stayed open until the end and touched about a hundred papers.
6. **Argue against yourself.** Ask for the strongest case for *not* doing this review, preferably from a model of another company that has not seen your opinion.
7. **Verdict:** go, narrow or stop. The researcher decides.

## What to separate

- *What the review contains* (a wide map) from *what it claims as its contribution* (one narrow, well-supported axis).
- Studies in the core from neighbours that are only mapped. Neighbours get a lighter treatment and their own count.
- Relevance to the researcher's field as information, not as an entry test, unless they want it as one.

## Protocol

For a thesis chapter, one page in `log.md` is enough. For a publishable review, write a protocol and register it (OSF, PROSPERO where it applies) **before screening**.

Register only what will really happen. In the source review the protocol promised that one person would decide every record; thousands arrived, it was not done, and the deviations had to be declared. Work out the hours first: for a person, about 30 seconds per abstract, 15–30 minutes to decide on a full text, and much longer to read one in depth. State openly which steps models do, how their agreement is measured, and what the person checks.

If a small human calibration is planned (say 50 random records), do it **before** seeing any model output, fill in the sheet, and keep the timestamps. Done later, it cannot be called blind.

## Traps

- Seeds chosen by a model that already knew them, presented as found by the search.
- Two agents of the same model agreeing on a misreading. In the source review a model from another company caught one.
- Section, table or equation numbers written from memory.
