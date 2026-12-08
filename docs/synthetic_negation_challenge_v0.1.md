# Synthetic negation challenge

## Protocol

Twelve synthetic notes were authored separately from rule development. Before
running the engine, the author recorded the expected negation status of 19
lexicon-term occurrences. See the [notes](../data/synthetic_negation_challenge.csv)
and [reference annotations](../data/synthetic_negation_challenge_reference.csv).
The reference key is note ID, term, and occurrence number within that term in
the note. Overlapping terms are counted separately. The reference has no
independent adjudication.

Here, `not_negated` means that the text does not deny the target finding at
that occurrence. It includes uncertain and historical mentions and does not
establish current presence. The only positive engine prediction is
`explicitly_negated`.

## Results

The engine at commit `0e468e84759b53a30224077a7e45586045e650ac` identified
7 of 10 negated mentions and incorrectly marked 2 of 9 other mentions as
negated. All 19 output occurrences matched the reference keys.

| Case | Finding | Observed error |
|---|---|---|
| G03 | palpitations | Missed the second term in a coordinated denial. |
| G07 | fever | Mistook the lack of a recorded measurement for denial of fever. |
| G08 | dyspnea | Mistook denial of a symptom-free interval for denial of dyspnea. |
| G09 | unilateral weakness | Missed the cue after the finding. |
| G10 | shortness of breath | Missed the shorter term nested inside the negated phrase. |

In G07 and G08, the engine left the later affirmative mention unmarked. This
challenge characterizes annotation behaviour on these synthetic examples.
Keep the negation annotation separate from scoring while its scope errors
remain unresolved.

## Scope correction in engine 0.3.3

The rule leaves a mention unclassified when `no` applies to an immediately
following measurement or reading, or to a hyphenated symptom-free interval
or period. Direct negations still receive an annotation. These patterns
cover selected phrase forms and do not resolve grammatical scope in general.

On the same 19 reference occurrences, the two incorrect negation marks
(G07 and G08) were removed. The engine still marked 7 of 10 negated
occurrences and missed G03, G09, and G10. G07 and G08 were used to develop
this correction, so the comparison is a regression check on this set.

## Postposed absence in engine 0.3.4

A matched term immediately followed by `is absent` or `was absent` is marked
as explicitly negated when the clause ends there or after `on examination`.
The annotation records the cue for that occurrence. The scoring bands remain
based on literal matches.

On the original challenge, G09 was corrected and G07 and G08 remained
unclassified. The engine marked 8 of 10 negated occurrences and incorrectly
marked 0 of 9 other occurrences. G03 and G10 remain unresolved.

The [synthetic cases](../data/synthetic_postposed_negation_cases.json) were
labelled before implementation. The two development notes matched their
reference annotations. On the eight reserved notes, the rule missed 0 of 3
negated occurrences and incorrectly marked 0 of 8 other occurrences.
These author-labelled examples characterize only the tested phrase forms.

## Nested matches in engine 0.3.5

A match fully contained in a directly negated match inherits that cue for
the same occurrence. The annotation records the enclosing term in
`negation_inherited_from`. Separate occurrences and partial overlaps retain
their own annotations. The scoring bands remain based on literal matches.

G10 was corrected. On the original challenge, the engine marked 9 of 10
negated occurrences and incorrectly marked 0 of 9 other occurrences.
G03 remains unresolved. Five author-labelled [regression notes](../data/synthetic_nested_negation_cases.json) cover full containment,
repeated mentions, measurement scope, partial overlap, and a separate
affirmed finding.

## Two findings joined by and in engine 0.3.6

A second lexicon match inherits `denies` or `denied` when only `and`
separates it from the directly negated match. The second match must end
before a full stop, semicolon, or the end of the note, with optional
`today` or `now`. The annotation records the first term in
`negation_inherited_from`. Longer lists and other conjunctions are
outside this rule. The scoring bands remain based on literal matches.

G03 was corrected. On the original challenge, the engine marked all 10
negated occurrences and incorrectly marked 0 of 9 other occurrences.
This is a regression result on the author-labelled synthetic set.

## Reproduce

Run from the repository root with the requirements installed:

```bash
python src/rules_engine.py --notes data/synthetic_negation_challenge.csv --lexicon data/lexicon_redflags.csv --out outputs/synthetic_negation_challenge_predictions.csv
python - <<'PY'
import csv
import json
from collections import Counter

with open("data/synthetic_negation_challenge_reference.csv", newline="") as file:
    expected = {
        (row["id"], row["term"], int(row["occurrence"])):
        row["expected_negation"] == "negated"
        for row in csv.DictReader(file)
    }

actual = {}
with open("outputs/synthetic_negation_challenge_predictions.csv", newline="") as file:
    for row in csv.DictReader(file):
        occurrences = Counter()
        for mention in json.loads(row["contextual_mentions"]):
            term = mention["term"]
            occurrences[term] += 1
            key = (row["id"], term, occurrences[term])
            if key in actual:
                raise SystemExit(f"Duplicate output occurrence: {key}")
            actual[key] = mention["negation_status"] == "explicitly_negated"

if actual.keys() != expected.keys():
    raise SystemExit(
        f"Missing occurrences: {sorted(expected.keys() - actual.keys())}; "
        f"unexpected occurrences: {sorted(actual.keys() - expected.keys())}"
    )

counts = Counter((expected[key], actual[key]) for key in expected)
for reference, observed in ((True, True), (True, False), (False, True), (False, False)):
    print(f"Reference negated={reference}, predicted negated={observed}: "
          f"{counts[reference, observed]}")
for key in expected:
    if expected[key] != actual[key]:
        print(f"{key}: expected negated={expected[key]}, observed {actual[key]}")
PY
```
