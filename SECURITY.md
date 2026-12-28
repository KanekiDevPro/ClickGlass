# Security and release review

## Implemented protections
- Local Tauri CSP restricts JavaScript to bundled content; there is no remote content, shell plugin, telemetry library, or elevated input path.
- Main WebView caller checks cover native IPC (configuration, scheduler, shortcuts, dialogs, status, capture, window settings). Overlay capture validates the label, serial, finite coordinates, current monitor layout and bounds.
- F8 emergency stop registration is required for execution. The engine uses a heartbeat lease, validated configuration revisions, gesture cancellation/release, target validation and explicit simulation. Target checks reduce accidental clicks but are not an OS sandbox or a guarantee against an external window/pointer changing at the instant of input.
- Backup reads are limited to 2,000,000 bytes; structured imports are validated, exports use a local dialog and create-new mode. Persistent profiles omit transient target handles. Backgrounds are limited to bounded local raster images, validated before decoding and re-encoded without original image metadata.
- Live diagnostic entries are bounded and use known event keys rather than paths, coordinates, raw error payloads, window titles or native handles.
- Both bundled fonts carry OFL notices; no commercial fonts are included.

## Repeatable dependency advisory check (1.6.4)
Run from the source root using Python 3.11 or later:
```text
python -B tests/test_rust_advisory_audit.py
python -B tests/rust_advisory_audit.py engine/Cargo.lock src-tauri/Cargo.lock
npm audit --audit-level=moderate
```
The Windows CI runs these checks before Rust compilation. The Rust advisory audit parses both locked Cargo package lists and sends only exact public crates.io names and versions to the HTTPS OSV querybatch endpoint. It checks each batch response for completeness and rejects malformed locks, unknown package sources, API/network errors, incomplete responses and advisory matches. Exit 0 = no matches; 1 = advisory matches; 2 = incomplete audit. The current release check returned zero matches across 406 unique lockfile package versions; the six focused audit regression tests passed. This is a point-in-time check, not a guarantee that all vulnerabilities are known.

## Publication hygiene
- The ignore rules exclude generated QA captures, binaries, debug symbols, caches, build artifacts, common credentials and local configuration files. Reviewed shareable documentation belongs in docs/ or top-level Markdown files.
- Ignore rules are only a preventive filter. Review the actual staged file list before publication; already-tracked files are not removed by ignoring them. Never publish raw diagnostic logs, desktop screenshots, private configuration, credentials, signing keys or machine-specific test artifacts.
- Verify the release's executable and installer Authenticode status and SHA-256 hashes. A checksum verifies integrity relative to a trusted reference, not publisher identity. Trusted Authenticode requires an authorized publisher certificate or managed signing identity and a valid timestamp. An unsigned release may trigger Windows reputation warnings; do not misrepresent an unsigned or self-signed binary as trusted.

## Release gates still open
- Full install, upgrade, uninstall and reinstall on a clean Windows environment.
- Mixed-DPI and actual display removal mid-selection/run; full native multi-point sequence test.
- Explicit approval of the application code license, final staged-public-file review, and validation of GitHub CI on the first push.
- Legitimate publisher signing identity and signed binary verification, if signing is required for release.
- Enable repository private vulnerability reporting before inviting reports; avoid posting private logs or configuration contents in public issues.
