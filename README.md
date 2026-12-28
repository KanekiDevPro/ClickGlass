<p align="center"><img src="frontend/assets/logo.svg" width="88" alt="ClickGlass logo"></p>
<h1 align="center">ClickGlass</h1>
<p align="center">Every click is your call.</p>
<p align="center"><a href="https://github.com/KanekiDevPro/ClickGlass/releases/tag/v1.6.4"><strong>Download for Windows</strong></a> · <a href="README.fa.md">فارسی</a> · <a href="LICENSE">MIT</a></p>

ClickGlass is a local Windows utility for repetitive mouse clicks. Pick where, how often and how long it clicks; stop whenever you need to. The app supports English and Persian, with a Rust engine and a customizable interface.

> **v1.6.4 Stable.** Windows x64 release built in GitHub Actions with verifiable build provenance and SHA-256. The executable and installer are not Authenticode-signed; Windows may show reputation warnings. [Release notes](RELEASE-NOTES.md) · [Verification](TEST-REPORT.md)

## See it in action

[![ClickGlass English interface — animated preview](docs/media/intro-en.gif)](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4-rc.1/ClickGlass-Intro-en.mp4)

[Watch the full introduction (MP4)](https://github.com/KanekiDevPro/ClickGlass/releases/download/v1.6.4-rc.1/ClickGlass-Intro-en.mp4)

## Features

- Single, double and held clicks with the left, right or middle mouse button. Set a target CPS or interval.
- Follow the pointer, choose a fixed location or arrange multiple points. Optionally restrict input to a selected foreground window.
- Run for a set count or duration, or continuously for up to one hour. Set a countdown, pause or resume, and stop using F8.
- Ready-made and saved profiles, local backup and restore, session history, live event log and a guided tour.
- Six themes, Clear and Tinted Liquid Glass, custom local backgrounds, bundled Estedad and Vazirmatn fonts, and 90–120% interface scaling.

## Screenshots

![ClickGlass workspace in English](docs/screenshots/workspace-en.png)

| Themes | Backgrounds |
| :--- | :--- |
| [![English theme settings](docs/screenshots/themes-en.png)](docs/screenshots/themes-en.png) | [![English background settings](docs/screenshots/background-en.png)](docs/screenshots/background-en.png) |

## Download and get started

**Requirements:** Windows 10/11 x64 and the [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

1. Download the [Windows x64 ZIP](https://github.com/KanekiDevPro/ClickGlass/releases/tag/v1.6.4) and extract it completely. Run the portable `ClickGlass.exe` or the optional setup executable.
2. Compare the ZIP hash with SHA256SUMS.txt. To verify its GitHub build provenance, use the command below. The files are unsigned; never disable Windows security protections.
3. Try the Test Lab first. It simulates scheduling without moving the mouse or sending clicks. Then choose a permitted target and start with a small, bounded count.

Verify the downloadable ZIP with [GitHub CLI](https://cli.github.com/):

```powershell
gh attestation verify ClickGlass-v1.6.4-Windows-x64.zip -R KanekiDevPro/ClickGlass --signer-workflow KanekiDevPro/ClickGlass/.github/workflows/stable-windows.yml --source-ref refs/heads/release/v1.6.4 --deny-self-hosted-runners
```

| Shortcut | Action |
| :--- | :--- |
| F6 (default; customizable) | Start / stop |
| F7 | Capture a requested point |
| F8 | Emergency stop |

The app stores settings, profiles, photos and logs on the device; no telemetry or cloud photo upload. Normal operation does not require administrator access. Actual click rate varies by device. Use ClickGlass only where automation is allowed. Foreground lock, the watchdog and F8 are safeguards, not an absolute OS sandbox.

## Build from source

Install Rust stable 1.94 or newer, MSVC Build Tools, Node.js and WebView2 on Windows x64.

```powershell
npm ci
npm test
cargo test --manifest-path engine/Cargo.toml --features serde --locked
cargo build --release --locked --manifest-path src-tauri/Cargo.toml
npm run tauri build -- --bundles nsis
```

## Project

[Release notes](RELEASE-NOTES.md) · [Test report](TEST-REPORT.md) · [Release checklist](RELEASE-CHECKLIST.md) · [Report a bug](https://github.com/KanekiDevPro/ClickGlass/issues) · [Security policy](SECURITY.md) · [Third-party notices](THIRD-PARTY-NOTICES.md)

ClickGlass source code is available under the [MIT license](LICENSE). Bundled fonts and third-party components retain their own licenses.
