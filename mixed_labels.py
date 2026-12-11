"""Evidence-aware maintainer classification; never changes source owner labels."""


def classify(package, attributes, registry_evidence=None):
    """Count unique recorded accounts, then apply strict and provisional hierarchies.

    Reviewed backing requires an explicit positive flag, review flag and source.
    The operational provisional mix uses mapped-company metadata only as a proxy.
    Neither accounts nor affiliations establish publishing authority.
    """
    count = len(set(attributes.get("accounts") or []))
    band = (
        "unknown"
        if count == 0
        else (
            "one"
            if count == 1
            else "2-10" if count <= 10 else "11-50" if count <= 50 else ">50"
        )
    )
    size_label = (
        "no_recorded_maintainers"
        if count == 0
        else (
            "single_account"
            if count == 1
            else "small_team" if count <= 10 else "organised_or_larger"
        )
    )
    reviewed = (
        attributes.get("corporate_backing") is True
        and attributes.get("corporate_backing_reviewed") is True
        and bool(attributes.get("corporate_evidence_source"))
    )
    provisional = (
        attributes.get("owner_type") == "company"
        and attributes.get("owner_mapped") is True
    )
    primary = "organised_or_larger" if reviewed else size_label
    operational = "organised_or_larger" if reviewed or provisional else size_label
    # Organisation ownership is observed from PyPI's database-backed Owner section.
    # It establishes an organisational owner, not its corporate status or team size.
    import re
    from urllib.parse import urlparse

    registry_evidence = registry_evidence or {}
    evidence_url = urlparse(registry_evidence.get("source_url", ""))
    normalized = lambda name: re.sub(r"[-_.]+", "-", name).lower()
    valid_page = (
        normalized(registry_evidence.get("package", "")) == normalized(package)
        and evidence_url.scheme == "https"
        and evidence_url.netloc == "pypi.org"
        and normalized(evidence_url.path.strip("/").removeprefix("project/"))
        == normalized(package)
        and registry_evidence.get("title", "").endswith(" · PyPI")
    )
    organisation_links = [
        link
        for link in registry_evidence.get("registry_links", [])
        if valid_page
        and link.get("heading") in ("Owner", "Owners")
        and re.fullmatch(r"/org/[A-Za-z0-9_.-]+/", link.get("href", ""))
    ]
    registry_observed = bool(organisation_links)
    registry_group = "organised_or_larger" if registry_observed else operational
    return dict(
        mixed_registry=registry_group,
        registry_organisation_verified=registry_observed,
        registry_organisation_urls="|".join(
            "https://pypi.org" + link["href"] for link in organisation_links
        ),
        registry_evidence_source=(
            registry_evidence.get("source_url", "") if registry_observed else ""
        ),
        registry_evidence_retrieved_at=(
            registry_evidence.get("retrieved_at", "") if registry_observed else ""
        ),
        registry_reason=(
            "observed registered PyPI organisation owner; corporate status and human count not inferred"
            if registry_observed
            else "existing provisional mix or unique-account size rule"
        ),
        package=package,
        in_core=bool(attributes.get("in_core")),
        maintainer_count=count,
        maintainer_account_count=count,
        classification_reason=(
            "explicit missingness"
            if count == 0 and not reviewed and not provisional
            else "reviewed corporate, provisional corporate proxy, or unique-account size hierarchy"
        ),
        size_band=band,
        size_only=size_label,
        mixed_primary=primary,
        mixed_provisional=operational,
        reviewed_corporate=bool(reviewed),
        provisional_corporate=bool(provisional),
        original_owner_type=attributes.get("owner_type", "unknown"),
        original_owner_mapped=bool(attributes.get("owner_mapped")),
        original_owner_source=attributes.get("owner_source", ""),
        evidence_source=(
            attributes.get("corporate_evidence_source", "") if reviewed else ""
        ),
        primary_reason=(
            "explicit reviewed corporate evidence"
            if reviewed
            else "unique recorded account count; no reviewed corporate evidence"
        ),
        provisional_reason=(
            "mapped company metadata proxy; NOT independently verified"
            if provisional
            else "strict reviewed rule or unique account count"
        ),
        primary_confidence=(
            "reviewed evidence"
            if reviewed
            else "recorded account count only; backing unknown"
        ),
        provisional_confidence=(
            "PROVISIONAL unverified corporate proxy"
            if provisional and not reviewed
            else "same as strict policy"
        ),
        policy="strict=reviewed backing OR >10; operational provisional=mapped company proxy OR strict; 0 unknown otherwise",
    )
