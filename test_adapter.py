"""Safe synthetic metadata fixtures: no original identities are needed."""

import json, tempfile, unittest
from pathlib import Path
from adapter import load


class AdapterTests(unittest.TestCase):
    def fixture(self):
        return {
            "nodes": [
                {
                    "package": "demo",
                    "in_core": True,
                    "owner_type": "unknown_org",
                    "accounts": ["account_" + "0" * 24],
                    "orgs": [],
                    "owner_id": "",
                    "roles": {"account_" + "0" * 24: "Owner"},
                }
            ],
            "edges": [],
        }

    def read(self, data):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "graph.json"
            p.write_text(json.dumps(data))
            return load(p)

    def test_safe_fixture(self):
        g, a = self.read(self.fixture())
        self.assertEqual(g.nodes["demo"]["roles"]["account_" + "0" * 24], "Owner")
        self.assertTrue(a["public_snapshot"])

    def test_reject_unallowlisted_metadata(self):
        d = self.fixture()
        d["nodes"][0]["contact"] = "not-public"
        self.assertRaises(ValueError, self.read, d)

    def test_reject_unpseudonymized_handle(self):
        d = self.fixture()
        d["nodes"][0]["accounts"] = ["example-handle"]
        self.assertRaises(ValueError, self.read, d)

    def test_reject_unknown_role(self):
        d = self.fixture()
        d["nodes"][0]["roles"]["account_" + "0" * 24] = "administrator"
        self.assertRaises(ValueError, self.read, d)

    def test_reject_missing_endpoint(self):
        d = self.fixture()
        d["edges"] = [
            dict(source="demo", target="absent", conditional=False, specifier="")
        ]
        self.assertRaises(ValueError, self.read, d)


if __name__ == "__main__":
    unittest.main()
