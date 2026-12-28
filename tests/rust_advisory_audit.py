"""Fail-closed, exact-version Rust advisory gate for the public Cargo lockfiles.

Requires Python >= 3.11 (stdlib only). Sends only crates.io package names and
versions, never workspace paths, private package contents, credentials or code.
Exit 0 means no matched advisories; 1 means matches; 2 means incomplete audit.
"""
import json
import re
import sys
import tomllib
import urllib.request
from pathlib import Path

OSV_URL = "https://api.osv.dev/v1/querybatch"
CRATES_SOURCE = "registry+https://github.com/rust-lang/crates.io-index"
LOCAL_PACKAGES = {"clickglass", "clickglass-engine"}
RESPONSE_LIMIT = 2 * 1024 * 1024


class AuditError(Exception):
    pass


def load_queries(paths):
    queries = set()
    if not paths:
        raise AuditError("No lockfiles supplied.")
    for path in paths:
        try:
            document = tomllib.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise AuditError("Cannot read or parse a Cargo lockfile.") from exc
        packages = document.get("package")
        if document.get("version") != 4 or not isinstance(packages, list) or not packages:
            raise AuditError("Unsupported or empty Cargo lockfile.")
        public_count = 0
        for p in packages:
            if not isinstance(p, dict):
                raise AuditError("Invalid locked package.")
            name, version, source = p.get("name"), p.get("version"), p.get("source")
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", name) or not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?", version):
                raise AuditError("Invalid locked package identity.")
            if source is None and name in LOCAL_PACKAGES:
                continue
            if source != CRATES_SOURCE:
                raise AuditError("Unsupported package source; audit coverage incomplete.")
            if not isinstance(p.get("checksum"), str) or not re.fullmatch(r"[a-f0-9]{64}", p["checksum"]):
                raise AuditError("Missing checksum in locked registry package.")
            public_count += 1
            queries.add((name, version))
        if not public_count:
            raise AuditError("Lockfile contains no auditable registry packages.")
    return sorted(queries)


def query_osv(batch):
    payload = {"queries": [{"package": {"ecosystem": "crates.io", "name": name},
                            "version": version} for name, version in batch]}
    request = urllib.request.Request(OSV_URL, data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200 or response.geturl() != OSV_URL:
            raise AuditError("Unexpected advisory API response.")
        data = response.read(RESPONSE_LIMIT + 1)
        if not data or len(data) > RESPONSE_LIMIT:
            raise AuditError("Invalid advisory API response size.")
        return json.loads(data)


def collect_findings(queries, query=query_osv, batch_size=100):
    if not queries or not 1 <= batch_size <= 100:
        raise AuditError("No queries or invalid batch size.")
    findings = []
    for start in range(0, len(queries), batch_size):
        batch = queries[start:start + batch_size]
        try:
            response = query(batch)
        except Exception as exc:
            raise AuditError("Advisory query failed or returned invalid JSON.") from exc
        if not isinstance(response, dict) or set(response) != {"results"}:
            raise AuditError("Malformed or incomplete advisory API response.")
        results = response["results"]
        if not isinstance(results, list) or len(results) != len(batch):
            raise AuditError("Advisory API result count mismatch.")
        for (name, version), result in zip(batch, results):
            if not isinstance(result, dict) or set(result) - {"vulns"}:
                raise AuditError("Malformed or incomplete advisory API result.")
            vulnerabilities = result.get("vulns", [])
            if not isinstance(vulnerabilities, list):
                raise AuditError("Invalid advisory list.")
            for vuln in vulnerabilities:
                if not isinstance(vuln, dict) or not isinstance(vuln.get("id"), str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,160}", vuln["id"]):
                    raise AuditError("Invalid advisory identifier.")
                findings.append((name, version, vuln["id"]))
    return findings


def main(paths):
    try:
        queries = load_queries(paths)
        findings = collect_findings(queries)
    except AuditError as exc:
        print(f"Rust advisory audit incomplete: {exc}", file=sys.stderr)
        return 2
    print(f"Checked {len(queries)} unique exact-version crates.io packages; {len(findings)} advisory matches.")
    for name, version, advisory in findings:
        print(f"{name} {version}: {advisory}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
