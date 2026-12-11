# Public evidence outputs

- `evidence.json` / `evidence.csv`: all 67 selected packages, live official PyPI JSON, repository candidates, source URLs, capture timestamps, response SHA-256 hashes, redacted excerpts, and organization/corporate evidence kept separate.
- `organization_proposed_updates.json`: final deterministic operational mapping for **67/67**, using explicit registered PyPI organization Owner evidence from the parent's native Chrome collection. **0 operationally unresolved** under the policy organized = registered PyPI organization OR positive corporate backing OR >10 maintainers.
- `proposed_updates.json`: narrower conservative **26-package corporate-backing subset**, not the final operational mapping.
- `operational_remaining_unresolved.json`: empty final operational remainder. `remaining_unresolved.json`: 41-package remainder under the earlier corporate/person-roster criterion only.
- `manifest.json`: original HTTP response hashes for this collector. Parent native source hashes/timestamps are retained in each package's sources and the parent's untouched `native_pypi/` records.
- `pypi/`, `repo/`, `vendor/`: minimal structured public-safe excerpts. Raw response bodies are not retained because they contain unnecessary contact data and free text.

## Essential distinctions

**PyPI organization ownership does not imply corporate ownership.** Pallets and other community organizations remain organizations, not automatically companies. A registered organization Owner link is not a roster or a count of individual accounts. PEP621 maintainer declaration entries can name organizations: `Pallets` is not one individual maintainer. Authors, contributors, repository owners, and sponsorship URLs are not accepted as maintainer rosters. Repository permission holders remain unavailable. No inferred registry account count is proposed; null is not zero.

**Temporal augmentation:** these are current December 9, 2026 captures supplementing the November 19, 2026 graph snapshot, not proof of historical ownership at snapshot time. No snapshot files or parent integration files were modified.

## Reproduction

Network collection (read-only public HTTPS, at most 4 workers):

```
python fetch_evidence.py
python corporate_supplement.py
python finalize_evidence.py
```

Offline application of the parent's existing native-browser records, followed by validation:

```
python integrate_native_org_evidence.py
python test_evidence.py
```

`python finalize_evidence.py --offline` regenerates the corporate-only stage without further network requests; apply `integrate_native_org_evidence.py` afterward to restore final organization evidence. The native evidence directory is read-only to these scripts. Current PyPI/latest and GitHub HEAD sources are time-sensitive. HTTP errors are retained in manifest, not interpreted as missing maintainers. The reproduction requires Python 3.11+.
