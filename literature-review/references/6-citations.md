# Phase 6. Citation tracking (snowballing)

Goal: the studies the search string missed. Do not treat it as a finishing touch; in the source review about three in every five studies came from here.

## One round

1. **Seeds of the round:** studies included in depth and not tracked yet. Leave out those whose inclusion hangs on an open question. One doubtful seed brought several hundred records.
2. **Both directions.** What they cite (backward) and who cites them (forward). Forward found most of the new studies in the second round (about three in four).
3. **More than one index.** `snowball.py` uses OpenAlex and says which works never arrived. Add Semantic Scholar where OpenAlex has no references, and for theses and books take the bibliography out of the text itself.
4. **Remove what is known**, keeping its earlier decision. Compare identifiers and titles, also without spaces.
5. **Keep account of what was set aside unread and why** (after the cut-off date, not a document, seed later dropped). Go over that list every round: in the source review some twenty works sat there unread because the index gave them a wrong document type.
6. **Same screening, same criteria**, reported separately in the flow diagram.
7. Finish reading before the next round. Starting early meant more than a dozen small batches of late seeds.

## Measure before you read

Count the new records first and estimate the yield. In the source review:

| Round | Records screened | New studies per record screened |
|---|---|---|
| 1 | The most | About one in sixty |
| 2 | Somewhat fewer | The same as the first |
| 3 | About half of the first | Some three and a half times fewer |

A shortcut is to read only records linked to two or more seeds. Test it on the round already read: in the source review it would have found a little over half of the studies while reading just under a quarter of the records. That is fine for a quick look and not for a publishable review.

## When to stop

Choose the rule beforehand: a round adds nothing, the yield falls under a stated level, or a maximum number of rounds. Then report which one applied. Stopping at a maximum is not the same as running dry.

## Keep the links

Store every relation (`from`, `to`, index, date) from the first day. They become the citation map in phase 8.
