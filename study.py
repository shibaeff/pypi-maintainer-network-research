"""Offline analysis of the public pseudonymous PyPI dependency snapshot.

Run this file beside adapter.py and sanitized_graph.json. Dependency direction,
Monte Carlo draw order, numerical expressions, and output field names deliberately
match the original research implementation. No identity-bearing input is needed.
"""

import os

for k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ[k] = "1"
import collections
import csv
import hashlib
import json
import resource
import sys
import time
from pathlib import Path
import networkx as nx
import numpy as np
from scipy.stats import spearmanr, rankdata
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from adapter import load

OUTPUT_DIRECTORY = Path(__file__).parent
RANDOM_SEED = 20261130
PERMUTATION_COUNT = 200
random_generator = np.random.default_rng(RANDOM_SEED)


def write_json(filename, payload):
    """Write a finite JSON payload beside the public input snapshot."""
    (OUTPUT_DIRECTORY / filename).write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n"
    )


def write_csv(filename, rows):
    """Write records in their existing order, preserving the published CSV schema."""
    with (OUTPUT_DIRECTORY / filename).open("w") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize_distribution(values):
    """Describe a nonempty numeric distribution without changing its observation order."""
    values = np.asarray(values, float)
    return {
        "n": len(values),
        "mean": float(values.mean()),
        "median": float(np.median(values)),
        "max": float(values.max()),
        "q95": float(np.quantile(values, 0.95)),
    }


def compute_centralities(graph):
    """Compute directed package metrics and SCC-condensation dependency depth.

    Edges point from a dependent to its dependency. Ancestors therefore count
    packages structurally exposed to failure of the current package, not its
    outgoing dependencies. Collapse strongly connected components before measuring
    longest dependency depth so cycles cannot create an infinite depth."""
    pagerank = nx.pagerank(graph, tol=1e-12, max_iter=1000)
    betweenness = nx.betweenness_centrality(graph, normalized=True)
    component_graph = nx.condensation(graph)
    component_depth = {}
    for component in reversed(list(nx.topological_sort(component_graph))):
        component_depth[component] = max(
            [
                component_depth[successor] + 1
                for successor in component_graph.successors(component)
            ]
            or [0]
        )
    return {
        package: {
            "in_degree": graph.in_degree(package),
            "out_degree": graph.out_degree(package),
            "reverse_reach": len(nx.ancestors(graph, package)),
            "pagerank": pagerank[package],
            "betweenness": betweenness[package],
            "dependency_depth": component_depth[
                component_graph.graph["mapping"][package]
            ],
        }
        for package in graph
    }


def test_owner_label_association(outcomes, owner_labels, nuisance_design):
    """Test exploratory owner-category association after nuisance adjustment.

    Rank outcomes, regress on the supplied design (including its intercept), and
    compare residual between-category variation with shuffled owner labels. The
    residual denominator is guarded against a zero sum of squares. This is a
    diagnostic association, not a causal model: residuals need not be exchangeable.
    Use the original one-sided plus-one Monte Carlo p-value and draw order."""
    ranked_outcomes = rankdata(outcomes)
    # Fit the original rank-outcome nuisance model, retaining the exact solver.
    nuisance_coefficients = np.linalg.lstsq(
        nuisance_design, ranked_outcomes, rcond=None
    )[0]
    fitted_ranks = np.einsum("ij,j->i", nuisance_design, nuisance_coefficients)
    residuals = ranked_outcomes - fitted_ranks
    owner_categories = sorted(set(owner_labels))

    def between_group_fraction(permuted_labels):
        """Fraction of residual variation associated with the proposed groups."""
        group_contributions = []
        for category in owner_categories:
            category_mask = permuted_labels == category
            category_count = sum(category_mask)
            category_mean_residual = np.mean(residuals[category_mask])
            group_contributions.append(category_count * category_mean_residual**2)
        between_group_variation = sum(group_contributions)
        total_residual_variation = float(np.einsum("i,i->", residuals, residuals))
        return float(between_group_variation / max(total_residual_variation, 1e-20))

    observed_statistic = between_group_fraction(owner_labels)
    null_statistics = [
        between_group_fraction(random_generator.permutation(owner_labels))
        for _ in range(PERMUTATION_COUNT)
    ]
    return {
        "statistic_residual_between_fraction": observed_statistic,
        "p_plus_one": (
            1
            + sum(
                (
                    null_statistic >= observed_statistic
                    for null_statistic in null_statistics
                )
            )
        )
        / (PERMUTATION_COUNT + 1),
        "null": null_statistics,
        "n": len(outcomes),
        "categories": {
            category: int(sum(owner_labels == category))
            for category in owner_categories
        },
        "warning": (
            "Exploratory label permutation; nuisance-adjusted residuals need not be "
            "exchangeable; no causal inference."
        ),
    }


