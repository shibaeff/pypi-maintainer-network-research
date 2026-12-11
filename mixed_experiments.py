"""Runnable mixed-label diagnostics on the actual dependency snapshot.

Uses fresh independent RNG streams; does not change historical analysis code.
Unknowns are excluded in primary diagnostics, included in named sensitivities.
"""

import csv
import json
from collections import Counter
from pathlib import Path
import networkx as nx
import numpy as np
from scipy.stats import spearmanr
import study
from adapter import load
from mixed_labels import classify

ROOT = Path(__file__).resolve().parent
POLICIES = ("size_only", "mixed_primary", "mixed_provisional", "mixed_registry")


def mixing(graph, labels, include_unknown=False, draws=500, seed=8101):
    """Shuffle labels uniformly over eligible core nodes, preserving graph/counts.

    Test excess same-category directed-edge fraction (upper tail). Per-cell
    matrices and their null means are descriptive; no per-cell significance claim.
    Eligible-node induced edges stay fixed in every draw; no degree conditioning.
    """
    nodes = sorted(
        n
        for n in graph
        if include_unknown or labels[n] not in ("unknown", "no_recorded_maintainers")
    )
    index = {n: i for i, n in enumerate(nodes)}
    categories = sorted(set(labels[n] for n in nodes))
    code = {v: i for i, v in enumerate(categories)}
    values = np.array([code[labels[n]] for n in nodes])
    edges = np.array(
        [(index[a], index[b]) for a, b in graph.edges() if a in index and b in index],
        dtype=int,
    ).reshape(-1, 2)

    def matrix(v):
        return np.bincount(
            v[edges[:, 0]] * len(categories) + v[edges[:, 1]],
            minlength=len(categories) ** 2,
        ).reshape(len(categories), len(categories))

    observed = matrix(values)
    statistic = float(np.trace(observed) / max(len(edges), 1))
    rng = np.random.default_rng(seed)
    matrices = [matrix(rng.permutation(values)) for _ in range(draws)]
    null = [float(np.trace(v) / max(len(edges), 1)) for v in matrices]
    return dict(
        nodes=len(nodes),
        edges=len(edges),
        categories=categories,
        matrix=observed.tolist(),
        null_mean_matrix=np.mean(matrices, axis=0).tolist(),
        same_category_fraction=statistic,
        null=null,
        p_plus_one=(1 + sum(v >= statistic for v in null)) / (draws + 1),
        seed=seed,
    )


def exposure_summary(exposed, group, core):
    """Count unique exposed group members; report both explicit denominators."""
    count = len(exposed & group)
    return dict(
        exposed_count=count,
        group_denominator=len(group),
        within_group_fraction=count / len(group) if group else None,
        whole_core_denominator=len(core),
        whole_core_fraction=count / len(core),
    )


