# Synthetic lexicon experiment — word order in case 7

## Question

Does adding `syncope with chest pain` as an explicit variant of the existing entry `chest pain with syncope` change the result for case 7 or any other note in the 180-case synthetic benchmark?

## Reproduction

Use [commit `9459d04`](https://github.com/Alfredo-Martin-Gil/clinical-nlp-triage-open-source/commit/9459d047727bd7a42e40c349837d77ab56310b9b) with the project dependencies installed. Run the same notes and scoring rules against the original lexicon and a temporary copy containing the additional phrase.

```bash
python - <<'PY'
from pathlib import Path

source = Path("data/lexicon_redflags.csv")
target = Path("outputs/lexicon_syncope_word_order.csv")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(
    source.read_text(encoding="utf-8").rstrip()
    + "\nsyncope with chest pain,syncope,5,en,Experimental word-order variant\n",
    encoding="utf-8",
)
PY

python src/rules_engine.py --notes data/notes_synthetic.csv \
  --lexicon data/lexicon_redflags.csv --out outputs/syncope_before.csv

python src/rules_engine.py --notes data/notes_synthetic.csv \
  --lexicon outputs/lexicon_syncope_word_order.csv --out outputs/syncope_after.csv

python - <<'PY'
import pandas as pd

fields = ["detected_red_flags", "risk_score", "risk_level"]
before = pd.read_csv("outputs/syncope_before.csv").set_index("id")
after = pd.read_csv("outputs/syncope_after.csv").set_index("id")
assert len(before) == len(after) == 180
assert before.index.is_unique and after.index.is_unique
after = after.reindex(before.index)
assert before[["text", "label"]].equals(after[["text", "label"]])
before_values = before[fields].fillna("")
after_values = after[fields].fillna("")
changed = before_values.ne(after_values).any(axis=1)
print(before_values.loc[changed].join(
    after_values.loc[changed], lsuffix="_before", rsuffix="_after"
).to_string())
PY
```

## Results

Case 7, “Syncope with chest pain”, was the only case whose matched terms, hit count, or internal band changed. The added phrase produced one match and moved the case from `low` to `intermediate`. Its project-assigned reference label was `high`.

| Outcome | Original lexicon | With word-order variant |
|---|---:|---:|
| Cases with zero matches | 106 | 105 |
| Reference `high` assigned to `low` | 38 | 37 |
| Reference `high` assigned to `intermediate` | 36 | 37 |
| Reference `high` assigned to `high` | 10 | 10 |
| Exact agreement with reference labels | 65/180 | 65/180 |

## Comparison with the `anaphylaxis` experiment

The two experiments started independently from the original lexicon. Case 130 recovered a match by adding a term absent from the lexicon. Case 7 recovered a match by adding a second word order for a combination already represented. Each edit affected one note, and the existing one-hit rule produced `intermediate` in both cases. Exact agreement stayed at 65 of 180 in each run.

The added phrase was selected after reviewing case 7. This experiment measures the effect of one explicit variant on the inspected benchmark. Recognition of other paraphrases remains unmeasured. A follow-up experiment could check whether equivalent variants are counted once when both appear in the same note.

[Case audit](synthetic_high_to_low_audit_v0.1.md) · [`anaphylaxis` experiment](synthetic_lexicon_experiment_anaphylaxis_v0.1.md)
