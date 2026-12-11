"""Bounded public-snapshot exploration; run from any cwd. No network or parent writes."""

import os

for k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ[k] = "1"
import sys, json, csv, hashlib, time, resource, collections
from pathlib import Path

P = Path(__file__).resolve().parent
BASE = P.parent
sys.path.insert(0, str(BASE))
import networkx as nx
import numpy as np
from scipy.stats import spearmanr, rankdata
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from adapter import load

B = 500
SEED = 20261201
rng = np.random.default_rng(SEED)


def save(name, x):
    """Write a finite JSON export in the deep-exploration directory."""
    (P / name).write_text(json.dumps(x, indent=2, allow_nan=False) + "\n")


def csvout(name, rows):
    """Write rows with the existing field order and newline convention."""
    with (P / name).open("w") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def masks(graph, core):
    """Encode exposed core packages as integer bitsets.

    Edges point dependent to dependency, so ancestors, plus the failed package
    itself, are the exposed packages. A fixed sorted core index makes bitsets
    compatible across variants and avoids counting overlapping impacts twice."""
    package_index = {package: i for (i, package) in enumerate(sorted(core))}
    return {
        package: sum(
            (
                1 << package_index[dependency]
                for dependency in (nx.ancestors(graph, package) | {package}) & core
            )
        )
        for package in graph
    }


def union(masks_to_combine):
    """Combine exposure bitsets with bitwise OR, counting overlaps only once."""
    dependency = 0
    for x in masks_to_combine:
        dependency |= x
    return dependency


def greedy(impact_masks, k):
    """Select up to k failures by largest remaining marginal exposure.

    Recompute marginal gains after each choice; break ties by unit identifier.
    This differs from static ranking of individual impact and is not a claim of
    global optimality. Returned triples contain unit, new exposure, total exposure."""
    remaining = set(impact_masks)
    covered = 0
    selected_steps = []
    for _ in range(min(k, len(remaining))):
        unit = min(
            remaining,
            key=lambda unit: (-(impact_masks[unit] & ~covered).bit_count(), unit),
        )
        remaining.remove(unit)
        gain = (impact_masks[unit] & ~covered).bit_count()
        covered |= impact_masks[unit]
        selected_steps.append((unit, gain, covered.bit_count()))
    return selected_steps


def corr(x, y):
    """Return Spearman correlation, using the original zero fallback if undefined."""
    dependency = float(spearmanr(x, y).statistic)
    return dependency if np.isfinite(dependency) else 0.0