def save_csv(name, rows):
    """Export readable records without mutating original artifacts."""
    with (ROOT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    """Run label coverage, RQ1 nulls, RQ2 incidence and RQ3 stratified failures."""
    graph, _ = load(ROOT / "sanitized_graph.json")
    evidence_directory = ROOT / "maintainer_evidence" / "native_pypi"
    registry_evidence = {
        record["package"]: record
        for path in sorted(evidence_directory.glob("*.json"))
        for record in [json.loads(path.read_text())]
        if "package" in record
    }
    labels = {
        package: classify(package, attributes, registry_evidence.get(package))
        for package, attributes in graph.nodes(data=True)
    }
    save_csv("mixed_labels.csv", list(labels.values()))
    core = {p for p, a in graph.nodes(data=True) if a["in_core"]}
    result = {
        "coverage": {},
        "centrality": {},
        "mixing": {},
        "rq2": {},
        "seeds": {"centrality": 8100, "mixing": 8101, "failure": 8102},
        "interpretation": "Metadata associations and structural exposure, not causal effects, outages or publishing authority. Operational provisional mix is unverified mapped-company proxy. Strict reviewed evidence absent unless explicitly supplied.",
    }
    for scope, nodes in [("all", set(graph)), ("core", core)]:
        result["coverage"][scope] = {
            "n": len(nodes),
            **{
                k: dict(Counter(labels[p][k] for p in nodes))
                for k in (*POLICIES, "size_band")
            },
            "reviewed_corporate": sum(labels[p]["reviewed_corporate"] for p in nodes),
            "provisional_corporate": sum(
                labels[p]["provisional_corporate"] for p in nodes
            ),
        }
    # Reuse freshly generated metrics, avoiding a second centrality computation.
    metrics = {}
    with (ROOT / "centralities.csv").open() as f:
        for r in csv.DictReader(f):
            if r["variant"] == "closure_all":
                metrics[r["package"]] = {
                    k: float(r[k])
                    for k in [
                        "in_degree",
                        "out_degree",
                        "dependency_depth",
                        "reverse_reach",
                        "pagerank",
                        "betweenness",
                    ]
                }
    # Same original rank-outcome nuisance design, fitted on each eligible subset.
    sorted_core = sorted(core)
    design = np.array(
        [
            [
                1,
                np.log1p(graph.nodes[p].get("downloads", 0)),
                np.log1p(metrics[p]["in_degree"]),
                np.log1p(metrics[p]["out_degree"]),
                metrics[p]["dependency_depth"],
            ]
            for p in sorted_core
        ]
    )
    old_rng = study.random_generator
    study.random_generator = np.random.default_rng(8100)
    try:
        for policy in POLICIES:
            for include in [False, True]:
                subset = np.array(
                    [
                        include
                        or labels[p][policy]
                        not in ("unknown", "no_recorded_maintainers")
                        for p in sorted_core
                    ]
                )
                values = np.array([labels[p][policy] for p in sorted_core])[subset]
                scope = "include_unknown" if include else "known"
                for metric in ["reverse_reach", "pagerank", "betweenness"]:
                    key = f"{policy}/{scope}/{metric}"
                    result["centrality"][key] = study.test_owner_label_association(
                        np.array([metrics[p][metric] for p in sorted_core])[subset],
                        values,
                        design[subset],
                    )
                for variant, g in [
                    ("all", graph),
                    (
                        "unconditional",
                        nx.DiGraph(
                            (a, b, d)
                            for a, b, d in graph.edges(data=True)
                            if not d["conditional"]
                        ),
                    ),
                ]:
                    g.add_nodes_from(graph.nodes(data=True))
                    result["mixing"][f"{policy}/{scope}/{variant}"] = mixing(
                        g.subgraph(core), {p: labels[p][policy] for p in core}, include
                    )
    finally:
        study.random_generator = old_rng
    for scope, nodes in [("all", sorted(graph)), ("core", sorted_core)]:
        known = [p for p in nodes if labels[p]["maintainer_count"] > 0]
        rho = spearmanr(
            [labels[p]["maintainer_count"] for p in known],
            [metrics[p]["reverse_reach"] for p in known],
        )
        result["rq2"][scope] = {
            "known_n": len(known),
            "unknown_excluded": len(nodes) - len(known),
            "spearman_count_reverse_reach": float(rho.statistic),
            "p_asymptotic_exploratory": float(rho.pvalue),
        }
    groups = []
    for policy in POLICIES:
        for category in sorted(set(r[policy] for r in labels.values())):
            for scope, nodes in [("all", set(graph)), ("core", core)]:
                members = {p for p in nodes if labels[p][policy] == category}
                groups.append(
                    dict(
                        policy=policy,
                        category=category,
                        scope=scope,
                        packages=len(members),
                        account_incidences=sum(
                            labels[p]["maintainer_count"] for p in members
                        ),
                        org_incidences=sum(
                            len(set(graph.nodes[p]["orgs"])) for p in members
                        ),
                        mean_reverse_reach=float(
                            np.mean([metrics[p]["reverse_reach"] for p in members])
                        ),
                    )
                )
    save_csv("mixed_group_incidence.csv", groups)
    failures = []
    # Preserve original account/org units, portfolios and static targeting rule.
    for variant in [
        "closure_all",
        "core_all",
        "closure_unconditional",
        "core_unconditional",
    ]:
        g = (
            graph.copy()
            if variant.startswith("closure")
            else graph.subgraph(core).copy()
        )
        if "unconditional" in variant:
            g.remove_edges_from(
                [(a, b) for a, b, d in g.edges(data=True) if d["conditional"]]
            )
        impact = {p: (nx.ancestors(g, p) | {p}) & core for p in g}
        for kind in ["accounts", "orgs"]:
            portfolios = study.collect_affiliation_portfolios(g, kind)
            impacts = {
                u: study.union_package_sets(impact[p] for p in ps)
                for u, ps in portfolios.items()
            }
            units = sorted(impacts)
            order = sorted(units, key=lambda u: (-len(impacts[u]), u))
            rng = np.random.default_rng(8102)
            permutations = [rng.permutation(units).tolist() for _ in range(200)]
            for budget in [1, 5, 10, 20]:
                if budget > len(units):
                    continue
                targeted = study.union_package_sets(impacts[u] for u in order[:budget])
                random_exposures = [
                    study.union_package_sets(impacts[u] for u in perm[:budget])
                    for perm in permutations
                ]
                for policy in POLICIES:
                    for category in sorted(set(labels[p][policy] for p in core)):
                        group = {p for p in core if labels[p][policy] == category}
                        summary = exposure_summary(targeted, group, core)
                        random_counts = [len(x & group) for x in random_exposures]
                        failures.append(
                            dict(
                                variant=variant,
                                kind=kind,
                                budget=budget,
                                policy=policy,
                                category=category,
                                **summary,
                                random_draws=200,
                                random_exposed_mean=float(np.mean(random_counts)),
                                random_within_group_mean=float(np.mean(random_counts))
                                / len(group),
                                random_whole_core_mean=float(np.mean(random_counts))
                                / len(core),
                            )
                        )
    save_csv("mixed_failure_exposure.csv", failures)
    result["failure_rows"] = len(failures)
    result["null_definitions"] = {
        "centrality": "Uniform label shuffle across eligible core packages, category counts fixed; rank outcome residualized on intercept/log1p downloads/log1p in degree/log1p out degree/SCC depth. Upper-tail residual between-group fraction, 200 draws plus-one. Exploratory, residual exchangeability not guaranteed.",
        "mixing": "Uniform label shuffle over eligible core nodes on fixed directed induced graph; category counts fixed, category-degree association NOT fixed. Upper-tail same-category edge fraction, 500 draws plus-one. Unknown excluded in known; include_unknown sensitivity includes unknown as category.",
        "failure": "Static individual-exposure ordering, lexical tie break; 200 independent uniform affiliation-unit permutations shared across budgets. Exposure=ancestors plus seeds intersect core; unions prevent double counting. Random streams independent of historical pipeline.",
    }
    (ROOT / "mixed_results.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    report(result, groups, failures)
    print(
        json.dumps(
            {
                "coverage": result["coverage"],
                "centrality_tests": len(result["centrality"]),
                "mixing_tests": len(result["mixing"]),
                "failure_rows": len(failures),
            },
            indent=2,
        )
    )


def report(result, groups, failures):
    """Write a standalone report directly from computed outputs."""
    lines = [
        "# Mixed maintainer labels: executed results",
        "",
        "## Evidence-enriched three-group classification (mixed_registry)",
        "",
        "All 67 previously unclassified packages have a current PyPI database-backed **Owner** link to a registered organisation, captured in `maintainer_evidence/native_pypi/`. The new rule assigns registered organisation owners to organised/larger, alongside the previous >10-account and provisional mapped-company branches. This intentionally broadens organised to include community organisations and foundations: Pallets/PSF/Trio are not labelled corporations. Organisation membership size and individual publishing-account counts are NOT inferred. All packages now have one of three operational labels; missing account counts remain missing observations for count-based analyses.",
        "",
        "This is a current-evidence augmentation of the 2026-11-19 graph, not a reconstruction of historical ownership. The prior company flags remain provisional. New organisation evidence changes category labels only, NOT the frozen graph, original account/org failure portfolios, or original owner_type fields. Therefore earlier missing affiliation coverage is not repaired in RQ3; the new category disaggregation is a sensitivity analysis on the original failure model.",
        "",
        "The 67 registry organisation-owner observations have individual source URLs, retrieval timestamps and source hashes; they are not claims of 67 verified corporations. Size-only and the earlier mixes remain as explicit sensitivity policies.",
        "",
        "## Original operational provisional mix (unverified corporate proxy)",
        "",
        "Mapped company metadata is **not independently verified corporate backing**. Operational provisional mix applies that proxy before count thresholds; strict reviewed-corporate primary requires explicit reviewed evidence and source. No such evidence is present in this snapshot. Source owner labels remain untouched. Unique accounts are recorded metadata, not persons or proven publishing authority.",
        "",
        "| Scope | Policy | single | small | organised/larger | no recorded maintainers |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for scope, cov in result["coverage"].items():
        if scope == "core":
            lines += [
                "| Scope | Policy | single | small | organised/larger | no recorded maintainers |",
                "|---|---|---:|---:|---:|---:|",
            ]
        for policy in POLICIES:
            c = cov[policy]
            lines.append(
                f"| {scope} | {policy} | {c.get('single_account',0)} | {c.get('small_team',0)} | {c.get('organised_or_larger',0)} | {c.get('no_recorded_maintainers',0)} |"
            )
        lines.append(
            f"\n{scope}: {cov['n']} packages; reviewed corporate={cov['reviewed_corporate']}; provisional mapped-company={cov['provisional_corporate']}; size bands={cov['size_band']}.\n"
        )
    lines += [
        "",
        "Thresholds: 0/unavailable no_recorded_maintainers (explicit missingness, not inferred single maintainer), 1 single, 2–10 small, >10 organised/larger. Reviewed corporate overrides even zero/one; operational provisional mapped-company overrides likewise. Raw size bands remain unknown/one/2-10/11-50/>50. Strict equals size-only here because reviewed evidence is absent.",
        "",
        "## RQ1 adjusted centrality association (known labels)",
        "",
        "| Policy | Metric | n | residual between fraction | plus-one p (200) |",
        "|---|---|---:|---:|---:|",
    ]
    for key, r in result["centrality"].items():
        if "/known/" in key:
            p, _, metric = key.split("/")
            lines.append(
                f"| {p} | {metric} | {r['n']} | {r['statistic_residual_between_fraction']:.5f} | {r['p_plus_one']:.5f} |"
            )
    lines += [
        "",
        "## Fixed-graph core category mixing",
        "",
        "| Policy/scope/edges | nodes | edges | same-category fraction | plus-one p (500) |",
        "|---|---:|---:|---:|---:|",
    ]
    for key, r in result["mixing"].items():
        lines.append(
            f"| {key} | {r['nodes']} | {r['edges']} | {r['same_category_fraction']:.5f} | {r['p_plus_one']:.5f} |"
        )
    lines += ["", "## RQ2 recorded maintainer count and reverse reach", ""]
    for scope, r in result["rq2"].items():
        lines.append(
            f"- {scope}: known n={r['known_n']}, excluded unknown={r['unknown_excluded']}; Spearman rho={r['spearman_count_reverse_reach']:.5f}, exploratory asymptotic p={r['p_asymptotic_exploratory']:.5g}."
        )
    lines += [
        "",
        "Group package counts, account/org incidences and mean reverse reach are in `mixed_group_incidence.csv`. Incidences count package-unit links, not exclusive ownership.",
        "",
        "## RQ3 evidence-enriched groups: closure/all edges, one targeted account failure",
        "",
        "| Group | exposed / group | within group | random within group mean | exposed / all core |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in failures:
        if (
            r["variant"] == "closure_all"
            and r["kind"] == "accounts"
            and r["budget"] == 1
            and r["policy"] == "mixed_registry"
        ):
            lines.append(
                f"| {r['category']} | {r['exposed_count']}/{r['group_denominator']} | {r['within_group_fraction']:.4f} | {r['random_within_group_mean']:.4f} | {r['whole_core_fraction']:.4f} |"
            )
    lines += [
        "",
        f"All {len(failures)} stratified rows in `mixed_failure_exposure.csv` cover account/org failures, budgets 1/5/10/20, closure/core and all/unconditional edge variants, all four policies. Denominators are explicitly exported. Unknown packages remain in exposure denominators. Existing historical results and failure units are retained; new random draws are independent, not identical historical replicates.",
        "",
        "## Null hypotheses, limitations and reproducibility",
        "",
    ]
    for k, v in result["null_definitions"].items():
        lines.append(f"- **{k}:** {v}")
    lines += [
        "",
        "No multiplicity correction; these are exploratory diagnostics, not causal or outage predictions. Corporate evidence cannot be inferred from GitHub organisation type or domain. Provisional results must not be described as verified company effects. Raw size-band and strict/mixed labels are exported for every package; confidence refers to evidence type, not calibrated probability.",
        "",
        "Run `python3 run_all.py` using Python with `requirements.txt` installed. Tests run before and after analysis; historical PDF/TeX reports are historical and not revised by this extension. `mixed_results.json` contains all null draws and matrices; source snapshot is public/pseudonymous.",
    ]
    text = "\n".join(lines) + "\n"
    (ROOT / "MIXED_LABEL_RESULTS.md").write_text(text)
    (ROOT.parent / "Network-Science-Mixed-Labels-Results.md").write_text(text)


if __name__ == "__main__":
    main()
