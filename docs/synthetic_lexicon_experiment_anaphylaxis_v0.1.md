# Synthetic lexicon experiment — `anaphylaxis`

## Question

Does adding `anaphylaxis` to the lexicon change the output for case 130, “Anaphylaxis after bee sting”, or for any other note in the 180-case synthetic benchmark?

## Method

Run the benchmark at [commit `9d8fc63`](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/commit/9d8fc63c81501b751a62a67c16167eeb9d2a14f0) with the original lexicon and then with a temporary copy containing one additional entry. Use the same synthetic notes and scoring rules for both runs. Compare the matched terms, hit counts, and output bands for each case ID.

From the repository root, with the project dependencies installed, run:

```bash
python - <<'PY'
from pathlib import Path

source = Path("data/lexicon_redflags.csv")
target = Path("outputs/lexicon_anaphylaxis_experiment.csv")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(
    source.read_text(encoding="utf-8").rstrip()
    + "\nanaphylaxis,allergic_reaction,5,en,Experimental term\n",
    encoding="utf-8",
)
PY

python src/rules_engine.py --notes data/notes_synthetic.csv \
  --lexicon data/lexicon_redflags.csv --out outputs/anaphylaxis_before.csv

python src/rules_engine.py --notes data/notes_synthetic.csv \
  --lexicon outputs/lexicon_anaphylaxis_experiment.csv \
  --out outputs/anaphylaxis_after.csv
```

Compare `risk_level`, `risk_score`, and `detected_red_flags` in the two outputs, aligned by `id`. The current engine counts matched terms. The weight supplied in the additional row does not enter the scoring calculation.

## Results

Case 130 was the only case whose matched terms, hit count, or internal band changed. The engine detected `anaphylaxis`, the hit count increased from zero to one, and the output moved from `low` to `intermediate`. The project-assigned reference label was `high`.

| Outcome | Original lexicon | Experimental lexicon |
|---|---:|---:|
| Cases with zero matches | 106 | 105 |
| Reference `high` assigned to `low` | 38 | 37 |
| Reference `high` assigned to `intermediate` | 36 | 37 |
| Reference `high` assigned to `high` | 10 | 10 |
| Exact agreement with reference labels | 65/180 | 65/180 |

## Interpretation

Under the current rule, one match produces `intermediate`. Exact agreement remained at 65 of 180 because both outputs differed from case 130’s reference label of `high`. The move from `low` to `intermediate` is visible in the band-specific counts.

The term was selected after reviewing case 130. This experiment demonstrates the effect of a targeted edit on an already inspected synthetic dataset. Performance on independent notes remains unmeasured. The rationale for the case’s reference label remains open for review.

[Audit of the 38 cases](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/blob/9d8fc63c81501b751a62a67c16167eeb9d2a14f0/docs/synthetic_high_to_low_audit_v0.1.md) · [Scoring rule](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/blob/9d8fc63c81501b751a62a67c16167eeb9d2a14f0/src/triage/scoring.py)
