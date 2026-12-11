"""Tests for independently observed PyPI organisation-owner evidence."""

import json
import unittest
from collections import Counter
from pathlib import Path
from mixed_labels import classify

ROOT = Path(__file__).resolve().parent


class RegistryEvidenceTests(unittest.TestCase):
    def test_registry_organisation_resolves_missing_accounts_without_inventing_count(
        self,
    ):
        evidence = {
            "package": "example",
            "source_url": "https://pypi.org/project/example/",
            "title": "example · PyPI",
            "registry_links": [
                {"heading": "Owner", "href": "/org/community/", "label": "Community"}
            ],
            "retrieved_at": "2026-12-09",
            "source_sha256": "a" * 64,
        }
        label = classify("example", {"accounts": [], "in_core": True}, evidence)
        self.assertEqual(label["mixed_registry"], "organised_or_larger")
        self.assertEqual(label["maintainer_account_count"], 0)
        self.assertFalse(label["reviewed_corporate"])
        self.assertTrue(label["registry_organisation_verified"])

    def test_different_package_evidence_is_rejected(self):
        evidence = {
            "package": "other",
            "source_url": "https://pypi.org/project/other/",
            "title": "other · PyPI",
            "registry_links": [
                {"heading": "Owner", "href": "/org/community/", "label": "Community"}
            ],
        }
        label = classify("example", {"accounts": []}, evidence)
        self.assertEqual(label["mixed_registry"], "no_recorded_maintainers")

    def test_organisation_in_credits_or_description_is_not_registry_owner(self):
        evidence = {
            "package": "example",
            "source_url": "https://pypi.org/project/example/",
            "title": "example · PyPI",
            "registry_links": [
                {"heading": "Credits", "href": "/org/community/", "label": "Community"}
            ],
        }
        label = classify("example", {"accounts": []}, evidence)
        self.assertFalse(label["registry_organisation_verified"])

    def test_all_missing_records_have_live_registry_evidence(self):
        nodes = json.loads((ROOT / "sanitized_graph.json").read_text())["nodes"]
        eligible = [
            n
            for n in nodes
            if not n["accounts"]
            and not (n.get("owner_type") == "company" and n.get("owner_mapped"))
        ]
        self.assertEqual(len(eligible), 67)
        counts = Counter()
        for node in nodes:
            path = (
                ROOT
                / "maintainer_evidence"
                / "native_pypi"
                / (node["package"] + ".json")
            )
            evidence = json.loads(path.read_text()) if path.exists() else None
            label = classify(node["package"], node, evidence)
            counts[label["mixed_registry"]] += 1
            if node in eligible:
                self.assertTrue(
                    label["registry_organisation_verified"], node["package"]
                )
        self.assertEqual(
            dict(counts),
            {"single_account": 450, "small_team": 436, "organised_or_larger": 173},
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
