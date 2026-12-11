# Mixed maintainer labels: executed results

## Evidence-enriched three-group classification (mixed_registry)

All 67 previously unclassified packages have a current PyPI database-backed **Owner** link to a registered organisation, captured in `maintainer_evidence/native_pypi/`. The new rule assigns registered organisation owners to organised/larger, alongside the previous >10-account and provisional mapped-company branches. This intentionally broadens organised to include community organisations and foundations: Pallets/PSF/Trio are not labelled corporations. Organisation membership size and individual publishing-account counts are NOT inferred. All packages now have one of three operational labels; missing account counts remain missing observations for count-based analyses.

This is a current-evidence augmentation of the 2026-11-19 graph, not a reconstruction of historical ownership. The prior company flags remain provisional. New organisation evidence changes category labels only, NOT the frozen graph, original account/org failure portfolios, or original owner_type fields. Therefore earlier missing affiliation coverage is not repaired in RQ3; the new category disaggregation is a sensitivity analysis on the original failure model.

The 67 registry organisation-owner observations have individual source URLs, retrieval timestamps and source hashes; they are not claims of 67 verified corporations. Size-only and the earlier mixes remain as explicit sensitivity policies.

## Original operational provisional mix (unverified corporate proxy)

Mapped company metadata is **not independently verified corporate backing**. Operational provisional mix applies that proxy before count thresholds; strict reviewed-corporate primary requires explicit reviewed evidence and source. No such evidence is present in this snapshot. Source owner labels remain untouched. Unique accounts are recorded metadata, not persons or proven publishing authority.

| Scope | Policy | single | small | organised/larger | no recorded maintainers |
|---|---|---:|---:|---:|---:|
| all | size_only | 470 | 509 | 12 | 68 |
| all | mixed_primary | 470 | 509 | 12 | 68 |
| all | mixed_provisional | 450 | 436 | 106 | 67 |
| all | mixed_registry | 450 | 436 | 173 | 0 |

all: 1059 packages; reviewed corporate=0; provisional mapped-company=96; size bands={'2-10': 509, 'one': 470, '11-50': 12, 'unknown': 68}.

| Scope | Policy | single | small | organised/larger | no recorded maintainers |
|---|---|---:|---:|---:|---:|
| core | size_only | 430 | 492 | 12 | 66 |
| core | mixed_primary | 430 | 492 | 12 | 66 |
| core | mixed_provisional | 418 | 420 | 97 | 65 |
| core | mixed_registry | 418 | 420 | 162 | 0 |

core: 1000 packages; reviewed corporate=0; provisional mapped-company=87; size bands={'2-10': 492, 'one': 430, '11-50': 12, 'unknown': 66}.


Thresholds: 0/unavailable no_recorded_maintainers (explicit missingness, not inferred single maintainer), 1 single, 2–10 small, >10 organised/larger. Reviewed corporate overrides even zero/one; operational provisional mapped-company overrides likewise. Raw size bands remain unknown/one/2-10/11-50/>50. Strict equals size-only here because reviewed evidence is absent.

## RQ1 adjusted centrality association (known labels)

| Policy | Metric | n | residual between fraction | plus-one p (200) |
|---|---|---:|---:|---:|
| size_only | reverse_reach | 934 | 0.00117 | 0.49254 |
| size_only | pagerank | 934 | 0.00126 | 0.53234 |
| size_only | betweenness | 934 | 0.00082 | 0.65174 |
| mixed_primary | reverse_reach | 934 | 0.00117 | 0.53731 |
| mixed_primary | pagerank | 934 | 0.00126 | 0.53234 |
| mixed_primary | betweenness | 934 | 0.00082 | 0.66169 |
| mixed_provisional | reverse_reach | 935 | 0.00257 | 0.31841 |
| mixed_provisional | pagerank | 935 | 0.00088 | 0.69154 |
| mixed_provisional | betweenness | 935 | 0.00055 | 0.75124 |
| mixed_registry | reverse_reach | 1000 | 0.00037 | 0.82587 |
| mixed_registry | pagerank | 1000 | 0.00023 | 0.85572 |
| mixed_registry | betweenness | 1000 | 0.00025 | 0.89552 |

## Fixed-graph core category mixing

