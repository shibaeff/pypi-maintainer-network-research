import itertools, json, math, unittest
from pathlib import Path
import networkx as nx
from adapter import load

P = Path(__file__).parent


class Tests(unittest.TestCase):
    def test_orientation_union(self):
        g = nx.DiGraph([("app", "lib"), ("lib", "base"), ("other", "base")])
        self.assertEqual(nx.ancestors(g, "base"), {"app", "lib", "other"})
        self.assertEqual(nx.ancestors(g, "app"), set())
        self.assertEqual(
            len(
                (nx.ancestors(g, "base") | {"base"})
                | (nx.ancestors(g, "lib") | {"lib"})
            ),
            4,
        )

    def test_random_oracle(self):
        g = nx.DiGraph([(0, 1), (1, 2), (3, 2)])
        n = len(g)
        for k in (1, 2):
            actual = sum(
                len(set().union(*(nx.ancestors(g, v) | {v} for v in s))) / n
                for s in itertools.combinations(g, k)
            ) / math.comb(n, k)
            expected = (
                sum(
                    1
                    - (
                        math.comb(n - len(nx.descendants(g, u)) - 1, k)
                        if n - len(nx.descendants(g, u)) - 1 >= k
                        else 0
                    )
                    / math.comb(n, k)
                    for u in g
                )
                / n
            )
            self.assertAlmostEqual(actual, expected)

    def test_adapter_and_privacy(self):
        g, a = load(P / "sanitized_graph.json")
        self.assertEqual(len(g), 1059)
        self.assertEqual(g.number_of_edges(), 2371)
        self.assertEqual(sum(d["in_core"] for _, d in g.nodes(data=True)), 1000)
        for _, d in g.nodes(data=True):
            self.assertFalse(
                set(d)
                & {"author", "maintainer", "gh_owner", "owner_entity", "owner_key"}
            )
            self.assertTrue(all(x.startswith("account_") for x in d["accounts"]))

    def test_conditional_filter(self):
        g, _ = load(P / "sanitized_graph.json")
        h = g.copy()
        h.remove_edges_from(
            [(u, v) for u, v, d in h.edges(data=True) if d["conditional"]]
        )
        self.assertLess(h.number_of_edges(), g.number_of_edges())
        self.assertTrue(all(not d["conditional"] for _, _, d in h.edges(data=True)))

    def test_results_bounds_and_trials(self):
        r = json.loads((P / "results.json").read_text())
        self.assertEqual(len(r["rq3"]), 8)
        for a in r["rq3"].values():
            self.assertEqual(len(a["alignment_null"]["null_max"]), 200)
            for row in a["curves"]:
                self.assertEqual(len(row["random_replicates"]), 200)
                self.assertTrue(0 <= row["targeted"] <= 1)
                self.assertTrue(all(0 <= v <= 1 for v in row["random_replicates"]))

    def test_bijection_preserves_overlap(self):
        p = {"a": {0, 1}, "b": {1, 2}}
        mapping = {0: 2, 1: 0, 2: 1}
        q = {a: {mapping[v] for v in s} for a, s in p.items()}
        self.assertEqual([len(s) for s in p.values()], [len(s) for s in q.values()])
        self.assertEqual(len(p["a"] & p["b"]), len(q["a"] & q["b"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
