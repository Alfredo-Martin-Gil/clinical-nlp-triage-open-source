import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestBenchmarkValidation(unittest.TestCase):
    def test_invalid_bands_and_missing_text_fail_before_writing_metrics(self):
        valid = {
            "id": "case-1",
            "text": "A synthetic note.",
            "entity": "example",
            "label": "high",
            "risk_score": 0,
            "risk_level": "low",
            "detected_red_flags": "",
        }
        examples = [
            ("label", None, "Invalid or missing label"),
            ("risk_level", "unexpected", "Invalid or missing risk_level"),
            ("text", "   ", "Missing or blank text"),
        ]
        for column, value, message in examples:
            with self.subTest(column=column), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                predictions = root / "predictions.csv"
                pd.DataFrame([dict(valid, **{column: value})]).to_csv(predictions, index=False)
                metrics = root / "metrics.json"
                result = subprocess.run(
                    [
                        sys.executable,
                        str(REPO_ROOT / "scripts/evaluate_synthetic_baseline.py"),
                        "--predictions", str(predictions),
                        "--json-out", str(metrics),
                        "--entity-csv", str(root / "entities.csv"),
                        "--errors-csv", str(root / "errors.csv"),
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertIn("case-1", result.stderr)
                self.assertFalse(metrics.exists())