| Policy/scope/edges | nodes | edges | same-category fraction | plus-one p (500) |
|---|---:|---:|---:|---:|
| size_only/known/all | 934 | 1897 | 0.59515 | 0.00200 |
| size_only/known/unconditional | 934 | 1731 | 0.59503 | 0.00200 |
| size_only/include_unknown/all | 1000 | 2181 | 0.53783 | 0.00200 |
| size_only/include_unknown/unconditional | 1000 | 1989 | 0.53947 | 0.00200 |
| mixed_primary/known/all | 934 | 1897 | 0.59515 | 0.00200 |
| mixed_primary/known/unconditional | 934 | 1731 | 0.59503 | 0.00200 |
| mixed_primary/include_unknown/all | 1000 | 2181 | 0.53783 | 0.00200 |
| mixed_primary/include_unknown/unconditional | 1000 | 1989 | 0.53947 | 0.00200 |
| mixed_provisional/known/all | 935 | 1905 | 0.50919 | 0.00200 |
| mixed_provisional/known/unconditional | 935 | 1739 | 0.50431 | 0.00200 |
| mixed_provisional/include_unknown/all | 1000 | 2181 | 0.46447 | 0.00200 |
| mixed_provisional/include_unknown/unconditional | 1000 | 1989 | 0.46204 | 0.00200 |
| mixed_registry/known/all | 1000 | 2181 | 0.47593 | 0.00200 |
| mixed_registry/known/unconditional | 1000 | 1989 | 0.47411 | 0.00200 |
| mixed_registry/include_unknown/all | 1000 | 2181 | 0.47593 | 0.00200 |
| mixed_registry/include_unknown/unconditional | 1000 | 1989 | 0.47411 | 0.00200 |

## RQ2 recorded maintainer count and reverse reach

- all: known n=991, excluded unknown=68; Spearman rho=0.03363, exploratory asymptotic p=0.29023.
- core: known n=934, excluded unknown=66; Spearman rho=0.04565, exploratory asymptotic p=0.1633.

Group package counts, account/org incidences and mean reverse reach are in `mixed_group_incidence.csv`. Incidences count package-unit links, not exclusive ownership.

## RQ3 evidence-enriched groups: closure/all edges, one targeted account failure

| Group | exposed / group | within group | random within group mean | exposed / all core |
|---|---:|---:|---:|---:|
| organised_or_larger | 77/162 | 0.4753 | 0.0147 | 0.0770 |
| single_account | 131/418 | 0.3134 | 0.0069 | 0.1310 |
| small_team | 140/420 | 0.3333 | 0.0098 | 0.1400 |

All 480 stratified rows in `mixed_failure_exposure.csv` cover account/org failures, budgets 1/5/10/20, closure/core and all/unconditional edge variants, all four policies. Denominators are explicitly exported. Unknown packages remain in exposure denominators. Existing historical results and failure units are retained; new random draws are independent, not identical historical replicates.

## Null hypotheses, limitations and reproducibility

- **centrality:** Uniform label shuffle across eligible core packages, category counts fixed; rank outcome residualized on intercept/log1p downloads/log1p in degree/log1p out degree/SCC depth. Upper-tail residual between-group fraction, 200 draws plus-one. Exploratory, residual exchangeability not guaranteed.
- **mixing:** Uniform label shuffle over eligible core nodes on fixed directed induced graph; category counts fixed, category-degree association NOT fixed. Upper-tail same-category edge fraction, 500 draws plus-one. Unknown excluded in known; include_unknown sensitivity includes unknown as category.
- **failure:** Static individual-exposure ordering, lexical tie break; 200 independent uniform affiliation-unit permutations shared across budgets. Exposure=ancestors plus seeds intersect core; unions prevent double counting. Random streams independent of historical pipeline.

No multiplicity correction; these are exploratory diagnostics, not causal or outage predictions. Corporate evidence cannot be inferred from GitHub organisation type or domain. Provisional results must not be described as verified company effects. Raw size-band and strict/mixed labels are exported for every package; confidence refers to evidence type, not calibrated probability.

Run `python3 run_all.py` using Python with `requirements.txt` installed. Tests run before and after analysis; historical PDF/TeX reports are historical and not revised by this extension. `mixed_results.json` contains all null draws and matrices; source snapshot is public/pseudonymous.
