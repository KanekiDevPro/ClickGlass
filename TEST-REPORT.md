# ClickGlass 1.6.4 RC verification

Local Windows x64 evidence, not a claim of hosted CI success or exhaustive compatibility.

- 28 Rust engine tests (including the explicitly run timing regression); 9 native unit tests; 39 JavaScript tests; 22 UI scripts; 2080 rendered layout combinations, 672 card checks, 1056 pixel checks, 176 controls/point-list checks and 38 motion checks: passed.
- Native disposable receiver: 300 down/up actions in 2990 ms at the 100 CPS target; F8, held input release, foreground lock and lazy marker destruction verified. Both physical monitors had 96 DPI.
- Isolated sustained engine: 6000 simulated actions in 60s; 29 sessions in native Test Lab completed without real desktop input. Whole-app aggregate RSS decreased about 13% in the comparable short benchmark; this does not establish long-term memory-leak absence.
- npm audit and exact-lock OSV audit: zero reported advisories at check time (406 unique crates.io package versions); six audit failure-mode tests passed.
- Both Windows release artifacts are unsigned. SHA-256 included; signatures cannot be inferred from hashes.
- Still open: clean Windows 10/11 install/update/uninstall, physically mixed-DPI / monitor removal, authorized publisher signing, hosted CI. RC, not stable.

Curated interface images use synthetic QA preferences; no user logs, private WebView profile or private desktop screenshots are included.
