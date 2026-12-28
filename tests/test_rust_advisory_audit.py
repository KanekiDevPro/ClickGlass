import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import rust_advisory_audit as audit


class AuditTests(unittest.TestCase):
    def test_exact_lock_merge_and_reject_unknown_sources(self):
        with TemporaryDirectory() as tmp:
            first = Path(tmp) / "Cargo1.lock"
            second = Path(tmp) / "Cargo2.lock"
            template = """version = 4
[[package]]
name = "clickglass-engine"
version = "1.1.0"
[[package]]
name = "serde"
version = "1.0.230"
source = "registry+https://github.com/rust-lang/crates.io-index"
checksum = "{}"
"""
            first.write_text(template.format("a" * 64), encoding="utf-8")
            second.write_text(template.format("a" * 64), encoding="utf-8")
            self.assertEqual(audit.load_queries([first, second]), [("serde", "1.0.230")])
            second.write_text(template.replace("registry+https://github.com/rust-lang/crates.io-index", "git+https://somewhere.invalid").format("a"*64), encoding="utf-8")
            with self.assertRaises(audit.AuditError):
                audit.load_queries([first, second])

    def test_empty_or_malformed_lock_cannot_pass(self):
        with TemporaryDirectory() as tmp:
            lock = Path(tmp) / "Cargo.lock"
            for raw in ("", "version = 4\npackage = []", "[broken", 'version=4\n[[package]]\nname="x"\nversion="1.0.0"'):
                lock.write_text(raw, encoding="utf-8")
                with self.subTest(raw=raw), self.assertRaises(audit.AuditError):
                    audit.load_queries([lock])

    def test_empty_valid_results_are_success_and_aggregate_vulnerabilities(self):
        queries = [("a","1"), ("b","2"), ("c","3")]
        self.assertEqual(audit.collect_findings(queries, lambda batch: {"results": [{} for _ in batch]}, batch_size=2), [])
        responses = iter([{"results": [{"vulns": [{"id": "RUSTSEC-2026-1234"}]}, {}]},
                          {"results": [{"vulns": [{"id": "GHSA-xxxx-yyyy-zzzz"}]}]}])
        findings = audit.collect_findings(queries, lambda _: next(responses), batch_size=2)
        self.assertEqual(findings, [("a","1","RUSTSEC-2026-1234"),("c","3","GHSA-xxxx-yyyy-zzzz")])

    def test_missing_truncated_invalid_or_error_response_fails_closed(self):
        bad_responses = (None, {}, {"results": []}, {"results": [{}]},
            {"results": [{}, {}, {}]}, {"results": [{}, None]},
            {"results": [{}, {"vulns": None}]}, {"results": [{}, {"vulns": [{}]}]},
            {"results": [{}, {"error": "failed"}]}, {"error": "failed", "results":[{},{}]},
            {"results": [{}, {"next_page_token":"more"}]})
        for bad in bad_responses:
            with self.subTest(bad=bad), self.assertRaises(audit.AuditError):
                audit.collect_findings([("a","1"),("b","2")], lambda _: bad)

    def test_network_errors_after_valid_batch_fail_closed(self):
        def unreachable(_):
            raise OSError("network failed")
        with self.assertRaises(audit.AuditError):
            audit.collect_findings([("a","1")], unreachable)
        responses = iter([{"results":[{}]}])
        def later_error(_):
            return next(responses)
        with self.assertRaises(audit.AuditError):
            audit.collect_findings([("a","1"),("b","2")], later_error, batch_size=1)

    def test_cli_exit_codes(self):
        with patch.object(audit, "load_queries", return_value=[("a","1")]), patch.object(audit, "collect_findings", return_value=[]), patch("sys.stdout", new=io.StringIO()):
            self.assertEqual(audit.main(["Cargo.lock"]), 0)
        with patch.object(audit, "load_queries", return_value=[("a","1")]), patch.object(audit, "collect_findings", return_value=[("a","1","RUSTSEC-test")]), patch("sys.stdout", new=io.StringIO()):
            self.assertEqual(audit.main(["Cargo.lock"]), 1)
        with patch.object(audit, "load_queries", side_effect=audit.AuditError("failed")), patch("sys.stderr", new=io.StringIO()):
            self.assertEqual(audit.main(["Cargo.lock"]), 2)


if __name__ == "__main__":
    unittest.main()
