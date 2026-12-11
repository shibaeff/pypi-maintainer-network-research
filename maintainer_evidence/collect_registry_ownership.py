"""Refresh public PyPI organisation-owner observations in an existing native Chrome.

Optional collection dependency: websocket-client. The analysis uses cached evidence
and needs neither a browser nor network access. No credentials are exported.
"""

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "maintainer_evidence" / "native_pypi"
EXTRACT = r"""(async()=>{
 const sections=[...document.querySelectorAll('.sidebar-section')].filter(section=>/^(Owners?|Maintainers?)$/i.test(section.querySelector('h2')?.textContent.trim()||''));
 const links=sections.flatMap(section=>[...section.querySelectorAll('a')].map(anchor=>({heading:section.querySelector('h2').textContent.trim(),href:anchor.getAttribute('href'),label:anchor.textContent.trim()})));
 return {source_url:location.href,title:document.title,ownership_sections_present:sections.length>0,
 registry_links:[...new Map(links.map(link=>[link.heading+'|'+link.href,link])).values()],
 retrieved_at:new Date().toISOString(),retrieval_method:'native Chrome rendered DOM',
 source_sha256:[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(document.documentElement.outerHTML)))].map(value=>value.toString(16).padStart(2,'0')).join('')};
})()"""


def target_packages():
    """Reproduce the original set of 67 unresolved packages without label imputation."""
    nodes = json.loads((ROOT / "sanitized_graph.json").read_text())["nodes"]
    return [
        node["package"]
        for node in nodes
        if not node["accounts"]
        and not (node.get("owner_type") == "company" and node.get("owner_mapped"))
    ]


def verify_cache(packages):
    """Require a genuine project page and positive registry organisation-owner links."""
    records = []
    for package in packages:
        record = json.loads((OUTPUT / (package + ".json")).read_text())
        assert record["package"] == package
        assert record["title"].endswith(" · PyPI"), package
        assert any(
            link["heading"] in ("Owner", "Owners") and link["href"].startswith("/org/")
            for link in record["registry_links"]
        ), package
        records.append(record)
    return records


def collect(port, packages):
    """Read the public Owner section; never treat credits or contributors as maintainers."""
    import websocket

    endpoint = f"http://127.0.0.1:{port}"
    with urllib.request.urlopen(endpoint + "/json", timeout=5) as response:
        targets = json.load(response)
    target = next(
        (
            tab
            for tab in targets
            if tab.get("url", "").startswith("https://pypi.org/project/")
        ),
        None,
    )
    if target is None:
        request = urllib.request.Request(
            endpoint + "/json/new?https://pypi.org/project/click/", method="PUT"
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            target = json.load(response)
    connection = websocket.create_connection(
        target["webSocketDebuggerUrl"], suppress_origin=True, timeout=30
    )
    sequence = 0

    def call(method, **params):
        """Issue one CDP command while ignoring unrelated browser events."""
        nonlocal sequence
        sequence += 1
        connection.send(
            json.dumps({"id": sequence, "method": method, "params": params})
        )
        while True:
            message = json.loads(connection.recv())
            if message.get("id") == sequence:
                return message

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for package in packages:
        call("Page.navigate", url="https://pypi.org/project/" + package + "/")
        time.sleep(1)
        record = call(
            "Runtime.evaluate",
            expression=EXTRACT,
            returnByValue=True,
            awaitPromise=True,
        )["result"]["result"].get("value")
        if not record or not record["title"].endswith(" · PyPI"):
            raise RuntimeError(
                f"{package}: challenge or incomplete page; existing evidence preserved. Complete any human challenge manually."
            )
        record["package"] = package
        (OUTPUT / (package + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        print(package, record["registry_links"])
    connection.close()


def main():
    """Refresh explicitly, or verify all cached source records without networking."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9261)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    packages = target_packages()
    if not args.verify_only:
        collect(args.port, packages)
    records = verify_cache(packages)
    (ROOT / "maintainer_evidence" / "registry_ownership_evidence.json").write_text(
        json.dumps(records, indent=2) + "\n"
    )
    manifest = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(OUTPUT.glob("*.json"))
    }
    (ROOT / "maintainer_evidence" / "registry_source_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    print(
        json.dumps(
            {"verified_packages": len(records), "input_target_packages": len(packages)},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