def collect_affiliation_portfolios(graph, kind):
    """Invert package affiliation lists into affiliation-unit package portfolios."""
    portfolios = collections.defaultdict(set)
    for package, attributes in graph.nodes(data=True):
        for affiliation_id in attributes[kind]:
            portfolios[affiliation_id].add(package)
    return dict(portfolios)


def union_package_sets(items):
    """Combine overlapping package sets without double counting packages."""
    combined_packages = set()
    for package_set in items:
        combined_packages.update(package_set)
    return combined_packages


def analyze_failure_exposure(graph, portfolios, core_packages, kind):
    """Compare targeted unit failures with three distinct random baselines.

    A budget counts affiliation units, not packages. Static targeting ranks units
    by individual core exposure and breaks ties lexicographically; overlapping
    impacts are counted once. Random-unit budgets reuse each permutation across
    budgets. Package-matched draws remove the same number of distinct seed
    packages as that targeted budget (not the same number of units).

    The alignment null applies one package-identity bijection to all portfolios.
    It preserves sizes and overlaps, but not each labeled package's degree.
    All simulations share the seeded generator; loop and draw order are part of
    the reproducibility contract. The kind argument is retained for compatibility."""
    affected_core_packages = {
        package: (nx.ancestors(graph, package) | {package}) & core_packages
        for package in graph
    }
    unit_impacts = {
        unit: union_package_sets(
            (affected_core_packages[package] for package in portfolio_packages)
        )
        for unit, portfolio_packages in portfolios.items()
    }
    unit_ids = sorted(portfolios)
    targeted_order = sorted(unit_ids, key=lambda unit: (-len(unit_impacts[unit]), unit))
    budgets = [budget for budget in (1, 5, 10, 20) if budget <= len(unit_ids)]
    random_unit_draws = {budget: [] for budget in budgets}
    random_seed_counts = {budget: [] for budget in budgets}
    for _ in range(PERMUTATION_COUNT):
        permuted_units = random_generator.permutation(unit_ids).tolist()
        for budget in budgets:
            random_unit_draws[budget].append(
                len(
                    union_package_sets(
                        (unit_impacts[unit] for unit in permuted_units[:budget])
                    )
                )
                / len(core_packages)
            )
            random_seed_counts[budget].append(
                len(
                    union_package_sets(
                        (portfolios[unit] for unit in permuted_units[:budget])
                    )
                )
            )
    # Each targeted unit budget has its own distinct-package matched baseline.
    rows = []
    for budget in budgets:
        selected = targeted_order[:budget]
        matched_package_count = len(
            union_package_sets((portfolios[unit] for unit in selected))
        )
        matched_package_draws = [
            len(
                union_package_sets(
                    (
                        affected_core_packages[package]
                        for package in random_generator.choice(
                            sorted(graph), matched_package_count, replace=False
                        )
                    )
                )
            )
            / len(core_packages)
            for _ in range(PERMUTATION_COUNT)
        ]
        rows.append(
            {
                "k": budget,
                "targeted": len(
                    union_package_sets((unit_impacts[unit] for unit in selected))
                )
                / len(core_packages),
                "targeted_seed_packages": len(
                    union_package_sets((portfolios[unit] for unit in selected))
                ),
                "random_mean": float(np.mean(random_unit_draws[budget])),
                "random_removal_q025_q975": np.quantile(
                    random_unit_draws[budget], [0.025, 0.975]
                ).tolist(),
                "random_seed_packages_mean": float(np.mean(random_seed_counts[budget])),
                "random_replicates": random_unit_draws[budget],
                "package_count_matched_random_mean": float(
                    np.mean(matched_package_draws)
                ),
                "package_count_matched_random_replicates": matched_package_draws,
            }
        )
    sorted_packages = sorted(graph)
    original_package_index = {
        package: package_index for package_index, package in enumerate(sorted_packages)
    }
    # Relabel all portfolios together: preserve overlap, randomize graph alignment.
    null_maxima = []
    null_mean_exposures = []
    for _ in range(PERMUTATION_COUNT):
        permuted_units = random_generator.permutation(sorted_packages).tolist()
        unit_exposures = []
        for unit in unit_ids:
            unit_exposures.append(
                len(
                    union_package_sets(
                        (
                            affected_core_packages[
                                permuted_units[original_package_index[package]]
                            ]
                            for package in portfolios[unit]
                        )
                    )
                )
            )
        null_maxima.append(max(unit_exposures) / len(core_packages))
        null_mean_exposures.append(float(np.mean(unit_exposures)) / len(core_packages))
    observed_maximum = max(map(len, unit_impacts.values())) / len(core_packages)
    unit_distribution = [
        {
            "unit": unit,
            "portfolio_packages": len(portfolios[unit]),
            "core_exposed": len(unit_impacts[unit]),
        }
        for unit in unit_ids
    ]
    return {
        "units": len(unit_ids),
        "coverage_packages": len(union_package_sets(portfolios.values())),
        "portfolio": summarize_distribution(
            [len(portfolio) for portfolio in portfolios.values()]
        ),
        "exposure": summarize_distribution(
            [len(impact) for impact in unit_impacts.values()]
        ),
        "curves": rows,
        "alignment_null": {
            "observed_max_exposure": observed_maximum,
            "null_max": null_maxima,
            "p_plus_one": (
                1
                + sum(
                    (null_maximum >= observed_maximum for null_maximum in null_maxima)
                )
            )
            / (PERMUTATION_COUNT + 1),
            "null_mean_exposure": null_mean_exposures,
            "definition": (
                "Uniform permutation of package identities in all portfolios "
                "simultaneously. Preserves unit sizes and all overlap structure, package "
                "degree multiset (not labeled degrees). Tests affiliation alignment to "
                "dependency graph; not equilibrium rewiring."
            ),
        },
        "distribution": unit_distribution,
    }


