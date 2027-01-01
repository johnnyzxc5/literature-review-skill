# Models and cost

## Who does what

| Task | Needs | Suitable |
|---|---|---|
| Coordinating, criteria, talking to the researcher | Judgement, memory of the project | The session you are in |
| Screening titles | Low cost, steady format | A fast or mid model; two companies |
| Quick pass | Whole-text reading | Mid or strong model |
| In-depth pass | Careful judgement | Strong model, two companies |
| Extraction | The best reader available | Strongest model at high effort |
| Checking other work | A fresh view | A new session, or another company's model |

If only one company's models are available, say so in the methods, use different model versions for the two readers, and let the researcher check a larger random sample.

## Before launching many

1. Run three documents of typical length. Note tokens and share of the quota per document.
2. Multiply. If it does not fit in the time available, change the design (two passes, serial reading, blocks), not the honesty of the description.
3. In the source review, three documents took nearly a tenth of a weekly quota: reading everything that way would have needed months. Blocks, fewer tool calls and no reference list cut the cost per page by about 60 % on normal papers and less on very short ones.

## Planning around quotas

- Order the queue by how likely each item is to change the result. Put the least useful at the end in random order with a fixed seed: if you must stop, what was read is a sample you can describe.
- The queue skips finished items, so it can restart after a cut. A failed run must leave a different mark from a good one.
- Look at the queue before reporting status. Results from tools the researcher runs by hand arrive without notice.
- Changing the effort level or the model halfway is a change of method: test it on items already decided, with the pass mark written first, and report it.

## Checking independence

After each batch, look in the session logs for: files opened outside the folder, other tools or models consulted, truncated input. In the source review nearly all the sessions of one reader (some three hundred) had called an adviser model, and about seven in ten had received an answer, before anyone noticed. They could not be called independent.

## Things that went wrong with agents

- Sessions cut after about ten minutes without output: ask for partial saves.
- Two agents writing in the same folder.
- A prompt sent with its placeholders unfilled. Generate prompts by program.
- Estimates given before measuring.
