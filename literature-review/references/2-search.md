# Phase 2. Search

Goal: a frozen, deduplicated list, with every query reproducible.

## Build the string

1. Split the question into two to four concept blocks joined by AND; synonyms inside a block joined by OR.
2. **Compare the blocks with the criteria, term by term.** Every property the criteria accept must appear in some query. In the source review some were missing and a complementary search was needed later (a few hundred new records).
3. Expect one string not to be enough. Many relevant papers never mention a concept in title or abstract. Short extra queries per family of methods recover them.
4. Add general terms only, never the names of the seeds' methods or authors.

## Test it

- Hold back a third of the seeds (`held_back` = yes in `seeds.csv`) before the first query. Tune the string on the rest and measure recall once on the ones held back, with `seeds.py --recall`. Recall on the tuning seeds is not evidence: in the source review it reached 100 %, and citation tracking later found more studies than the search did.
- **With few seeds, or seeds that whoever writes the string has already seen, holding some back proves little.** Take the papers that the competing reviews of phase 1 cite and that meet your criteria, ideally fifty or more, and count how many the string finds. Note how you chose them. They lean towards what earlier reviews already knew, so a good score is still not proof of completeness.
- Save the list of results before measuring.
- Limit tuning to two or three rounds.

## Test the syntax in each database

Wildcards, phrase search, case, date fields and default filters differ. Compare counts for a term and its wildcard; a method whose name is also an ordinary word will match that word everywhere. Use the date of first public version, checked at screening, rather than the index's date filter.

## Where

| Source | Access | Note |
|---|---|---|
| OpenAlex | Free API; about a hundred requests a day without a key, many more with a free one, so ask for it in the first week; `search_openalex.py` | Broad; abstracts and document types are sometimes wrong; no wildcards |
| arXiv | Free API, about 3 s between calls | No subject search across publishers |
| Semantic Scholar, Crossref | Free API | Good for citations and metadata |
| Scopus, Web of Science, IEEE Xplore | Subscription | The researcher runs the query and exports; note the number shown on screen |
| Dissertations (ProQuest, national portals) | Mixed | Worth it: theses contain what articles leave out |

Two or three sources are enough for a thesis chapter. Prepare the translated strings for the paid ones so the researcher only pastes and exports. First check each one against the titles and abstracts of the seeds: a string that misses a paper they already have is wrong, or that paper needs another query. Tell them how well the search did in its test, not only in the log. Import with `import_records.py --expected N` so a truncated export is noticed. Import the seeds as well, with `--source "Known papers"`: they are screened like the rest and can start the citation tracking.

## Merge

`import_records.py` joins records by DOI, arXiv id and long normalised titles, and marks instead of deleting. Short or generic titles are left apart for a person. So are pairs that agree in one thing and disagree in another (same title with two DOIs, one DOI with two titles): they are listed in `records/to_check.csv`, and the ones that turn out to be the same go in `versions.csv` (`id,version_of,note`). Look at a sample of the joined groups in both directions: different works merged, and one work left as several.

Then recover missing abstracts (Semantic Scholar, OpenAIRE, Crossref, publisher page). Bring them in with `import_records.py --fill`, giving the title too so that a mismatch is refused. Check that a found abstract belongs to the same work: title and first author or year. Records without an abstract cannot be judged fairly, and wrong abstracts produce exclusions no vote can fix.

Freeze: copy the list, note its SHA-256 in `log.md`, and only add to it from then on.
