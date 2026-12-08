# Negation and temporality in the synthetic triage baseline

## Protocol

Use eight author-written synthetic pairs to test whether changing the context
of a fixed lexicon term changes the baseline output. Four pairs contrast
current presence with current negation. Four contrast the current episode
with remote history. Keep any other stated finding unchanged within a pair.

Use the `expected_context` column in the
[paired notes](../data/synthetic_context_pairs.csv) as the author-assigned
reference for the target term. A remote mention has no assigned status for
the current episode. A second reviewer should verify the context labels and
check that unrelated findings are held fixed. Independent review is pending.

For each pair, compare the matched term set, internal band, and signal
status. Check whether the target term is matched in both variants. Report
the results separately for negation and temporality. Signal status refers to
the whole note, so an unchanged second finding may still produce a signal.

## Reproduce

From the repository root with the requirements installed:

```bash
python src/rules_engine.py --notes data/synthetic_context_pairs.csv --lexicon data/lexicon_redflags.csv --out outputs/synthetic_context_predictions.csv
python -c "import pandas as pd; d = pd.read_csv('outputs/synthetic_context_predictions.csv').fillna(''); print(d[['pair_id', 'variant', 'expected_context', 'detected_red_flags', 'risk_level', 'signal_status']].to_string(index=False))"
```

## Results

The current baseline retained the target term in both variants of every
pair. All four negation pairs and all four temporality pairs retained the
same matched terms, internal band, and signal status.

| Dimension | Pairs | Target matched in both variants | Same terms, band, and signal status |
|---|---:|---:|---:|
| Negation | 4 | 4 | 4 |
| Temporality | 4 | 4 | 4 |

For N01, both reporting and denying dyspnea produced one lexical match and
the same internal band. For T03, moving vision loss from the current episode
to remote history left both matches unchanged. Facial droop remained present
in both variants.

## Scope

These pairs characterize literal matching on a small synthetic set. Any
future context-aware approach should be evaluated on a separate set of
pairs held back during development. The internal bands do not establish
clinical risk.

## Experimental negation annotations

The prototype records direct English negation cues (`no`, `denies`, and
`denied`) immediately before a matched term in `contextual_mentions`. The
annotation applies to that occurrence. Other occurrences are marked
`not_classified`, which does not establish that a finding is present.
The legacy bands and benchmark scores still count literal matches.

This rule does not resolve coordinated lists, overlapping lexicon terms,
uncertainty, or temporality. Review the annotations as exploratory outputs
from synthetic notes.
