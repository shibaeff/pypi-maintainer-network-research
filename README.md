# PyPI maintainer network research

## Publication scope and licensing

This is a separate public research-code release. `LICENSE-CODE` applies only to original Python code, not the dataset, evidence excerpts, report, course class, logos or other third-party assets. No blanket MIT grant is made for those materials; underlying rights and source terms remain with their respective holders.

The source graph is sanitized, not guaranteed anonymous: stable account and affiliation pseudonyms in CSVs can be cross-linked to public package information. Package names and observed organisation names remain factual public identifiers. Private identity-bearing GEXF, pseudonymisation salt, credentials, browser caches and execution logs are excluded.

## Latest standalone report

- [Five-page PDF](report/Network-Science-Report.pdf)
- [LaTeX](report/main.tex), [figure/source builder](report/build_report.py), and [measured input hashes](report/input_manifest.json)

From the repository root, rebuild figures/source with `python3 report/build_report.py`; compile with `cd report && tectonic main.tex`. The published PDF is preserved exactly as supplied; `main.pdf` is the companion compiled source artifact.

Optional native collection: `python3 maintainer_evidence/collect_registry_ownership.py --verify-only` validates cached observations. Live refresh uses `--port 9261` with an existing Chrome debugging session and `websocket-client`; `python3 maintainer_evidence/integrate_native_org_evidence.py` integrates the collected observations. Supplemental collection helpers are retained for provenance and require Python 3.11+ (`tomllib`); they are not needed by the offline pipeline.

## Current result: three operational groups, no unclassified packages

`mixed_registry` is the evidence-enriched operational policy. It assigns a package to **organised/larger** when it has a directly observed registered PyPI organisation owner, a pre-existing provisional mapped-company label, or more than ten recorded unique accounts. Otherwise it assigns exactly one recorded account to **single-account** and 2–10 to **small team**.

Across all 1,059 packages: **450 single-account, 436 small-team, 173 organised/larger**. Within the fixed 1,000-package core: **418, 420, 162**, respectively. There are no unclassified packages under this policy.

The 67 previously unresolved packages all have a database-backed PyPI **Owner** section linking to `/org/.../`. These include companies, foundations and community organisations. **Organisation ownership does not mean corporate ownership, a large human team, or a known number of individual publishing accounts.** The account counts are not imputed. Original company labels remain provisional; the new observations do not independently validate those earlier labels.

## Run the complete analysis offline

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python run_all.py
```

The included cached evidence is sufficient. No network access, browser, original identity-bearing graph or private pseudonymisation salt is needed for analysis. Run in a working copy because outputs are regenerated. Tested using Python 3.10 with the pinned numerical dependencies.

## Evidence and reproducibility

- `maintainer_evidence/native_pypi/`: all 67 official project-page observations, containing package, title, Owner links, source URL, timestamp and source hash; no contact emails.
- `maintainer_evidence/registry_ownership_evidence.json`: combined observations.
- `maintainer_evidence/registry_source_manifest.json`: cached record checksums.
- `maintainer_evidence/collect_registry_ownership.py`: optional refresh through a native Chrome CDP session. `--verify-only` validates cached records without networking. A refresh additionally needs `websocket-client` and a Chrome debugging port; it stops at human challenges instead of interpreting them as missing owners.
- `maintainer_evidence/evidence.json` and `README.md`: supplementary API, repository and vendor evidence. Corporate backing is kept distinct from organisational ownership. Repository declarations naming an organisation are not treated as a single human maintainer.

These are current ownership observations added to the **2026-11-19 graph snapshot**, not evidence that ownership was identical on that historical date. Source timestamps are retained. The evidence refresh targeted only the 67 unresolved packages, not a new ownership census of all other packages.

## Implemented experiments

- `mixed_labels.py`: documented count thresholds, legacy policies and the new evidence-enriched policy.
- `mixed_experiments.py`: actual executed label coverage, adjusted centrality permutations, category-mixing permutations, incidence summaries and stratified failure outcomes.
- `mixed_labels.csv`: one row per package, with all policy labels and their provenance. `mixed_registry` is the exhaustive three-group result. `size_band=unknown` means the individual account count is unavailable, NOT that the combined group is unclassified.
- `mixed_results.json`: **24 adjusted centrality tests** with 200 draws each and **16 mixing tests** with 500 draws each, including historical-policy comparisons and named missingness sensitivities.
- `mixed_group_incidence.csv`: **30 group summaries**.
- `mixed_failure_exposure.csv`: **480 stratified failure rows**, covering original account/org failure units, four graph variants, budgets 1/5/10/20 and four labelling policies. Each row specifies within-group and fixed-core denominators.
- `MIXED_LABEL_RESULTS.md`: generated numerical report.
- `registry_integration_verification.json`: independently checked totals and source-graph hash.
- `study.py`, `deep_exploration/`, `WALKTHROUGH.md`: original readable research pipeline and explanations.

**The new evidence changes category labels only.** It does not add accounts or organisation affiliations to the frozen failure graph. The original RQ3 coverage limitations therefore remain: group-stratified exposure does not simulate newly collected organisation portfolios. The latest standalone five-page report is [report/Network-Science-Report.pdf](report/Network-Science-Report.pdf), with editable [LaTeX source](report/main.tex), measured inputs and figure builder in `report/`. Earlier template reports are excluded.

## Measured results and validation

For the evidence-enriched core categories, the adjusted centrality tests remain non-significant at nominal 5%: reverse reach p=0.82587, PageRank p=0.85572, betweenness p=0.89552. Same-category mixing exceeds the fixed-graph label-shuffle baseline both with and without conditional edges, p=1/501 in each case. Mixing does not preserve category-specific degree patterns, so this is not evidence of causal organisational segregation.

The complete pipeline ran successfully. **32 unique tests passed**, including six additional evidence-validation tests. The 26 analysis tests comprise: 11 adapter/study tests, five mixed-label tests, four new source-evidence tests and six deep-exploration tests. `run_all.py` repeats the original adapter/study tests before and after analysis.

Corporate-only and size-only policies are intentionally retained with their own missingness classes. Only the evidence-enriched operational policy is claimed to have complete three-group assignment. No multiple-testing correction or population/causal interpretation is claimed.
