"""Strict allowlisted reader for the published pseudonymous JSON snapshot."""

import json, re
from pathlib import Path
import networkx as nx

SAFE = (
    "in_core",
    "bfs_depth",
    "downloads",
    "seed_rank",
    "owner_type",
    "owner_mapped",
    "owner_source",
    "deps_missing",
    "deps_source",
    "n_accounts",
    "n_deps",
    "n_requirements_raw",
    "eco_dependent_packages",
    "eco_dependent_repos",
    "snapshot_date",
    "downloads_source",
    "gh_owner_type",
)


def load(path):
    """Validate the public schema and construct a dependent-to-dependency graph.

    Only explicitly allowlisted metadata and namespace-specific pseudonyms are
    accepted. Role keys must refer to account affiliations. Input ordering is
    preserved because graph iteration order can affect numeric and RNG results.
    The returned audit cannot reconstruct historical identity comparisons."""
    data = json.loads(Path(path).read_text())
    if set(data) != {"nodes", "edges"}:
        raise ValueError("Unexpected graph schema")
    graph = nx.DiGraph()
    for row in data["nodes"]:
        if set(row) - set(SAFE) - {"package", "accounts", "orgs", "owner_id", "roles"}:
            raise ValueError("Unexpected node fields")
        attributes = {field: row[field] for field in SAFE if field in row}
        for kind, prefix in [("accounts", "account"), ("orgs", "org")]:
            identifiers = row[kind]
            if not all(
                (
                    re.fullmatch(prefix + "_[0-9a-f]{24}", identifier)
                    for identifier in identifiers
                )
            ):
                raise ValueError("Invalid pseudonym")
            attributes[kind] = list(identifiers)
        owner = row.get("owner_id", "")
        if owner and (not re.fullmatch("owner_[0-9a-f]{24}", owner)):
            raise ValueError("Invalid owner pseudonym")
        attributes["owner_id"] = owner
        attributes["roles"] = dict(row["roles"])
        if not set(attributes["roles"]) <= set(attributes["accounts"]) or not set(
            attributes["roles"].values()
        ) <= {"Owner", "Maintainer", "other"}:
            raise ValueError("Invalid roles")
        if row["package"] in graph:
            raise ValueError("Duplicate package")
        graph.add_node(row["package"], **attributes)
    for row in data["edges"]:
        if set(row) != {"source", "target", "conditional", "specifier"}:
            raise ValueError("Unexpected edge fields")
        if (
            row["source"] not in graph
            or row["target"] not in graph
            or (not isinstance(row["conditional"], bool))
        ):
            raise ValueError("Invalid edge")
        graph.add_edge(
            row["source"],
            row["target"],
            conditional=row["conditional"],
            specifier=row["specifier"],
        )
    return (
        graph,
        {
            "public_snapshot": True,
            "role_values": sorted(
                {
                    role
                    for (_, attributes) in graph.nodes(data=True)
                    for role in attributes["roles"].values()
                }
            ),
            "identity_audit": "Not available from pseudonymous snapshot",
        },
    )
