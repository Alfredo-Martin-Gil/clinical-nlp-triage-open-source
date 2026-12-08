# Wording sensitivity of the synthetic triage baseline

## Protocol

This exploratory stress test asks whether literal matching changes when two
English-language notes describe the same synthetic prehospital scenario.
The dataset contains eight author-written pairs: four about dyspnea and four
about syncope. Within each pair, the symptom, timing, associated findings and
outcome are held fixed where specified. The set includes synonym substitutions,
word-order changes and notes that remain outside the lexicon in both variants.
It deliberately probes the fixed v0.3 lexicon, so the examples are not a random
sample or an independently adjudicated set.

Compare the matched term set, internal band and presence of any lexicon signal
within each pair. Count a loss of signal when the original has at least one
match and the rephrasing has zero. Run both variants in one invocation with
the same engine and lexicon.

## Reproduce

From the repository root with the requirements installed:

```bash
python src/rules_engine.py --notes data/synthetic_rephrasing_pairs.csv --lexicon data/lexicon_redflags.csv --out outputs/synthetic_rephrasing_predictions.csv
python -c "import pandas as pd; d = pd.read_csv('outputs/synthetic_rephrasing_predictions.csv').fillna(''); print(d[['pair_id', 'variant', 'risk_score', 'risk_level', 'detected_red_flags']].to_string(index=False))"
```

The pair IDs link the results below to the
[original and rephrased notes](../data/synthetic_rephrasing_pairs.csv).

## Regression check

CI runs `tests/test_synthetic_rephrasing.py` as part of the existing test suite.
The test compares matched terms, internal band, and signal status for each
original and rephrased note. A failure identifies the pair, variant, and field
that changed.

If a baseline change is intentional, reproduce the paired evaluation and
review the differences for each affected variant. Update the test expectations
and the results in this report together, and explain the reason for the
change in the pull request.

## Results

- **5/8** pairs changed their set of matched terms.
- **4/8** pairs changed internal band. Each of those four went from one or more
  matches to zero, equivalent to **4/7** among originals with any match.
- **1/8** changed matched terms while retaining the same internal band.
- **1/8** returned zero matches in both variants.

| Pair | Wording change | Matched terms, original → rephrased | Internal band |
|---|---|---|---|
| D01 | Clinical term to plain language | dyspnea → none | intermediate → low |
| D02 | Clinical terms to plain language | cyanosis, dyspnea → none | high → low |
| D03 | Word order | shortness of breath → shortness of breath | intermediate → intermediate |
| D04 | Two lexicon expressions for the symptom | dyspnea → shortness of breath | intermediate → intermediate |
| S01 | Exertional syncope to fainting while running | exertional syncope → none | intermediate → low |
| S02 | Technical wording to a witness-style description | syncope without prodrome → none | intermediate → low |
| S03 | Word order and sentence structure | palpitations → palpitations | intermediate → intermediate |
| S04 | Synonyms for fainting and recovery | none → none | low → low |

The D04 pair shows that a band can stay stable even when the explanation
changes. The S04 pair shows that stability can also reflect lack of coverage
in both variants. Internal bands are counts of lexical signals. They do not
establish patient risk. The observed fractions describe these eight authored
pairs only and are not estimates of clinical performance or population-level
robustness.
