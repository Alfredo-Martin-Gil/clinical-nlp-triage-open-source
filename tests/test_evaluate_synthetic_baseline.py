import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EVALUATOR = Path(__file__).resolve().parents[1] / "scripts" / "evaluate_synthetic_baseline.py"


class SyntheticBaselineEvaluationTests(unittest.TestCase):
    def test_rates_are_null_for_a_dataset_without_high_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            predictions = root / "predictions.csv"
            metrics = root / "metrics.json"
            predictions.write_text(
                "id,text,entity,label,risk_score,risk_level,detected_red_flags\n"
                "1,Synthetic example,test,low,0,low,\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [
                    sys.executable, str(EVALUATOR),
                    "--predictions", str(predictions),
                    "--json-out", str(metrics),
                    "--entity-csv", str(root / "entities.csv"),
                    "--errors-csv", str(root / "errors.csv"),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(metrics.read_text(encoding="utf-8"))

        self.assertEqual(report["truth_high"], 0)
        self.assertIsNone(report["high_sensitivity_exact_band"])
        self.assertIsNone(report["high_predicted_low_rate"])
        self.assertIsNone(report["high_predicted_intermediate_rate"])
