import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from triage.engine import run_baseline


class TestExplicitNegation(unittest.TestCase):
    def test_context_annotations_preserve_literal_matches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pd.DataFrame({"triage_note": [
                "The patient denies dyspnea, but reports palpitations.",
                "No palpitations. Dyspnea began later.",
                "No dyspnea initially. Dyspnea developed later.",
                "Cannot rule out dyspnea.",
                None,
            ]}).to_csv(root / "notes.csv", index=False)
            pd.DataFrame({"term": ["dyspnea", "palpitations"]}).to_csv(
                root / "lexicon.csv", index=False,
            )
            result = run_baseline(root / "notes.csv", root / "lexicon.csv", root / "out.csv")

        def annotations(index):
            return [
                (m["term"], m["negation_status"], m["negation_cue"])
                for m in json.loads(result.loc[index, "contextual_mentions"])
            ]

        self.assertEqual(annotations(0), [
            ("dyspnea", "explicitly_negated", "denies"),
            ("palpitations", "not_classified", ""),
        ])
        self.assertEqual(annotations(1), [
            ("dyspnea", "not_classified", ""),
            ("palpitations", "explicitly_negated", "no"),
        ])
        self.assertEqual(annotations(2), [
            ("dyspnea", "explicitly_negated", "no"),
            ("dyspnea", "not_classified", ""),
        ])
        self.assertEqual(annotations(3), [("dyspnea", "not_classified", "")])
        self.assertEqual(annotations(4), [])
        self.assertEqual(result.loc[0, "risk_score"], 2)
