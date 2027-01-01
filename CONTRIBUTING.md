# Contributing

Fork the repository, make one focused change, and open a pull request that says what
was wrong, what happens now, and how you checked it. Contributions are under the
repository's MIT license.

The most useful contribution is a report of a real review on another topic: which step
did not fit, what the skill got wrong, what it cost. The advice comes from a single
review, so a case that contradicts it is worth more than one that confirms it. Round
your figures and leave out the field if your review is not published yet.

Keep the skill general. Facts about one project, one field or one researcher's
preferences belong in that project's review folder. Say where a number comes from, and
do not turn one case into a rule.

Use Python 3.10+ and run the tests from the repository root:

```sh
python tests/test_toy_review.py
```

They need no network, keys or packages (the PDF test is skipped without PyMuPDF). If you
add or change a program, add a test with a planted mistake that the old version misses.
If you change the instructions, run the cases in `literature-review/evals/` with and
without the skill and report both results, also when they are equal.

Use invented papers and answers in examples. Never submit PDFs, abstracts you may not
share, API keys, e-mail addresses, names of people who helped, or paths of your computer.

Do not add anything that downloads in bulk from publishers, gets round access controls or
usage limits, or presents the work of a model as the work of a person.
