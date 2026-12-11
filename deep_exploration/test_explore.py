import unittest, json
import networkx as nx
from explore import masks, greedy, union, P


class Tests(unittest.TestCase):
    def test_direction(self):
        g = nx.DiGraph([("a", "b"), ("b", "c")])
        m = masks(g, set(g))
        self.assertEqual(m["c"].bit_count(), 3)
        self.assertEqual(m["a"].bit_count(), 1)

    def test_union_cycle(self):
        g = nx.DiGraph([("a", "b"), ("b", "a"), ("c", "a")])
        m = masks(g, set(g))
        self.assertEqual(union([m["a"], m["b"]]).bit_count(), 3)

    def test_exact_marginal(self):
        p = {"a": 15, "b": 7, "c": 48}
        r = greedy(p, 3)
        self.assertEqual([x[0] for x in r], ["a", "c", "b"])
        self.assertEqual([x[1] for x in r], [4, 2, 0])

    def test_core_fixed(self):
        g = nx.DiGraph([("a", "closure")])
        self.assertEqual(masks(g, {"a"})["closure"].bit_count(), 1)

    def test_executed(self):
        r = json.loads((P / "results.json").read_text())
        self.assertEqual(r["permutations"], 500)
        self.assertLess(r["execution"]["peak_rss_bytes"], 10**9)
        for rows in r["attacks"].values():
            for row in rows:
                self.assertGreaterEqual(row["greedy_package_exposed"], row["exposed"])

    def test_mixing_draws(self):
        r = json.loads((P / "mixing_null.json").read_text())
        self.assertEqual(len(r["draws"]), 500)
        self.assertTrue(all(sum(map(sum, x)) == 2181 for x in r["draws"]))


if __name__ == "__main__":
    unittest.main()
