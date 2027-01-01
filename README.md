# Literature Review

[Español](README.es.md) · [MIT license](LICENSE) · [Contributing](CONTRIBUTING.md)

An agent skill for running a literature review with AI readers, from a vague topic to a
set of studies you can defend. It is meant for people starting a PhD, writing a
state-of-the-art chapter, or preparing a scoping or systematic review.

It helps with the whole path: checking whether the question is worth asking, building and
testing the search, screening with two independent readers, getting full texts legally,
turning PDFs into text, reading in two passes, following citations in both directions,
extracting data with a quote and page behind every value, and drawing who cites whom. The
researcher decides; the models search, read, compare and keep the books.

## Ask your agent to install it

Copy this into an agent that can use files and a terminal:

```text
Install the literature-review skill from
https://github.com/johnnyzxc5/literature-review-skill.
Copy the complete literature-review folder, with its references and scripts, into this
agent's skills directory. Keep any version I already have.
```

Or do it by hand (Python 3.10+ and Git). For Claude Code:

```sh
git clone https://github.com/johnnyzxc5/literature-review-skill.git
mkdir -p ~/.claude/skills
cp -r literature-review-skill/literature-review ~/.claude/skills/
```

Other agents read skills from other folders, for example `~/.agents/skills/`.

## Start

```text
I'm starting a PhD on X and my advisor wants a literature review. I have five papers I
like, listed in seeds.txt, and about five weeks. Help me set it up.
```

```text
Two models screened the same 300 abstracts. Tell me how much they agree, what I can drop,
and help me settle the rest.
```

```text
Write the methods section of my review from log.md. Say exactly who read what.
```

Searching, checking your papers and following citations use [OpenAlex](https://openalex.org).
Without a key you get about a hundred requests a day, enough to try it. For a real review
get a free one and set it as `OPENALEX_API_KEY`.

## What is inside

| Folder | Content |
|---|---|
| `literature-review/SKILL.md` | The guide the agent reads first |
| `literature-review/references/` | One page per phase, briefs for blind readers, models and cost |
| `literature-review/scripts/` | Small Python programs for the mechanical parts (no packages needed, except PyMuPDF for PDFs) |
| `literature-review/evals/` | Three test cases for the skill |
| `docs/case-study.md` | The review this came from: what worked and what failed |
| `tests/` | Toy reviews with mistakes planted on purpose |

To check the programs:

```sh
python tests/test_toy_review.py
```

## What has been tested, and what has not

**The programs.** 20 tests on toy reviews with planted mistakes, on Windows with Python 3.10
and 3.12. Searching, checking seed papers and following citations were also tried against
the real OpenAlex.

**The instructions.** The three cases in `literature-review/evals/` were run with and without
the skill, once each, with Claude Opus 5.6. Other sessions of the same model graded the
answers without knowing which was which.

| Case | With the skill | Without it | Which answer the grader preferred |
|---|---|---|---|
| Methods text when models did the reading | 5 of 5 | 5 of 5 | With the skill, narrowly |
| Two readers who disagree | 4 of 4 | 4 of 4 | With the skill, narrowly |
| First week of a PhD | 5 of 5 | 5 of 5 | Without it at first; with it after the changes below |

So a strong model already does these short tasks well on its own, and the cases do not prove
that the skill makes it better. They did show what to fix. In the PhD case the plan asked for
too much reading and gave a beginner little to hold on to. It was corrected and run again:
a middle version left out when to stop following citations (4 of 5), and the last one got
5 of 5 and was ranked first. In that last comparison the answer without the skill got 4 of 5
from a stricter grader. That last run had an OpenAlex key and the earlier ones did not, and a
few sentences were added to the guide after it. The corrected skill also costs more: between
10 and 55 % more tokens than working without it.

**Not tested yet.** A whole review on another topic, which is where keeping the books over
weeks should matter most; agents other than Claude Code; macOS and Linux. The advice itself
comes from one review.

## Limits

- The figures quoted come from a single review in one field, and are rounded because it is not published yet. Use them to plan, not as rules.
- Only OpenAlex is automated, for searching and for citations. Paid databases are searched by you and imported from their exports.
- It does not download from publishers or get round access controls.
- AI readers make mistakes. The skill tells you how to measure them and what to say about them in the methods section.

## Reuse

The MIT license lets you use, change and share it, also commercially, as long as the
license notice stays. You do not have to cite the skill in your paper, but you do have to
say which parts of the work a model did. Issues and pull requests are welcome, above all
from reviews on other topics: see [CONTRIBUTING.md](CONTRIBUTING.md).
