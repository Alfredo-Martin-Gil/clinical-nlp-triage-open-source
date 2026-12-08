import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
SIGNAL = "lexicon_signal_detected"
NO_SIGNAL = "no_lexicon_signal_detected"

# Each row records the matched terms, internal band, and signal status.
EXPECTED = {
    "D01": {
        "original": ("dyspnea", "intermediate", SIGNAL),
        "rephrased": ("", "low", NO_SIGNAL),
    },
    "D02": {
        "original": ("cyanosis|dyspnea", "high", SIGNAL),
        "rephrased": ("", "low", NO_SIGNAL),
    },
    "D03": {
        "original": ("shortness of breath", "intermediate", SIGNAL),
        "rephrased": ("shortness of breath", "intermediate", SIGNAL),
    },
    "D04": {
        "original": ("dyspnea", "intermediate", SIGNAL),
        "rephrased": ("shortness of breath", "intermediate", SIGNAL),
    },
    "S01": {
        "original": ("exertional syncope", "intermediate", SIGNAL),
        "rephrased": ("", "low", NO_SIGNAL),
    },
    "S02": {
        "original": ("syncope without prodrome", "intermediate", SIGNAL),
        "rephrased": ("", "low", NO_SIGNAL),
    },
    "S03": {
        "original": ("palpitations", "intermediate", SIGNAL),
        "rephrased": ("palpitations", "intermediate", SIGNAL),
    },
    "S04": {
        "original": ("", "low", NO_SIGNAL),
        "rephrased": ("", "low", NO_SIGNAL),
    },
}


def matched_terms(value):
    return set(value.split("|")) if value else set()


class TestSyntheticRephrasing(unittest.TestCase):
    def test_each_variant_retains_its_recorded_baseline_behaviour(self):
        with tempfile.TemporaryDirectory() as directory:
            predictions = Path(directory) / "predictions.csv"
            run = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "src/rules_engine.py"),
                    "--notes", str(REPO_ROOT / "data/synthetic_rephrasing_pairs.csv"),
                    "--lexicon", str(REPO_ROOT / "data/lexicon_redflags.csv"),
                    "--out", str(predictions),
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            rows = pd.read_csv(predictions, keep_default_na=False)

        expected_keys = Counter(
            (pair_id, variant)
            for pair_id, variants in EXPECTED.items()
            for variant in variants
        )
        self.assertDictEqual(
            dict(Counter(zip(rows["pair_id"], rows["variant"]))),
            dict(expected_keys),
            "Expected exactly one row per pair and variant.",
        )

        for row in rows.itertuples(index=False):
            terms, band, signal = EXPECTED[row.pair_id][row.variant]
            comparisons = {
                "matched terms": (matched_terms(terms), matched_terms(row.detected_red_flags)),
                "internal band": (band, row.risk_level),
                "signal status": (signal, row.signal_status),
            }
            for field, (expected, actual) in comparisons.items():
                with self.subTest(pair=row.pair_id, variant=row.variant, field=field):
                    self.assertEqual(expected, actual, f"Expected {expected!r}, observed {actual!r}.")
