# Phase 8. Map, synthesis and writing

## The citation map

`citation_map.py` draws the included studies by year and by *line of work* (groups that cite each other more than the rest), with an arrow to the earlier study each one leans on most. Use it to:

- tell the field as a few lines with a root, branches and the most complete recent work;
- see isolated studies, which are often from another community using other words;
- find errors: missing links or impossible dates point to bad data.

Name the lines after reading their studies; the grouping is automatic and shifts as studies enter, so fix it at the end. If it was not in the protocol, present it as exploratory.

**Old papers.** The map tempts one to drop those that later work "covers". Check first whether a later study really reports everything the older one does. In the source review about two thirds of the older studies documented something no later one in their line did. Usually keep them all and *tell* the story through the recent ones.

## Synthesis

- Fix the minimum number of independent studies for any comparison before counting.
- Count studies, not papers: versions once, a thesis and its article once for a shared result.
- Say how strong each statement is: shown by proof, measured, claimed by the authors, or not reported. Absence of a report is a finding about the literature, not about the method.
- A gap is a claim too. Back it with the search that would have found a counterexample.

## Methods text

Generate it from `log.md` and `funnel.py`:

- sources, dates, full strings, counts per source;
- who read what, at each stage: which model and version, which person, how many;
- agreement (raw and kappa) and how disputes were settled;
- rounds of citations and the stopping reason;
- texts not obtained;
- departures from the protocol, and checks that failed;
- limitations: languages, indexes, what was judged only by abstract.

PRISMA 2020 or PRISMA-ScR gives the checklist. Put prompts, criteria and decision tables in the supplement.

## Before submission

Repeat the search and one round of citations if more than about six months have passed. Check each citation in the manuscript against the extracted sentence it relies on.
