# ClickGlass 1.6.4 RC verification

Historical local Windows x64 RC evidence; not exhaustive compatibility.

- 28 Rust engine tests (including the explicitly run timing regression); 9 native unit tests; 39 JavaScript tests; 22 UI scripts; 2080 rendered layout combinations, 672 card checks, 1056 pixel checks, 176 controls/point-list checks and 38 motion checks: passed.
- Native disposable receiver: 300 down/up actions in 2990 ms at the 100 CPS target; F8, held input release, foreground lock and lazy marker destruction verified. Both physical monitors had 96 DPI.
- Isolated sustained engine: 6000 simulated actions in 60s; 29 sessions in native Test Lab completed without real desktop input. Whole-app aggregate RSS decreased about 13% in the comparable short benchmark; this does not establish long-term memory-leak absence.
- npm audit and exact-lock OSV audit: zero reported advisories at check time (406 unique crates.io package versions); six audit failure-mode tests passed.
- Both Windows release artifacts are unsigned. SHA-256 included; signatures cannot be inferred from hashes.
- Hosted verification: five RC/QA runs succeeded, including [Windows verification](https://github.com/KanekiDevPro/ClickGlass/actions/runs/52349863876) and [installer lifecycle](https://github.com/KanekiDevPro/ClickGlass/actions/runs/52349863820) on fresh Windows Server 2022/2025. Install, launch, same-version reinstall and uninstall passed.
- Stable release: consult [GitHub Actions](https://github.com/KanekiDevPro/ClickGlass/actions) for the release commit build/test evidence and attestation. Independently clean Windows 10/11 client install/upgrade/uninstall, physical mixed DPI / monitor removal and trusted Authenticode remain unverified. The maintainer accepted existing tests and approved unsigned distribution.

Curated interface images use synthetic QA preferences; no user logs, private WebView profile or private desktop screenshots are included.
