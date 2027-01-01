# Phase 4. Full texts

Goal: for each record, the right document, complete, legal, and in a form a model can read and cite by page.

## Getting them, in this order

1. Open copies: arXiv, OpenAlex and Semantic Scholar locations, author pages, institutional repositories, HAL, PubMed Central.
2. A reference manager's "find full text" with the university connection (Zotero does this well).
3. The publisher with the researcher's own subscription, one by one from an approved list.
4. The national or second library, and full-text aggregators (ProQuest, EBSCO). Search there before calling something unobtainable: in the source review an aggregator had more than a quarter of the texts that other people had already been asked for.
5. Interlibrary loan, authors, a colleague elsewhere, with one short list containing only what no library has.

Tell the researcher, for each missing text, which of these it is waiting for. A text under embargo gets its date.

**Rules with publishers.** A closed list, one tab per article, a pause between them (a minute with strict ones), stop at the first warning or human check and let the researcher handle it. Bulk downloading breaks their terms and can block the whole campus.

## Check every file

- Is it that paper? Match the printed DOI, or the full title as one phrase; loose words from the title gave wrong matches.
- Is it complete? `%PDF` at the start, `%%EOF` at the end, page count close to the metadata.
- Is it the article and not a poster, slides, an abstract or the thesis with the same title?
- Note which version was read (published, accepted, preprint).

"Saved" in a browser log is not a file on disk. Look.

## Turn PDFs into text

For quick reading, the PDF's own text layer is enough: `pdf_to_text.py`. For in-depth reading and extraction use a converter that keeps equations and tables (Marker did best in the source review; Docling for figures). Try three candidates on ten of your own papers and compare. Whatever you use:

- **Keep page marks** (`<!-- page 7 -->`). Without them two readers cannot cite the same place.
- Measure what was lost: share of the PDF's words present in the text, per page. Look at pages under 85 %.
- Remove download stamps with the institution's name, since they reveal where the copy came from (`prepare_text.py --strip "Downloaded from"`). It takes out short lines only and keeps a copy; a stamp glued to a paragraph stays and is counted.
- The PDF remains the reference for any number.

Conversion runs on an ordinary computer, one process at a time, with a memory limit. Expect one to several seconds per page on a CPU, and several GB of memory for a long thesis.

## Make it cheap to read

Agents resend everything they have read at each step, so reading page by page makes the cost grow with the square of the length. `prepare_text.py`:

- splits the text into blocks of about 8,000 tokens, with page marks;
- drops the reference list (kept aside for citation tracking);
- leaves images out, keeps captions.

Then look at its report. Dropping references is where the source review lost text: about 6 % of the documents had appendices, tables or figures removed because they came after the bibliography, and a later rule found a few more. The script now recognises running text by its ordinary words, keeps any page that has some, and lists what it removed. When in doubt it keeps, so author biographies stay. Read a sample of `texts/removed/`.

## Find repeats now

Run `find_repeats.py` before reading. The same work appears with a new title, in another language, as preprint and article, or inside a thesis. Link versions as one study in `versions.csv` (`id,version_of,note`); the counts and the map then treat them as one. Keep a thesis and its article apart if both contribute, but count a shared result once.
