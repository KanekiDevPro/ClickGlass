# 1.6.4 release gates

Completed before the stable build:

- [x] Local engine / frontend / native verification and high-rate acceptance.
- [x] Five RC/QA Windows Actions runs succeeded, including Windows Server 2022/2025 exact RC installer smoke.
- [x] Third-party notices including exact WebView2 SDK loader license and corresponding MPL sources.

Stable publication requires successful Windows verification and Stable Windows build runs for the release commit, exact archive and installer lifecycle checks, independent verification of the downloaded build attestations, and matching release asset hashes. Preserve the RC tag and assets.

The maintainer accepted existing local/hosted tests in place of additional clean Windows 10/11 client lifecycle and physical mixed-DPI/hot-unplug tests; cross-version upgrade remains unverified. The maintainer explicitly approved unsigned Stable distribution while SignPath is pending. Disclose these limits rather than treating them as passed tests.
