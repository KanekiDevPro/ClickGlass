<p align="center"><img src="frontend/assets/logo.svg" width="88" alt="ClickGlass logo"></p>
<h1 align="center">ClickGlass</h1>
<p align="center">Every click is your call. Local, bilingual click control for Windows.</p>
<p align="center"><a href="README.fa.md">فارسی</a> · <a href="RELEASE-NOTES.md">Release notes</a> · <a href="TEST-REPORT.md">Testing</a> · <a href="LICENSE">MIT</a></p>

> **1.6.4 release candidate.** This is a public preview, not a stable release. The executable and installer are unsigned. Clean Windows install/upgrade/uninstall and mixed physical DPI/hot-unplug testing are not yet complete.

![English workspace (sample settings)](docs/screenshots/workspace-en.png)

## Features
- Single, double or held clicks; left/right/middle mouse button; target CPS or exact interval.
- Follow pointer, fixed point or ordered points; optional foreground-window lock.
- Count, duration or continuous mode (one-hour limit); countdown, pause/resume, editable start hotkey and fixed F8 emergency stop.
- Profiles, history, event log, local backup/restore, first-run guided tour and input-free Test Lab.
- Persian RTL and English, two bundled OFL fonts, six themes, 90–120% scale, custom local background photos, optional motion and always-on-top.
- Rust engine and Tauri 2 / WebView2. No telemetry or cloud photo upload. No administrator access required for normal use.

![Persian theme settings](docs/screenshots/themes-fa.png)

## Download and use
1. Download the Windows x64 ZIP from the repository's Releases tab; extract the complete archive.
2. Use the portable EXE or NSIS Setup. Windows 10/11 x64 needs the [WebView2 Evergreen Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).
3. Verify the supplied SHA-256 checksums. They establish file integrity against the reference, not publisher identity. Unsigned executables can trigger Windows reputation warnings; do not disable OS protections.
4. Open Test Lab to try scheduling without real input. Use small bounded counts in a permitted target when testing actual clicks. Default F6 starts/stops, F7 captures when requested, and F8 stops.

![Persian background choices](docs/screenshots/background-fa.png)

CPS is a target, not a guarantee on every device. Use only where permitted. The foreground lock, F8 and watchdog provide safeguards, not an absolute OS sandbox. The tool does not bypass anti-cheat, elevated applications or other restrictions.

## Build from source
Windows x64, Rust stable 1.94+, MSVC build tools, Node.js and WebView2.
```powershell
npm ci
npm test
cargo test --manifest-path engine/Cargo.toml --features serde --locked
cargo build --release --locked --manifest-path src-tauri/Cargo.toml
npm run tauri build -- --bundles nsis
```
See [security policy](SECURITY.md), [test report](TEST-REPORT.md), [release checklist](RELEASE-CHECKLIST.md) and [third-party notices](THIRD-PARTY-NOTICES.md). CI configuration is included; do not infer a successful hosted CI run from local test results.

Released application code: MIT. Third-party components and fonts remain under their respective licenses.
