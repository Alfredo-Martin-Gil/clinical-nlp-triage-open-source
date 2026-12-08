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
    def test_postposed_absence_cases(self):
        from triage.engine import run_baseline

        fixtures = json.loads(
            (REPO_ROOT / "data/synthetic_postposed_negation_cases.json").read_text(
                encoding="utf-8",
            )
        )
        cases = fixtures["development"] + fixtures["reserved"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pd.DataFrame(
                {"id": case["id"], "triage_note": case["text"]} for case in cases
            ).to_csv(root / "notes.csv", index=False)
            result = run_baseline(
                root / "notes.csv", REPO_ROOT / "data/lexicon_redflags.csv",
                root / "predictions.csv",
            ).set_index("id")

        for case in cases:
            with self.subTest(case=case["id"]):
                annotations = json.loads(result.at[case["id"], "contextual_mentions"])
                self.assertCountEqual(
                    [
                        (item["term"], item["negation_status"], item["negation_cue"])
                        for item in annotations
                    ],
                    [
                        (term, "explicitly_negated" if cue else "not_classified", cue)
                        for term, cue in case["expected_cues"].items()
                    ],
                )

    def test_nested_negation_cases(self):
        from triage.engine import run_baseline

        cases = json.loads(
            (REPO_ROOT / "data/synthetic_nested_negation_cases.json").read_text(
                encoding="utf-8",
            )
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            pd.DataFrame(
                {"id": case["id"], "triage_note": case["text"]} for case in cases
            ).to_csv(root / "notes.csv", index=False)
            result = run_baseline(
                root / "notes.csv", REPO_ROOT / "data/lexicon_redflags.csv",
                root / "predictions.csv",
            ).set_index("id")

        for case in cases:
            with self.subTest(case=case["id"]):
                annotations = json.loads(result.at[case["id"], "contextual_mentions"])
                self.assertCountEqual(
                    [
                        (item["term"], item["negation_status"], item["negation_cue"],
                         item["negation_inherited_from"])
                        for item in annotations
                    ],
                    [
                        (term, "explicitly_negated" if cue else "not_classified", cue, source)
                        for term, cue, source in case["expected"]
                    ],
                )

    def test_direct_and_coordination_has_a_bounded_scope(self):
        from triage.negation import annotate_mentions

        cases = [
            ("The patient denies dyspnea and palpitations today.",
             "palpitations", [("denies", "dyspnea")]),
            ("The patient denied fever and tachypnea; palpitations persist.",
             "tachypnea", [("denied", "fever")]),
            ("The patient denies fever but reports tachypnea.",
             "tachypnea", [("", "")]),
            ("The patient denies fever and tachypnea is present.",
             "tachypnea", [("", "")]),
            ("The patient denies fever and tachypnea measurements were unavailable.",
             "tachypnea", [("", "")]),
            ("The patient denies fever and tachypnea. Tachypnea developed later.",
             "tachypnea", [("denies", "fever"), ("", "")]),
            ("The patient denies fever. And tachypnea was observed.",
             "tachypnea", [("", "")]),
            ("The patient denies fever and\ntachypnea is documented.",
             "tachypnea", [("", "")]),
            ("The patient denies fever and tachypnea?",
             "tachypnea", [("", "")]),
        ]
        for text, target, expected in cases:
            with self.subTest(text=text):
                mentions = annotate_mentions(
                    text, ["dyspnea", "palpitations", "fever", "tachypnea"],
                )
                self.assertEqual(
                    [
                        (item["negation_cue"], item["negation_inherited_from"])
                        for item in mentions if item["term"] == target
                    ],
                    expected,
                )

    def test_no_cue_scope(self):
        from triage.negation import annotate_mentions

        cases = [
            ("No dyspnea documentation was available. Dyspnea began this afternoon.",
             "dyspnea", "not_classified"),
            ("No cyanosis documentation was available.", "cyanosis", "not_classified"),
            ("No fever records were available.", "fever", "not_classified"),
            ("No dyspnea was reported.", "dyspnea", "explicitly_negated"),
            ("No cyanosis. Documentation was incomplete.", "cyanosis", "explicitly_negated"),
            ("No fever measurements were recorded.", "fever", "not_classified"),
            ("No dyspnea-free interval occurred.", "dyspnea", "not_classified"),
            ("No hypotension readings were entered in the chart.", "hypotension", "not_classified"),
            ("No palpitations–free period was reported.", "palpitations", "not_classified"),
            ("No tachypnea was observed.", "tachypnea", "explicitly_negated"),
            ("No fever. Measurements were recorded separately.", "fever", "explicitly_negated"),
            ("No fever and no cyanosis.", "cyanosis", "explicitly_negated"),
            ("No cyanosis measurements. Cyanosis is visible.", "cyanosis", "not_classified"),
        ]
        for text, term, expected in cases:
            with self.subTest(text=text, term=term):
                mentions = annotate_mentions(text, [term])
                self.assertTrue(mentions)
                self.assertEqual(
                    {mention["negation_status"] for mention in mentions},
                    {expected},
                )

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
