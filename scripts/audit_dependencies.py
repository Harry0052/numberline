#!/usr/bin/env python3
"""Audit Maven's resolved project dependencies against the public OSV API."""

import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API = "https://api.osv.dev/v1/querybatch"


def coordinates(node):
    yield (f"{node['groupId']}:{node['artifactId']}", node["version"])
    for child in node.get("children", []):
        yield from coordinates(child)


def fetch(queries):
    request = Request(API, data=json.dumps({"queries": queries}).encode(),
                      headers={"Content-Type": "application/json"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=30) as response:
                return json.load(response)["results"]
        except (HTTPError, URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")


def main():
    tree = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    packages = sorted({coord for node in tree["children"] for coord in coordinates(node)})
    if not packages or len(packages) > 1000:
        raise SystemExit("Unexpected dependency count")
    queries = [{"package": {"ecosystem": "Maven", "name": name}, "version": version}
               for name, version in packages]
    results = fetch(queries)
    if len(results) != len(queries) or any(item.get("next_page_token") for item in results):
        raise SystemExit("OSV returned an incomplete response")
    findings = [(name, version, vuln["id"])
                for (name, version), result in zip(packages, results)
                for vuln in result.get("vulns", [])]
    for name, version, id_ in findings:
        print(f"{name}:{version}: {id_}")
    if findings:
        raise SystemExit("Resolved dependencies have known advisory matches")
    print(f"OSV audit: no advisory matches across {len(packages)} resolved Maven dependencies")


if __name__ == "__main__":
    main()
