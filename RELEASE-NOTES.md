# ClickGlass v1.6.4 Stable

First stable release for Windows x64, based on the same application source as 1.6.4 RC.1. The stable Windows ZIP is built on a GitHub-hosted runner, with cryptographically verifiable build provenance and SHA-256 hashes.

- Single, double and held clicks, high-resolution scheduling, point selection, foreground-window restrictions, and F8 emergency stop.
- English/Persian UI, six themes, Liquid Glass, custom local backgrounds, profiles, history, logs and a safe Test Lab.
- MIT license, third-party notices and corresponding MPL sources included.

Download the Windows x64 ZIP and extract it fully. Run the portable executable or optional NSIS setup; WebView2 Runtime is required. Verify the ZIP against SHA256SUMS.txt and using GitHub CLI:

```powershell
gh attestation verify ClickGlass-v1.6.4-Windows-x64.zip -R KanekiDevPro/ClickGlass --signer-workflow KanekiDevPro/ClickGlass/.github/workflows/stable-windows.yml --source-ref refs/heads/release/v1.6.4 --deny-self-hosted-runners
```

**Unsigned Windows binaries:** GitHub build provenance is not Authenticode and does not remove SmartScreen or other Windows reputation warnings. Do not disable security protections. Code-signing application is pending.

Verification includes prior local/native tests, Windows Actions and hosted installer lifecycle checks. A clean Windows 10/11 client lifecycle, cross-version upgrade, physical mixed-DPI and hot-unplug tests remain unverified by independent QA; the maintainer accepted the existing tests for this release. Report reproducible issues on GitHub. The RC remains available unchanged.

Default F6 starts/stops and F8 is emergency stop. Use only in permitted applications.
