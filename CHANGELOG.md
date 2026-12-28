# 1.6.4 Stable

- Promote the tested 1.6.4 application source with a GitHub-hosted release build, SHA-256 checksums and build provenance. Windows binaries remain unsigned; the RC is unchanged.

# 1.6.4 RC

- Windows high-rate scheduling now uses a private, cancellable high-resolution timer for short running waits, with automatic safe fallback. No global timer or thread-priority changes.
- Deferred point-marker WebView creation; destroy after preview/cancellation instead of keeping an invisible WebView alive from startup.
- Add Rust exact-lock advisory check and fail-closed regression tests to Windows CI; exclude private/raw QA and generated artifacts from Git.
- Build the release installer with the explicit English fallback string for the inherited NSIS spelling issue.
- Include MIT and verified third-party license notices and corresponding MPL sources.

# 1.6.3 RC

- Unified the fixed-point and custom-photo cards: equal action sizes, clear stacked status, consistent insets and disclosure target.
- Retained a compact photo-mode gallery so the photo adjustments fit at 120%.

# 1.6.2 - Select alignment, glass depth and backdrop gallery candidate
- Fixed the actual select icon and selected text alignment: explicit flex centering, fixed-size masked chevron, logical RTL/LTR position, keyboard and native themed picker preserved. Older WebView2 receives the existing native fallback.
- Backdrop dropdown plus six synchronized visual cards. Real background and preview share art: theme ambient, mist/clouds, lagoon/waves, dusk/horizon, graphite/weave, plain; custom photo and bounded adjustment controls remain local.
- Refined glass material depth via recessed controls, rim highlights, a machined telemetry bezel and subtle layered shadows; 220 ms page entrance and decorative thumbnail motion, no moving hit targets or continuous effects. Motion toggle and OS reduced-motion honored.
- New pixel-marker regression measures chevron center and selected text ink across languages, fonts, scaling and themes; opens actual native pickers and validates 120% real Windows UI. Public release gates unchanged.

# 1.6.1 - Material and control polish candidate
- Theme-aware HTML select pickers on modern WebView2, matching rounded cards, hover, selection and keyboard navigation. Older engines retain their native fallback.
- Explicit plus/minus controls step the displayed rate unit with the same existing bounds; sequence points use a spaced empty state and aligned rows with equal action controls.
- Two Liquid Glass materials, Clear and Tinted; theme setting retained. Local backdrop picker provides Mist, Lagoon, Dusk, Graphite, Plain, theme default and custom image.
- Original vector ClickGlass monogram and multiresolution Windows icon; localized About presentation, safe diagnostics, topmost usage hint and feedback.
- Pin restoration failure now updates preference/UI and reports the error; completed pin keeps accurate live UI even if saving preferences fails.
- More rendered layout/keyboard coverage. No public release or license grant yet.

# 1.6.0 - Interface and local personalization candidate
- Gauge caption lives outside the ring and numeric size follows its ring; session stats reflow on narrower screens. Scrollbars now belong to an inset inner panel rather than the outer rounded card.
- Consistent SVG icons, stable selector cards, reflowed shortcut rows, custom select chevrons, corrected CPS slider even if target needs re-confirmation; no global document scrolling.
- Compact mode replaced by quick pin/unpin (always on top). Grouped settings, restore appearance without deleting profiles/history/photo. New theme/background tabs.
- Local backgrounds: theme default, graphite, ocean or user-selected JPEG/PNG/WebP (5 MiB, static raster only). Bounded decode, resized/re-encoded JPEG, dedicated storage, dim/blur/fit controls; no uploads or remote URLs.
- Local live event log with timestamp, severity, exact safe event key, duplicate coalescing, filter, copy, clear and capped storage; no window titles, coordinates, paths, raw errors, or uploads. Shortcut recording and F6 restore use native input interlock.
- Visual matrix, old regressions and new feature tests. Public release is still subject to clean-machine lifecycle and license/repository approval.

# 1.5.0 - Final feature candidate
- Preserves window-lock intent without persisting volatile native handles. Reloaded locked profiles need a fresh window selection.
- Separate fixed and sequence monitor signatures; legacy or changed-layout points require reconfirmation. Editing shared coordinates also invalidates fixed confirmation.
- Shortcut recording uses the native selection interlock; cancel, timeout, emergency stop and tab departure release it safely. Hidden inactive fields no longer block unrelated modes; Undo enforces the cap of 100 profiles.
- Removes oversized font sample. One scroll area per desktop card, inset themed scrollbar tracks, stable scale relayout and compact telemetry.
- Next-run summary, per-point type/interval/repetition, independent profile import/export, local diagnostics, and About. File dialogs use the same native interlock.
- Public release withheld pending clean Windows install/update/uninstall and license/repository decisions.