def main():
    """Run the three research questions on four directed-graph variants.

    RQ1 describes centralities and exploratory residual associations; RQ2 describes
    affiliation incidences (not verified ownership); RQ3 measures structural core
    exposure, not predicted outages. Conditional-edge removal is a sensitivity
    analysis, not a resolution of environment markers. Outputs retain their
    historical schemas for report and test compatibility."""
    start_time = time.monotonic()
    snapshot_path = OUTPUT_DIRECTORY / "sanitized_graph.json"
    graph, audit = load(snapshot_path)
    core_packages = {
        package
        for package, attributes in graph.nodes(data=True)
        if attributes.get("in_core")
    }
    assert len(core_packages) == 1000
    assert graph.has_edge("requests", "urllib3") and (
        not graph.has_edge("urllib3", "requests")
    )
    rank_download_pairs = sorted(
        (
            (attributes["seed_rank"], attributes.get("downloads", 0))
            for _, attributes in graph.nodes(data=True)
            if attributes.get("in_core")
        )
    )
    audit.update(
        nodes=len(graph),
        edges=graph.number_of_edges(),
        core=len(core_packages),
        closure=len(graph) - len(core_packages),
        conditional_edges=sum(
            (attributes["conditional"] for _, _, attributes in graph.edges(data=True))
        ),
        owner_types=dict(
            collections.Counter(
                (
                    attributes.get("owner_type")
                    for _, attributes in graph.nodes(data=True)
                )
            )
        ),
        mapped=sum(
            (
                attributes.get("owner_mapped", False)
                for _, attributes in graph.nodes(data=True)
            )
        ),
        account_coverage=sum(
            (bool(attributes["accounts"]) for _, attributes in graph.nodes(data=True))
        ),
        ownerkey_coverage=sum(
            (bool(attributes["owner_id"]) for _, attributes in graph.nodes(data=True))
        ),
        missing_deps=sum(
            (
                attributes.get("deps_missing", False)
                for _, attributes in graph.nodes(data=True)
            )
        ),
        snapshot_dates=sorted(
            set(
                (
                    attributes.get("snapshot_date")
                    for _, attributes in graph.nodes(data=True)
                )
            )
        ),
        seed_rank_minmax=[
            min(
                (exposure_result for exposure_result, attributes in rank_download_pairs)
            ),
            max(
                (exposure_result for exposure_result, attributes in rank_download_pairs)
            ),
        ],
        downloads_nonincreasing_by_seed_rank=all(
            (
                unit[1] >= next_rank_download[1]
                for unit, next_rank_download in zip(
                    rank_download_pairs, rank_download_pairs[1:]
                )
            )
        ),
        self_loops=nx.number_of_selfloops(graph),
        scc_max=max(map(len, nx.strongly_connected_components(graph))),
    )
    variants = {
        "closure_all": graph,
        "core_all": graph.subgraph(core_packages).copy(),
        "closure_unconditional": nx.DiGraph(graph),
        "core_unconditional": graph.subgraph(core_packages).copy(),
    }
    for variant_name, variant_graph in variants.items():
        if "unconditional" in variant_name:
            variant_graph.remove_edges_from(
                [
                    (package, dependency)
                    for package, dependency, attributes in variant_graph.edges(
                        data=True
                    )
                    if attributes["conditional"]
                ]
            )
    result = {
        "input_sha256": hashlib.sha256(snapshot_path.read_bytes()).hexdigest(),
        "seed": RANDOM_SEED,
        "permutations": PERMUTATION_COUNT,
        "audit": audit,
        "variants": {},
        "rq1": {},
        "rq2": {},
        "rq3": {},
    }
    metrics = {
        variant_name: compute_centralities(variant_graph)
        for variant_name, variant_graph in variants.items()
    }
    centrality_rows = []
    for variant_name, package_metrics in metrics.items():
        variant_graph = variants[variant_name]
        result["variants"][variant_name] = {
            "nodes": len(variant_graph),
            "edges": variant_graph.number_of_edges(),
            "core_metric_means": {
                metric_name: float(
                    np.mean(
                        [
                            package_metrics[package][metric_name]
                            for package in core_packages
                        ]
                    )
                )
                for metric_name in next(iter(package_metrics.values()))
            },
        }
        for package in sorted(package_metrics):
            centrality_rows.append(
                {
                    "variant": variant_name,
                    "package": package,
                    "in_core": package in core_packages,
                    **package_metrics[package],
                }
            )
    write_csv("centralities.csv", centrality_rows)
    sorted_core_packages = sorted(core_packages)
    package_metrics = metrics["closure_all"]
    owner_labels = np.array(
        [
            graph.nodes[package].get("owner_type", "unknown")
            for package in sorted_core_packages
        ]
    )
    # Intercept, log downloads, log degrees, and SCC-based dependency depth.
    nuisance_design = np.array(
        [
            [
                1,
                np.log1p(graph.nodes[package].get("downloads", 0)),
                np.log1p(package_metrics[package]["in_degree"]),
                np.log1p(package_metrics[package]["out_degree"]),
                package_metrics[package]["dependency_depth"],
            ]
            for package in sorted_core_packages
        ]
    )
    for scope, subset_mask in [
        ("all", np.ones(len(sorted_core_packages), bool)),
        (
            "known",
            np.array([not value.startswith("unknown") for value in owner_labels]),
        ),
        (
            "mapped_only",
            np.array(
                [
                    bool(graph.nodes[package].get("owner_mapped"))
                    for package in sorted_core_packages
                ]
            ),
        ),
    ]:
        result["rq1"][scope] = {}
        for metric in ("reverse_reach", "pagerank", "betweenness"):
            result["rq1"][scope][metric] = test_owner_label_association(
                np.array(
                    [
                        package_metrics[package][metric]
                        for package in sorted_core_packages
                    ]
                )[subset_mask],
                owner_labels[subset_mask],
                nuisance_design[subset_mask],
            )
    result["rq1"]["group_descriptives"] = {
        category: {
            metric: summarize_distribution(
                [
                    package_metrics[package][metric]
                    for package in sorted_core_packages
                    if graph.nodes[package].get("owner_type") == category
                ]
            )
            for metric in ("in_degree", "reverse_reach", "pagerank", "betweenness")
        }
        for category in sorted(set(owner_labels))
    }
    result["rq1"]["sensitivity_spearman"] = {
        variant_name: {
            metric: float(
                spearmanr(
                    [
                        package_metrics[package][metric]
                        for package in sorted_core_packages
                    ],
                    [
                        alternative_metrics[package][metric]
                        for package in sorted_core_packages
                    ],
                ).statistic
            )
            for metric in ("reverse_reach", "pagerank", "betweenness")
        }
        for variant_name, alternative_metrics in metrics.items()
        if variant_name != "closure_all"
    }
    affiliations = []
    for kind in ("accounts", "orgs"):
        portfolios = collect_affiliation_portfolios(graph, kind)
        incidence_shares = np.array(
            [len(portfolio) for portfolio in portfolios.values()], float
        )
        incidence_shares /= incidence_shares.sum()
        result["rq2"][kind] = {
            "incidence_hhi": float(sum(incidence_shares**2)),
            "top10_incidence_share": float(
                sum(sorted(incidence_shares, reverse=True)[:10])
            ),
            "core_per_package_counts": summarize_distribution(
                [len(graph.nodes[package][kind]) for package in core_packages]
            ),
            "zero_core": sum(
                (not graph.nodes[package][kind] for package in core_packages)
            ),
            "meaning": (
                "Metadata affiliations, not verified control. HHI denominator is "
                "affiliation incidences, not exclusive package ownership."
            ),
        }
        for unit, affiliated_packages in portfolios.items():
            for package in sorted(affiliated_packages):
                affiliations.append(
                    {
                        "package": package,
                        "unit": unit,
                        "kind": kind,
                        "role": (
                            graph.nodes[package]["roles"].get(unit, "unrecorded")
                            if kind == "accounts"
                            else "affiliation"
                        ),
                    }
                )
        for variant_name, variant_graph in variants.items():
            variant_portfolios = {
                unit: package_set & set(variant_graph)
                for unit, package_set in portfolios.items()
                if package_set & set(variant_graph)
            }
            result["rq3"][variant_name + "_" + kind] = analyze_failure_exposure(
                variant_graph, variant_portfolios, core_packages, kind
            )
    write_csv("affiliations.csv", affiliations)
    write_json(
        "sanitized_graph.json",
        {
            "nodes": [
                {"package": package, **attributes}
                for package, attributes in graph.nodes(data=True)
            ],
            "edges": [
                {"source": package, "target": dependency, **attributes}
                for package, dependency, attributes in graph.edges(data=True)
            ],
        },
    )
    write_csv(
        "packages.csv",
        [
            {
                "package": package,
                **{
                    field: attributes.get(field, "")
                    for field in (
                        "in_core",
                        "bfs_depth",
                        "downloads",
                        "seed_rank",
                        "owner_type",
                        "owner_mapped",
                        "owner_source",
                        "deps_missing",
                        "eco_dependent_packages",
                        "eco_dependent_repos",
                    )
                },
                "account_count": len(attributes["accounts"]),
                "org_count": len(attributes["orgs"]),
            }
            for package, attributes in graph.nodes(data=True)
        ],
    )
    write_json("schema_audit.json", audit)
    for kind in ("accounts", "orgs"):
        exposure_result = result["rq3"]["closure_all_" + kind]
        write_csv(kind + "_exposure.csv", exposure_result["distribution"])
    figure, axes = plt.subplots(1, 3, figsize=(14, 4))
    for kind in ("accounts", "orgs"):
        exposure_result = result["rq3"]["closure_all_" + kind]
        sizes = sorted(
            [
                attributes["portfolio_packages"]
                for attributes in exposure_result["distribution"]
            ],
            reverse=True,
        )
        axes[0].plot(range(1, len(sizes) + 1), sizes, label=kind)
        rows = exposure_result["curves"]
        axes[1].plot(
            [attributes["k"] for attributes in rows],
            [attributes["targeted"] for attributes in rows],
            label=kind + " targeted",
        )
        axes[1].plot(
            [attributes["k"] for attributes in rows],
            [attributes["random_mean"] for attributes in rows],
            "--",
            label=kind + " random",
        )
    axes[0].set(
        xscale="log",
        yscale="log",
        xlabel="Unit rank",
        ylabel="Affiliated package count",
    )
    axes[1].set(
        xlabel="Failed affiliation units", ylabel="Core structural exposure fraction"
    )
    owner_categories = sorted(set(owner_labels))
    axes[2].bar(
        range(len(owner_categories)),
        [sum(owner_labels == category) for category in owner_categories],
    )
    axes[2].set_xticks(range(len(owner_categories)), owner_categories, rotation=70)
    axes[2].set_ylabel("Core package count")
    axes[0].legend()
    axes[1].legend(fontsize=7)
    figure.tight_layout()
    figure.savefig(OUTPUT_DIRECTORY / "pilot_figures.png", dpi=160)
    plt.close(figure)
    result["execution"] = {
        "seconds": time.monotonic() - start_time,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "workers": 1,
        "python": sys.version,
        "networkx": nx.__version__,
        "numpy": np.__version__,
    }
    assert result["execution"]["peak_rss_bytes"] < 1000000000
    write_json("results.json", result)
    print(
        json.dumps(
            {
                "audit": audit,
                "execution": result["execution"],
                "rq3": {
                    budget: {
                        "units": metric_name["units"],
                        "k1": metric_name["curves"][0],
                        "null_p": metric_name["alignment_null"]["p_plus_one"],
                    }
                    for budget, metric_name in result["rq3"].items()
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
