"""Known-label sensitivity, deterministic export verification, provenance."""

import hashlib
import json

# Reuse the original seeded generator and numerical import order.
from explore import BASE, B, load, np, rng, save


def main():
    """Repeat the fixed-graph owner-label null on known and mapped core subsets.

    Each induced graph is held fixed while labels are shuffled 500 times. The
    one-sided plus-one p-value tests excess within-type edges, not causality.
    Unknown-label exclusion and mapped-only filtering answer different sensitivity
    questions. RNG order is shared across subsets and intentionally unchanged."""
    graph, _ = load(BASE / "sanitized_graph.json")
    subset_results = {}
    for subset in ("known", "mapped"):
        subset_packages = sorted(
            (
                package
                for (package, attributes) in graph.nodes(data=True)
                if attributes["in_core"]
                and (
                    not attributes["owner_type"].startswith("unknown")
                    if subset == "known"
                    else attributes.get("owner_mapped")
                )
            )
        )
        filtered_graph = graph.subgraph(subset_packages)
        labels = np.array(
            [graph.nodes[package]["owner_type"] for package in subset_packages]
        )
        package_index = {package: i for (i, package) in enumerate(subset_packages)}
        edges = [
            (package_index[package], package_index[dependency])
            for (package, dependency) in filtered_graph.edges()
        ]
        stat = lambda l: sum(
            (l[package] == l[dependency] for (package, dependency) in edges)
        )
        observed = stat(labels)
        draw = [stat(rng.permutation(labels)) for _ in range(B)]
        subset_results[subset] = {
            "nodes": len(subset_packages),
            "edges": len(edges),
            "within_type": int(observed),
            "null_mean": float(np.mean(draw)),
            "excess": float(observed - np.mean(draw)),
            "p_upper": float((1 + sum((x >= observed for x in draw))) / (B + 1)),
            "draws": draw,
        }
    save("mixing_sensitivity.json", subset_results)
    provenance = {
        "input_sha256": hashlib.sha256(
            (BASE / "sanitized_graph.json").read_bytes()
        ).hexdigest(),
        "policy": "Public pseudonymous snapshot; identity-only validation unavailable.",
    }
    save("provenance.json", provenance)
    print(
        json.dumps(
            {
                k: {unit: b for (unit, b) in dependency.items() if unit != "draws"}
                for (k, dependency) in subset_results.items()
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