# 1.4.3 - Navigation and scrollbar polish (UI candidate)
- Removed tab indicator overshoot that caused transient navigation overflow.
- Native scrollbars now use theme accents, rounded thumbs and no arrow buttons; actual local scrolling remains available.
- Seven previously reported logical findings remain outstanding; do not publish yet.

# 1.4.2 — Fixed desktop shell (layout candidate)
- Entire application shell stays fixed; wheels cannot scroll the root document.
- Primary workspace controls fit; point picker inspector moves below session telemetry in desktop layout; long content scrolls only inside its own region.
- Settings and profile panels use available horizontal space; root scroll tested across 96 combinations.
- Seven logical findings reproduced and documented in AUDIT-FA.md (not fixed in this layout candidate).

# 1.4.1 — Guided tour and native size lock
- Removed the decorative star and dry modal steps.
- Start tutorial now shows 10 contextual spotlights on real controls/pages; next/back/skip and replay. Engine disarmed throughout.
- Native window has exact equal minimum/maximum work-area-adapted client size, non-resizable/non-maximizable styles, and resize correction. Ordinary movement remains possible.
- Verified real drag attempts and title-bar double-click on Windows; full regression suite passed.

# 1.4.0 - Guided setup and protected point selection
- Five bounded preset cards with explicit load confirmation; no automatic start.
- Four-step bilingual first-run guide, skip/replay, in-app practice, disarmed engine during onboarding and confirmation dialogs.
- Bundled Estedad and Vazirmatn only. Legacy font preferences migrated safely.
- Fixed-size startup window adapted to work area; liquid tab selection indicator respects motion preference.
- Native per-monitor selection overlay consumes double-click to register a point; advanced coordinates, F7, timed capture and independent window lock retained.
- Caller validation for native commands and stale overlay cancellation; stable idle rendering and less frequent idle polling.
- Windows CI, dependency checks, release checklist, separate native and simulated verification.
 
# 1.3.0 - Point selection and desktop stability
- Approved mode cards, fixed-point selection, numbered ordered list, manual confirmation, timed fallback, live schematic and real click-through location marker.
- Explicit F7 capture and temporary Escape binding; F8 cancels capture as well as input. Native selection interlock disarms the engine and requires fresh config.
- Windows display geometry/DPI detection, negative coordinates, monitor-bound preflight and layout-change detection; target identity and focus checked at input and during long holds.
- Isolated monitor labels for RTL, fixed toast/capture banner, consistent focus visuals. Existing app themes and profile format preserved.
- No automatic game or application-specific behavior added.

# 1.2.2 - Stable titles and interface copy
- Fixed the root cause of misplaced section titles: native fieldset legends were on the border instead of inside the regular padded section.
- Unified heading spacing (12 px to section top, 8 px to controls), removed duplicate test-lab description, and simplified labels and Persian/English interface text.
- Improved compound rate field focus ring. No Rust engine behavior changes.
- The proposed visual point selector and numbered point manager are separate design concepts, not implemented in this release.

# 1.2.1
- Removed the redundant offline/privacy/admin footer line in both locales; version remains. No engine or settings change.

# 1.2.0 - Liquid Glass
- Added a sixth theme with layered translucent glass, refracted light, and a mini-dashboard theme gallery.
- Persian Vazir default; bundled Vazirmatn and Estedad, local Yekan Bakh, Morabba and Pinar, plus system font. Immediate typography preview.
- Shared control height and radius; equal-sized command buttons across RTL/LTR and viewport widths.
- Motion preference, improved label contrast, responsive gallery, persisted appearance preferences in validated backups.
- Existing Rust engine retained; old release folders preserved.

# 1.1.0 â€” Obsidian Glass
- Rust revision-safe configuration, watchdog, cancellable long gestures, Pause/Resume, reset, session results.
- Target-window guard, multiple fixed points, adjustable units, hold and double gap, capture and custom shortcuts.
- Bilingual Command Deck with five themes, compact layout, history, profiles, JSON backup, test simulation, optional topmost/tray controls.
- v1.0 executable remains unchanged.
