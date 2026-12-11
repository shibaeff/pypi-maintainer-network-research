"""Boundary and evidence tests for the new, separate label export."""

import unittest
import mixed_labels as m


class LabelTests(unittest.TestCase):
    def test_count_boundaries_and_duplicate_accounts(self):
        for n, band, label in [
            (0, "unknown", "no_recorded_maintainers"),
            (1, "one", "single_account"),
            (2, "2-10", "small_team"),
            (10, "2-10", "small_team"),
            (11, "11-50", "organised_or_larger"),
            (50, "11-50", "organised_or_larger"),
            (51, ">50", "organised_or_larger"),
        ]:
            row = m.classify("p", {"accounts": list(map(str, range(n))) * 2})
            self.assertEqual(
                (row["maintainer_count"], row["size_band"], row["mixed_primary"]),
                (n, band, label),
            )

    def test_explicit_review_required_and_provisional_company(self):
        for n in [0, 1]:
            a = {
                "accounts": list(map(str, range(n))),
                "corporate_backing_reviewed": True,
                "corporate_backing": True,
                "corporate_evidence_source": "reviewed public filing",
            }
            self.assertEqual(m.classify("p", a)["mixed_primary"], "organised_or_larger")
        for mapped in [False, True]:
            row = m.classify(
                "p",
                {"accounts": ["a"], "owner_type": "company", "owner_mapped": mapped},
            )
            self.assertEqual(row["mixed_primary"], "single_account")
            self.assertEqual(
                row["mixed_provisional"],
                "organised_or_larger" if mapped else "single_account",
            )
        self.assertEqual(
            m.classify("p", {"owner_type": "company"})["mixed_provisional"],
            "no_recorded_maintainers",
        )
        self.assertEqual(
            m.classify("p", {"accounts": ["a"], "corporate_backing": True})[
                "mixed_primary"
            ],
            "single_account",
        )
        self.assertEqual(
            m.classify(
                "p",
                {"accounts": ["a"], "owner_type": "Organisation", "owner_mapped": True},
            )["mixed_primary"],
            "single_account",
        )


class ExperimentTests(unittest.TestCase):
    def test_unknown_exclusion_and_permutation_counts(self):
        import networkx as nx
        from mixed_experiments import mixing

        g = nx.DiGraph([("a", "b"), ("b", "c"), ("c", "a")])
        rows = {"a": "single_account", "b": "small_team", "c": "unknown"}
        x = mixing(g, rows, False, 9, 7)
        self.assertEqual((x["nodes"], x["edges"], len(x["null"])), (2, 1, 9))
        self.assertEqual(sum(map(sum, x["matrix"])), 1)
        self.assertGreaterEqual(x["p_plus_one"], 0.1)
        self.assertEqual(mixing(g, rows, True, 9, 7)["edges"], 3)

    def test_exposure_denominators(self):
        from mixed_experiments import exposure_summary

        x = exposure_summary({"a", "b"}, {"a", "c"}, {"a", "b", "c", "d"})
        self.assertEqual(
            x,
            {
                "exposed_count": 1,
                "group_denominator": 2,
                "within_group_fraction": 0.5,
                "whole_core_denominator": 4,
                "whole_core_fraction": 0.25,
            },
        )

    def test_actual_coverage_and_draw_contract(self):
        import json
        from pathlib import Path

        p = Path(__file__).parent
        if not (p / "mixed_results.json").exists():
            self.skipTest("post-run export check")
        r = json.loads((p / "mixed_results.json").read_text())
        self.assertEqual(r["coverage"]["all"]["n"], 1059)
        self.assertEqual(r["coverage"]["core"]["n"], 1000)
        self.assertEqual(
            r["coverage"]["all"]["mixed_provisional"],
            {
                "single_account": 450,
                "small_team": 436,
                "organised_or_larger": 106,
                "no_recorded_maintainers": 67,
            },
        )
        self.assertEqual(
            r["coverage"]["core"]["mixed_provisional"],
            {
                "single_account": 418,
                "small_team": 420,
                "organised_or_larger": 97,
                "no_recorded_maintainers": 65,
            },
        )
        import csv

        rows = list(csv.DictReader((p / "mixed_labels.csv").read_text().splitlines()))
        self.assertEqual(len(rows), 1059)
        self.assertTrue(all(row["mixed_provisional"] for row in rows))
        exposures = list(
            csv.DictReader((p / "mixed_failure_exposure.csv").read_text().splitlines())
        )
        from mixed_experiments import POLICIES

        expected_rows = (
            8 * 4 * sum(len(r["coverage"]["core"][policy]) for policy in POLICIES)
        )
        self.assertEqual(len(exposures), expected_rows)
        self.assertEqual(
            r["coverage"]["all"]["mixed_registry"],
            {
                "single_account": 450,
                "small_team": 436,
                "organised_or_larger": 173,
            },
        )
        self.assertEqual(
            r["coverage"]["core"]["mixed_registry"],
            {
                "single_account": 418,
                "small_team": 420,
                "organised_or_larger": 162,
            },
        )
        for row in exposures:
            self.assertEqual(int(row["whole_core_denominator"]), 1000)
            self.assertAlmostEqual(
                float(row["within_group_fraction"]),
                int(row["exposed_count"]) / int(row["group_denominator"]),
            )
            self.assertAlmostEqual(
                float(row["whole_core_fraction"]), int(row["exposed_count"]) / 1000
            )
        for x in r["mixing"].values():
            self.assertEqual(len(x["null"]), 500)
        for x in r["centrality"].values():
            self.assertEqual(len(x["null"]), 200)


if __name__ == "__main__":
    unittest.main()
