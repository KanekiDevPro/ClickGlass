# ClickGlass v1.6.4-rc.1

First public release candidate for Windows x64.

- High-resolution cancellable scheduling: 100 CPS target achieved in local isolated and locked-window tests; actual results can vary by device.
- Lazy point-marker window creation and cleanup; approximately 13% lower aggregate RSS in a comparable local test.
- English/Persian UI, Liquid Glass materials, six themes, custom backgrounds, profiles, safe local event log and Test Lab.
- Exact-lock Rust advisory checks, MIT application license and third-party license notices.

Get the Windows x64 archive and extract it before use. It includes the portable executable, optional setup executable, notices and hashes. The files are **unsigned** and may show a Windows reputation warning. Do not disable security protections. Clean Windows 10/11 installation lifecycle, mixed physical DPI/hot-unplug and publisher signing remain unverified. This is a prerelease, not stable.

Default F6 starts/stops and F8 is emergency stop. Use only in permitted applications.
