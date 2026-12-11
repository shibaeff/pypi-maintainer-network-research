# How to read this research code

Start with `study.py`. Read `main()` first to see the study stages, then follow the named helper functions. Output dictionary keys retain the original names so existing result files and figures remain compatible.

## Vocabulary

- **Core packages:** the 1,000 popularity-ranked sample packages. Every exposure percentage uses this fixed denominator.
- **Closure packages:** 59 additional dependency nodes included to extend dependency paths.
- **Dependency edge:** `dependent → dependency`. In NetworkX, `ancestors(graph, package)` therefore finds packages that can depend on the focal package, not the dependencies it uses.
- **Portfolio:** the set of packages affiliated with one account or organisation/domain.
- **Exposure:** the union of directly failed packages and upstream dependents, restricted to the core. This is a strong structural scenario, not a prediction of actual outages.

## Main study, in execution order

1. Load and validate the sanitized input through `adapter.py`.
2. Construct four graph definitions: closure/all, core/all, closure/unconditional and core/unconditional. Only the unconditional variants remove flagged conditional edges.
3. Compute directed graph metrics, including reverse reach, PageRank and betweenness. Dependency depth is measured after collapsing strongly connected components.
4. Run owner-category position diagnostics on core packages using the closure/all graph. Rank outcomes, adjust for nuisance covariates and shuffle labels 200 times. The other graph variants receive rank-stability comparisons, not the entire adjusted-test suite.
5. Build account and organisation portfolios separately, then summarize affiliation incidence concentration.
6. Compare targeted and random failure scenarios on each graph definition.
7. Save complete results, random replicates, tables and figures.

## The random experiments are different controls

### Owner labels

Keep graph structure and category counts fixed; shuffle category assignments within the relevant analysis subset. The main test compares residual centrality variation between categories. The deeper mixing experiment asks a separate question about edges between categories.

### Random failed units

Select the same number of account or organisation units as in the targeted scenario. Portfolios can have different sizes, so this does not hold the number of disabled packages fixed.

### Random failed packages

Select exactly as many distinct packages as the targeted portfolio union directly disables. Sampling is from nodes in the relevant graph variant, not just the core; only the exposed outcome is restricted to the core.

### Portfolio alignment

Apply one common random bijection of package identities to every affiliation portfolio. This preserves portfolio sizes and all overlaps, while changing where portfolios sit on the fixed dependency network. Compare the observed maximum single-unit exposure with randomized maxima. This is not random edge rewiring.

## Deeper exploration

`deep_exploration/explore.py` adds static versus adaptive-greedy attacks, equal-package-budget comparisons, owner-category mixing and conditional-edge ablations. Its simulations use 500 draws. `sensitivity.py` checks additional classification subsets.

Static targeting ranks units once. Greedy targeting recomputes each candidate's additional uncovered exposure after every selection. Greedy does not guarantee a globally optimal attack, and its distinct-package budget must still be compared explicitly.

## Reproduction cautions

Run scripts in a working copy: they regenerate and overwrite numerical outputs. The same RNG seed alone does not control Python set iteration; the pipeline uses a fixed `PYTHONHASHSEED` for regression comparisons. Small numerical differences may occur across dependency versions.

Account and organisation identifiers are pseudonyms. Identity-only audits are historical aggregate evidence, not checks that can be reconstructed from pseudonyms. See the README for the exact comparison scope and execution commands.
