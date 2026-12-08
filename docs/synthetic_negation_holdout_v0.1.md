# Separate synthetic evaluation of negation annotations

## Protocol

Ten synthetic notes and 18 occurrence-level reference labels were written
before running engine 0.3.6 at commit `1829c69b3b48506c47f85db8f76643518912c404`.
The [notes](../data/synthetic_negation_holdout.csv) and
[reference labels](../data/synthetic_negation_holdout_reference.csv) were
not used to develop or tune that version of the rule. The labels are
author-assigned and have not been independently adjudicated.

Compare results by note ID, term, and occurrence number. The positive
prediction is `explicitly_negated`. A reference label of `not_negated`
also covers uncertain mentions and does not establish presence.

## Results

The engine marked 7 of 10 negated occurrences and incorrectly marked 1 of
8 other occurrences. All 18 output occurrences matched the reference keys.

| Case | Target | Error |
|---|---|---|
| H01 | First mention of dyspnea | Marked as negated when the note described missing documentation. |
| H05 | Aphasia | Missed the postposed phrase “was not observed”. |
| H07 | Tachypnea and cyanosis | Missed the second and third findings in a longer coordinated denial. |

In H01, the later affirmative mention of dyspnea remained unmarked. The
errors concern annotation scope on these synthetic notes. Keep the
annotations separate from scoring. If these examples are used to develop
future rules, use a fresh set to evaluate those changes.

## Documentation scope correction in engine 0.3.7

The rule leaves a mention unclassified when `no` modifies a documentation
or records phrase immediately after the matched finding. Direct negation
of the finding still receives an annotation. The scoring bands remain
based on literal matches.

H01 was used to develop this correction. Rerunning the same 18 reference
occurrences removed that incorrect negation mark. The engine still marked
7 of 10 negated occurrences and incorrectly marked 0 of 8 other occurrences.
The omissions in H05 and H07 remain. This rerun is a regression check for
the corrected version.

## Reproduce

Run from the repository root with the requirements installed:

```bash
python src/rules_engine.py --notes data/synthetic_negation_holdout.csv --lexicon data/lexicon_redflags.csv --out outputs/synthetic_negation_holdout_predictions.csv
python - <<'PY'
import csv
import json
from collections import Counter

with open("data/synthetic_negation_holdout_reference.csv", newline="") as file:
    expected = {
        (row["id"], row["term"], int(row["occurrence"])):
        row["expected_negation"] == "negated"
        for row in csv.DictReader(file)
    }

actual = {}
with open("outputs/synthetic_negation_holdout_predictions.csv", newline="") as file:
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