def main():
    """Run bounded attack, label-mixing, residual-association and ablation analyses.

    Budgets count affiliation units; package-matched baselines instead match the
    number of distinct failed packages. The label null preserves graph topology
    and category counts, not category-degree association. Partial-rank residual
    permutations are exploratory diagnostics, not causal tests. Conditional edge
    ablations are recomputed separately and their effects are not additive.
    Historical identity audits are not reproducible from the public pseudonyms."""
    start = time.monotonic()
    snapshot_path = BASE / "sanitized_graph.json"
    graph, _ = load(snapshot_path)
    core = {
        package
        for (package, attributes) in graph.nodes(data=True)
        if attributes["in_core"]
    }
    nodes = sorted(core)
    un = graph.copy()
    un.remove_edges_from(
        [
            (package, dependency)
            for (package, dependency, attributes) in graph.edges(data=True)
            if attributes["conditional"]
        ]
    )
    variants = {"all": graph, "unconditional": un}
    exposure_masks = {
        k: masks(filtered_graph, core) for (k, filtered_graph) in variants.items()
    }
    result = {
        "seed": SEED,
        "permutations": B,
        "input_sha256": hashlib.sha256(snapshot_path.read_bytes()).hexdigest(),
        "core": len(core),
        "nodes": len(graph),
        "edges": graph.number_of_edges(),
        "attacks": {},
        "mixing": {},
        "associations": {},
    }
    attacks = []
    steps = []
    nullrows = []
    for variant, filtered_graph in variants.items():
        package_masks = exposure_masks[variant]
        for kind in ("accounts", "orgs"):
            portfolios = collections.defaultdict(set)
            for package, attributes in graph.nodes(data=True):
                for unit in attributes[kind]:
                    portfolios[unit].add(package)
            impacts = {
                unit: union((package_masks[package] for package in portfolio))
                for (unit, portfolio) in portfolios.items()
            }
            static = sorted(
                impacts, key=lambda unit: (-impacts[unit].bit_count(), unit)
            )
            greedy_selection = greedy(impacts, 20)
            for i, (unit, gain, total) in enumerate(greedy_selection, 1):
                steps.append(
                    dict(
                        variant=variant,
                        kind=kind,
                        k=i,
                        unit=unit,
                        marginal=gain,
                        exposed=total,
                        packages="|".join(sorted(portfolios[unit])),
                    )
                )
            ids = sorted(portfolios)
            unit_permutations = [rng.permutation(ids).tolist() for _ in range(B)]
            for k in (1, 5, 10, 20):
                for method, selected in [
                    ("static", static[:k]),
                    ("greedy", [unit for (unit, _, _) in greedy_selection[:k]]),
                ]:
                    seeds = set().union(*(portfolios[unit] for unit in selected))
                    observed = union((impacts[unit] for unit in selected)).bit_count()
                    random_units = [
                        union((impacts[unit] for unit in p[:k])).bit_count()
                        for p in unit_permutations
                    ]
                    matched = [
                        union(
                            (
                                package_masks[package]
                                for package in rng.choice(
                                    sorted(graph), len(seeds), replace=False
                                )
                            )
                        ).bit_count()
                        for _ in range(B)
                    ]
                    package_greedy_exposure = greedy(package_masks, len(seeds))[-1][2]
                    row = dict(
                        variant=variant,
                        kind=kind,
                        k=k,
                        method=method,
                        packages=len(seeds),
                        exposed=observed,
                        random_unit_mean=float(np.mean(random_units)),
                        package_matched_mean=float(np.mean(matched)),
                        package_matched_q025=float(np.quantile(matched, 0.025)),
                        package_matched_q975=float(np.quantile(matched, 0.975)),
                        greedy_package_exposed=package_greedy_exposure,
                    )
                    attacks.append(row)
                    for b, (x, y) in enumerate(zip(random_units, matched)):
                        nullrows.append(
                            dict(
                                variant=variant,
                                kind=kind,
                                k=k,
                                method=method,
                                replicate=b,
                                random_units=x,
                                matched_packages=y,
                            )
                        )
            result["attacks"][variant + "_" + kind] = [
                r for r in attacks if r["variant"] == variant and r["kind"] == kind
            ]
    csvout("attacks.csv", attacks)
    csvout("greedy_steps.csv", steps)
    csvout("attack_draws.csv", nullrows)
    labels = np.array([graph.nodes[package]["owner_type"] for package in nodes])
    categories = sorted(set(labels))
    index = {c: i for (i, c) in enumerate(categories)}
    edges = [
        (nodes.index(package), nodes.index(dependency))
        for (package, dependency) in graph.edges()
        if package in core and dependency in core
    ]
    edge_indices = np.array(edges)

    def matrix(l):
        """Count directed core edges for each source/target owner-category pair."""
        z = np.zeros((len(categories), len(categories)), int)
        for package, dependency in edge_indices:
            z[index[l[package]], index[l[dependency]]] += 1
        return z

    observed = matrix(labels)
    null = np.array([matrix(rng.permutation(labels)) for _ in range(B)])
    mix = []
    for i, unit in enumerate(categories):
        for j, b in enumerate(categories):
            possible_pairs = int(
                sum(labels == unit) * sum(labels == b)
                - (sum(labels == unit) if unit == b else 0)
            )
            n = null[:, i, j]
            null_mean = float(n.mean())
            null_standard_deviation = float(n.std(ddof=1))
            mix.append(
                dict(
                    source=unit,
                    target=b,
                    edges=int(observed[i, j]),
                    possible_pairs=possible_pairs,
                    density=(
                        float(observed[i, j] / possible_pairs) if possible_pairs else 0
                    ),
                    null_mean=null_mean,
                    observed_expected=(
                        float(observed[i, j] / null_mean) if null_mean else 0
                    ),
                    z=(
                        float((observed[i, j] - null_mean) / null_standard_deviation)
                        if null_standard_deviation
                        else 0
                    ),
                    p_two_sided=float(
                        (1 + sum(abs(n - null_mean) >= abs(observed[i, j] - null_mean)))
                        / (B + 1)
                    ),
                )
            )
    csvout("ownership_mixing.csv", mix)
    save(
        "mixing_null.json",
        {
            "categories": categories,
            "observed": observed.tolist(),
            "draws": null.tolist(),
        },
    )
    observed_diagonal = int(np.trace(observed))
    null_diagonal = np.trace(null, axis1=1, axis2=2)
    result["mixing"] = {
        "core_edges": len(edges),
        "within_type_edges": observed_diagonal,
        "null_mean": float(null_diagonal.mean()),
        "excess_edges": float(observed_diagonal - null_diagonal.mean()),
        "p_upper": float((1 + sum(null_diagonal >= observed_diagonal)) / (B + 1)),
        "null": "Fixed graph, shuffled owner labels; group counts preserved, category-degree association not preserved. Unknown categories retained.",
    }
    associations = []
    for variant, package_masks in exposure_masks.items():
        for subset, subset_packages in [
            ("core", nodes),
            (
                "positive_accounts",
                [package for package in nodes if graph.nodes[package]["accounts"]],
            ),
            (
                "mapped",
                [
                    package
                    for package in nodes
                    if graph.nodes[package].get("owner_mapped")
                ],
            ),
        ]:
            x = np.array(
                [len(graph.nodes[package]["accounts"]) for package in subset_packages]
            )
            downloads = np.log1p(
                [
                    graph.nodes[package].get("downloads", 0)
                    for package in subset_packages
                ]
            )
            reach = np.array(
                [package_masks[package].bit_count() - 1 for package in subset_packages]
            )
            for outcome, y, nuisance in [
                ("reach", reach, downloads),
                ("downloads", downloads, reach),
            ]:
                X = np.column_stack(
                    [
                        np.ones(len(subset_packages)),
                        rankdata(nuisance),
                        rankdata(
                            [graph.in_degree(package) for package in subset_packages]
                        ),
                        rankdata(
                            [graph.out_degree(package) for package in subset_packages]
                        ),
                    ]
                )
                residual = lambda z: rankdata(z) - np.einsum(
                    "ij,j->i", X, np.linalg.lstsq(X, rankdata(z), rcond=None)[0]
                )
                account_residuals = residual(x)
                outcome_residuals = residual(y)
                r = float(np.corrcoef(account_residuals, outcome_residuals)[0, 1])
                draw = [
                    float(
                        np.corrcoef(
                            account_residuals, rng.permutation(outcome_residuals)
                        )[0, 1]
                    )
                    for _ in range(B)
                ]
                associations.append(
                    dict(
                        variant=variant,
                        subset=subset,
                        outcome=outcome,
                        n=len(subset_packages),
                        spearman=corr(x, y),
                        partial_rank=r,
                        p_two_sided=float(
                            (
                                1
                                + sum(
                                    (abs(dependency) >= abs(r) for dependency in draw)
                                )
                            )
                            / (B + 1)
                        ),
                    )
                )
                result["associations"][variant + "_" + subset + "_" + outcome] = {
                    "draws": draw,
                    **associations[-1],
                }
    csvout("maintainer_associations.csv", associations)
    bottlenecks = []
    for package in graph:
        da = exposure_masks["all"][package].bit_count()
        du = exposure_masks["unconditional"][package].bit_count()
        bottlenecks.append(
            dict(
                package=package,
                in_core=package in core,
                all_exposure=da,
                unconditional_exposure=du,
                conditional_delta=da - du,
                in_degree=graph.in_degree(package),
                accounts=len(graph.nodes[package]["accounts"]),
                owner_type=graph.nodes[package]["owner_type"],
                owner_source=graph.nodes[package].get("owner_source"),
                deps_missing=graph.nodes[package].get("deps_missing", False),
            )
        )
    bottlenecks.sort(key=lambda r: (-r["all_exposure"], r["package"]))
    csvout("package_bottlenecks.csv", bottlenecks)
    targets = [
        r["package"]
        for r in sorted(
            bottlenecks, key=lambda r: (-r["conditional_delta"], r["package"])
        )[:10]
    ]
    ablations = []
    for package, dependency, attributes in graph.edges(data=True):
        if not attributes["conditional"]:
            continue
        filtered_graph = graph.copy()
        filtered_graph.remove_edge(package, dependency)
        for target in targets:
            after = len((nx.ancestors(filtered_graph, target) | {target}) & core)
            delta = exposure_masks["all"][target].bit_count() - after
            if delta:
                ablations.append(
                    dict(
                        source=package,
                        target=dependency,
                        affected_package=target,
                        lost_core_exposure=delta,
                        specifier=attributes["specifier"],
                        marker_available=False,
                    )
                )
    csvout("conditional_edge_attribution.csv", ablations)
    result["audit"] = {
        "status": "Identity-only checks are not reproducible from pseudonyms. See historical_identity_audit.json for saved aggregate evidence; not recomputed."
    }
    result["top_bottlenecks"] = bottlenecks[:15]
    result["top_conditional_deltas"] = sorted(
        bottlenecks, key=lambda r: (-r["conditional_delta"], r["package"])
    )[:15]
    result["execution"] = {
        "seconds": time.monotonic() - start,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "workers": 1,
        "python": sys.version,
        "networkx": nx.__version__,
    }
    assert result["execution"]["peak_rss_bytes"] < 1000000000
    save("results.json", result)
    figure, axes = plt.subplots(1, 3, figsize=(14, 4))
    for kind in ("accounts", "orgs"):
        for method in ("static", "greedy"):
            subset_results = [
                r
                for r in attacks
                if r["variant"] == "all"
                and r["kind"] == kind
                and (r["method"] == method)
            ]
            axes[0].plot(
                [r["k"] for r in subset_results],
                [r["exposed"] / len(core) for r in subset_results],
                label=kind + " " + method,
            )
    axes[0].legend(fontsize=7)
    axes[0].set(xlabel="Affiliation-unit budget", ylabel="Core structural exposure")
    im = axes[1].imshow(
        np.array([r["observed_expected"] for r in mix]).reshape(
            len(categories), len(categories)
        ),
        vmin=0,
        vmax=3,
        cmap="coolwarm",
    )
    axes[1].set_xticks(range(len(categories)), categories, rotation=90, fontsize=7)
    axes[1].set_yticks(range(len(categories)), categories, fontsize=7)
    axes[1].set_title("Owner mixing observed / label-null mean")
    figure.colorbar(im, ax=axes[1])
    subset_results = result["top_conditional_deltas"][:10]
    axes[2].barh(
        [r["package"] for r in subset_results][::-1],
        [r["conditional_delta"] for r in subset_results][::-1],
    )
    axes[2].set_xlabel("Core exposure lost excluding conditional edges")
    figure.tight_layout()
    figure.savefig(P / "exploration.png", dpi=180)
    plt.close(figure)
    print(
        json.dumps(
            {
                "execution": result["execution"],
                "mixing": result["mixing"],
                "attacks": result["attacks"],
                "associations": associations,
                "top": bottlenecks[:5],
                "conditional": result["top_conditional_deltas"][:5],
                "audit": result["audit"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
