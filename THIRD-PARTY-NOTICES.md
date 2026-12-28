# Third-party notices — ClickGlass 1.6.4

The application MIT license does not relicense third-party packages. This inventory comes from the locked Windows x64 Cargo dependency graph, including build and proc-macro dependencies conservatively; not every listed crate is necessarily linked. License and notice texts are in [THIRD-PARTY-LICENSES.txt](THIRD-PARTY-LICENSES.txt). For published crates without a standalone file, source notices were retrieved from exact upstream git revisions; selectors carries MPL headers and the MPL-2.0 standard text is included. Corresponding MPL source archives are unmodified registry artifacts matching Cargo.lock.

## Fonts and installer

- Estedad: [SIL OFL 1.1](frontend/assets/OFL.txt); Vazirmatn: [SIL OFL 1.1](frontend/assets/Vazirmatn-OFL.txt). Original font attribution retained.
- NSIS 3.13 and nsis_tauri_utils 0.6.1: license texts from the installed build tools are included.
- Microsoft WebView2 Runtime and loader are subject to Microsoft's independent distribution terms. Microsoft describes [static loader distribution](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/static) and [runtime distribution](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution). The program requires the Runtime separately; installer may download it if missing. The exact x64 static loader was byte-matched against official SDK 1.0.3800.47. That SDK’s original license and notices are included in third-party/WebView2-SDK-1.0.3800.47/. The runtime is obtained separately from Microsoft.
- Node dependencies are development tools installed separately from package-lock.json; node_modules are not redistributed.

## MPL-2.0 corresponding source

| Package | Included exact package source | SHA-256 (Cargo.lock) | Public source |
|---|---|---|---|
| cssparser 0.38.0 | [Source package](third-party/mpl-source/cssparser-0.38.0.crate) | `11119743ad110e8c1bdccd930d7f5c30c99e5fc76a7b63ec9807e84eef0c5f59` | [Crates.io](https://crates.io/api/v1/crates/cssparser/0.38.0/download) |
| cssparser-macros 0.7.1 | [Source package](third-party/mpl-source/cssparser-macros-0.7.1.crate) | `d045de693cb712d0b22c6a64be5b953f67b3ce00ab5ad3dd5d8b441886ab8e1a` | [Crates.io](https://crates.io/api/v1/crates/cssparser-macros/0.7.1/download) |
| dtoa-short 0.3.5 | [Source package](third-party/mpl-source/dtoa-short-0.3.5.crate) | `cd1511a7b6a56299bd043a9c167a6d2bfb37bf84a6dfceaba651168adfb43c87` | [Crates.io](https://crates.io/api/v1/crates/dtoa-short/0.3.5/download) |
| option-ext 0.2.0 | [Source package](third-party/mpl-source/option-ext-0.2.0.crate) | `04744f49eae99ab78e0d5c0b603ab218f515ea8cfe5a456d7629ad883a3b6e7d` | [Crates.io](https://crates.io/api/v1/crates/option-ext/0.2.0/download) |
| selectors 0.41.0 | [Source package](third-party/mpl-source/selectors-0.41.0.crate) | `8322aebea94a6cc288ff884e8a49bdbceef60206c400c6c46d22e62fc4fd91a6` | [Crates.io](https://crates.io/api/v1/crates/selectors/0.41.0/download) |

All five exact archives contain corresponding package code and original headers. The combined license file includes MPL 2.0. See [MPL 2.0](https://www.mozilla.org/MPL/2.0/).

## Windows-target Rust package inventory (238 registry packages)

| Registry package/version | Declared license | Preserved license/notice material |
|---|---|---|
| [adler2 2.0.1](https://crates.io/api/v1/crates/adler2/2.0.1/download) | 0BSD OR MIT OR Apache-2.0 | LICENSE-0BSD, LICENSE-APACHE, LICENSE-MIT |
| [adler32furious 0.1.2](https://crates.io/api/v1/crates/adler32furious/0.1.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [aho-corasick 1.1.5](https://crates.io/api/v1/crates/aho-corasick/1.1.5/download) | Unlicense OR MIT | COPYING, LICENSE-MIT, UNLICENSE |
| [alloc-no-stdlib 3.0.0](https://crates.io/api/v1/crates/alloc-no-stdlib/3.0.0/download) | BSD-3-Clause | LICENSE |
| [alloc-stdlib 0.3.0](https://crates.io/api/v1/crates/alloc-stdlib/0.3.0/download) | BSD-3-Clause | exact upstream alloc-stdlib-LICENSE |
| [anyhow 1.0.105](https://crates.io/api/v1/crates/anyhow/1.0.105/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [autocfg 1.5.2](https://crates.io/api/v1/crates/autocfg/1.5.2/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [base64 0.23.1](https://crates.io/api/v1/crates/base64/0.23.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [bit-set 0.11.1](https://crates.io/api/v1/crates/bit-set/0.11.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [bit-vec 0.10.2](https://crates.io/api/v1/crates/bit-vec/0.10.2/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [bitflags 2.13.2](https://crates.io/api/v1/crates/bitflags/2.13.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [block-buffer 0.12.3](https://crates.io/api/v1/crates/block-buffer/0.12.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [brotli 9.1.6](https://crates.io/api/v1/crates/brotli/9.1.6/download) | BSD-3-Clause AND MIT | LICENSE.BSD-3-Clause, LICENSE.MIT |
| [brotli-decompressor 6.4.2](https://crates.io/api/v1/crates/brotli-decompressor/6.4.2/download) | BSD-3-Clause/MIT | LICENSE |
| [byteorder 1.5.1](https://crates.io/api/v1/crates/byteorder/1.5.1/download) | Unlicense OR MIT | COPYING, LICENSE-MIT, UNLICENSE |
| [bytes 1.12.2](https://crates.io/api/v1/crates/bytes/1.12.2/download) | MIT | LICENSE |
| [camino 1.2.6](https://crates.io/api/v1/crates/camino/1.2.6/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [cargo-platform 0.3.5](https://crates.io/api/v1/crates/cargo-platform/0.3.5/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [cargo_metadata 0.23.1](https://crates.io/api/v1/crates/cargo_metadata/0.23.1/download) | MIT | LICENSE-MIT |
| [cargo_toml 1.0.1](https://crates.io/api/v1/crates/cargo_toml/1.0.1/download) | Apache-2.0 OR MIT | LICENSE |
| [cc 1.16.0](https://crates.io/api/v1/crates/cc/1.16.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [cfb 0.14.0](https://crates.io/api/v1/crates/cfb/0.14.0/download) | MIT | LICENSE |
| [cfg-if 1.0.5](https://crates.io/api/v1/crates/cfg-if/1.0.5/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [const-oid 0.10.3](https://crates.io/api/v1/crates/const-oid/0.10.3/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [cookie 0.18.4](https://crates.io/api/v1/crates/cookie/0.18.4/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [cpufeatures 0.3.2](https://crates.io/api/v1/crates/cpufeatures/0.3.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [crc32fast 1.5.6](https://crates.io/api/v1/crates/crc32fast/1.5.6/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [crossbeam-channel 0.5.17](https://crates.io/api/v1/crates/crossbeam-channel/0.5.17/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT, LICENSE-THIRD-PARTY |
| [crossbeam-utils 0.8.23](https://crates.io/api/v1/crates/crossbeam-utils/0.8.23/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [crypto-common 0.2.2](https://crates.io/api/v1/crates/crypto-common/0.2.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [cssparser 0.38.0](https://crates.io/api/v1/crates/cssparser/0.38.0/download) | MPL-2.0 | LICENSE |
| [cssparser-macros 0.7.1](https://crates.io/api/v1/crates/cssparser-macros/0.7.1/download) | MPL-2.0 | LICENSE |
| [ctor 1.0.15](https://crates.io/api/v1/crates/ctor/1.0.15/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [darling 0.24.1](https://crates.io/api/v1/crates/darling/0.24.1/download) | MIT | LICENSE |
| [darling_core 0.24.1](https://crates.io/api/v1/crates/darling_core/0.24.1/download) | MIT | LICENSE |
| [darling_macro 0.24.1](https://crates.io/api/v1/crates/darling_macro/0.24.1/download) | MIT | LICENSE |
| [deranged 0.5.9](https://crates.io/api/v1/crates/deranged/0.5.9/download) | MIT OR Apache-2.0 | LICENSE-Apache, LICENSE-MIT |
| [derive_more 2.1.1](https://crates.io/api/v1/crates/derive_more/2.1.1/download) | MIT | LICENSE |
| [derive_more-impl 2.1.1](https://crates.io/api/v1/crates/derive_more-impl/2.1.1/download) | MIT | LICENSE |
| [digest 0.11.3](https://crates.io/api/v1/crates/digest/0.11.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [dirs 7.0.0](https://crates.io/api/v1/crates/dirs/7.0.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [dirs-sys 0.5.0](https://crates.io/api/v1/crates/dirs-sys/0.5.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [displaydoc 0.2.7](https://crates.io/api/v1/crates/displaydoc/0.2.7/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [dom_query 0.30.1](https://crates.io/api/v1/crates/dom_query/0.30.1/download) | MIT | LICENSE |
| [dpi 0.1.2](https://crates.io/api/v1/crates/dpi/0.1.2/download) | Apache-2.0 AND MIT | LICENSE, LICENSE-LIBM-MIT |
| [dtoa 1.0.11](https://crates.io/api/v1/crates/dtoa/1.0.11/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [dtoa-short 0.3.5](https://crates.io/api/v1/crates/dtoa-short/0.3.5/download) | MPL-2.0 | LICENSE |
| [dunce 1.0.5](https://crates.io/api/v1/crates/dunce/1.0.5/download) | CC0-1.0 OR MIT-0 OR Apache-2.0 | LICENSE |
| [dyn-clone 1.0.20](https://crates.io/api/v1/crates/dyn-clone/1.0.20/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [embed-resource 3.0.12](https://crates.io/api/v1/crates/embed-resource/3.0.12/download) | MIT | LICENSE |
| [equivalent 1.0.3](https://crates.io/api/v1/crates/equivalent/1.0.3/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [erased-serde 0.4.12](https://crates.io/api/v1/crates/erased-serde/0.4.12/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [fastrand 2.5.0](https://crates.io/api/v1/crates/fastrand/2.5.0/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [fdeflate 0.3.7](https://crates.io/api/v1/crates/fdeflate/0.3.7/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [find-msvc-tools 0.1.18](https://crates.io/api/v1/crates/find-msvc-tools/0.1.18/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [flate2 1.2.0](https://crates.io/api/v1/crates/flate2/1.2.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [fnv 1.0.7](https://crates.io/api/v1/crates/fnv/1.0.7/download) | Apache-2.0 / MIT | LICENSE-APACHE, LICENSE-MIT |
| [foldhash 0.2.0](https://crates.io/api/v1/crates/foldhash/0.2.0/download) | Zlib | LICENSE |
| [form_urlencoded 1.2.3](https://crates.io/api/v1/crates/form_urlencoded/1.2.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [getrandom 0.3.4](https://crates.io/api/v1/crates/getrandom/0.3.4/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [getrandom 0.4.4](https://crates.io/api/v1/crates/getrandom/0.4.4/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [glob 0.3.4](https://crates.io/api/v1/crates/glob/0.3.4/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [global-hotkey 0.8.0](https://crates.io/api/v1/crates/global-hotkey/0.8.0/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT, LICENSE.spdx |
| [hashbrown 0.12.3](https://crates.io/api/v1/crates/hashbrown/0.12.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [hashbrown 0.17.2](https://crates.io/api/v1/crates/hashbrown/0.17.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [heck 0.5.0](https://crates.io/api/v1/crates/heck/0.5.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [html5ever 0.40.1](https://crates.io/api/v1/crates/html5ever/0.40.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [http 1.6.0](https://crates.io/api/v1/crates/http/1.6.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [hybrid-array 0.4.16](https://crates.io/api/v1/crates/hybrid-array/0.4.16/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [ico 0.6.0](https://crates.io/api/v1/crates/ico/0.6.0/download) | MIT | LICENSE |
| [icu_collections 2.4.0](https://crates.io/api/v1/crates/icu_collections/2.4.0/download) | Unicode-3.0 | LICENSE |
| [icu_locale_core 2.4.0](https://crates.io/api/v1/crates/icu_locale_core/2.4.0/download) | Unicode-3.0 | LICENSE |
| [icu_normalizer 2.4.0](https://crates.io/api/v1/crates/icu_normalizer/2.4.0/download) | Unicode-3.0 | LICENSE |
| [icu_normalizer_data 2.4.0](https://crates.io/api/v1/crates/icu_normalizer_data/2.4.0/download) | Unicode-3.0 | LICENSE |
| [icu_properties 2.4.0](https://crates.io/api/v1/crates/icu_properties/2.4.0/download) | Unicode-3.0 | LICENSE |
| [icu_properties_data 2.4.0](https://crates.io/api/v1/crates/icu_properties_data/2.4.0/download) | Unicode-3.0 | LICENSE |
| [icu_provider 2.4.0](https://crates.io/api/v1/crates/icu_provider/2.4.0/download) | Unicode-3.0 | LICENSE |
| [ident_case 1.0.1](https://crates.io/api/v1/crates/ident_case/1.0.1/download) | MIT/Apache-2.0 | LICENSE |
| [idna 1.1.0](https://crates.io/api/v1/crates/idna/1.1.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [idna_adapter 1.2.2](https://crates.io/api/v1/crates/idna_adapter/1.2.2/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [indexmap 1.9.3](https://crates.io/api/v1/crates/indexmap/1.9.3/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [indexmap 2.15.0](https://crates.io/api/v1/crates/indexmap/2.15.0/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [infer 0.22.0](https://crates.io/api/v1/crates/infer/0.22.0/download) | MIT | LICENSE |
| [itoa 1.0.19](https://crates.io/api/v1/crates/itoa/1.0.19/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [json-patch 5.0.0](https://crates.io/api/v1/crates/json-patch/5.0.0/download) | MIT/Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [jsonptr 0.8.2](https://crates.io/api/v1/crates/jsonptr/0.8.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [keyboard-types 0.7.0](https://crates.io/api/v1/crates/keyboard-types/0.7.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [keyboard-types 0.8.3](https://crates.io/api/v1/crates/keyboard-types/0.8.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [libc 0.2.192](https://crates.io/api/v1/crates/libc/0.2.192/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [litemap 0.8.3](https://crates.io/api/v1/crates/litemap/0.8.3/download) | Unicode-3.0 | LICENSE |
| [lock_api 0.4.14](https://crates.io/api/v1/crates/lock_api/0.4.14/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [log 0.4.35](https://crates.io/api/v1/crates/log/0.4.35/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [markup5ever 0.40.0](https://crates.io/api/v1/crates/markup5ever/0.40.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [memchr 2.8.4](https://crates.io/api/v1/crates/memchr/2.8.4/download) | Unlicense OR MIT | COPYING, LICENSE-MIT, UNLICENSE |
| [mime 0.3.18](https://crates.io/api/v1/crates/mime/0.3.18/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [miniz_oxide 0.8.9](https://crates.io/api/v1/crates/miniz_oxide/0.8.9/download) | MIT OR Zlib OR Apache-2.0 | LICENSE, LICENSE-APACHE.md, LICENSE-MIT.md, LICENSE-ZLIB.md |
| [miniz_oxide 0.9.1](https://crates.io/api/v1/crates/miniz_oxide/0.9.1/download) | MIT OR Zlib OR Apache-2.0 | LICENSE, LICENSE-APACHE.md, LICENSE-MIT.md, LICENSE-ZLIB.md |
| [mio 1.2.6](https://crates.io/api/v1/crates/mio/1.2.6/download) | MIT | LICENSE |
| [muda 0.22.3](https://crates.io/api/v1/crates/muda/0.22.3/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT, LICENSE.spdx |
| [new_debug_unreachable 1.0.6](https://crates.io/api/v1/crates/new_debug_unreachable/1.0.6/download) | MIT | LICENSE-MIT |
| [num-conv 0.2.2](https://crates.io/api/v1/crates/num-conv/0.2.2/download) | MIT OR Apache-2.0 | LICENSE-Apache, LICENSE-MIT |
| [once_cell 1.21.4](https://crates.io/api/v1/crates/once_cell/1.21.4/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [option-ext 0.2.0](https://crates.io/api/v1/crates/option-ext/0.2.0/download) | MPL-2.0 | LICENSE.txt |
| [parking_lot 0.12.5](https://crates.io/api/v1/crates/parking_lot/0.12.5/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [parking_lot_core 0.9.12](https://crates.io/api/v1/crates/parking_lot_core/0.9.12/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [percent-encoding 2.3.2](https://crates.io/api/v1/crates/percent-encoding/2.3.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [phf 0.14.0](https://crates.io/api/v1/crates/phf/0.14.0/download) | MIT | LICENSE |
| [phf_codegen 0.14.0](https://crates.io/api/v1/crates/phf_codegen/0.14.0/download) | MIT | LICENSE |
| [phf_generator 0.14.0](https://crates.io/api/v1/crates/phf_generator/0.14.0/download) | MIT | LICENSE |
| [phf_macros 0.14.0](https://crates.io/api/v1/crates/phf_macros/0.14.0/download) | MIT | LICENSE |
| [phf_shared 0.14.0](https://crates.io/api/v1/crates/phf_shared/0.14.0/download) | MIT | LICENSE |
| [pin-project-lite 0.2.19](https://crates.io/api/v1/crates/pin-project-lite/0.2.19/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [plist 1.11.0](https://crates.io/api/v1/crates/plist/1.11.0/download) | MIT | LICENCE |
| [png 0.18.1](https://crates.io/api/v1/crates/png/0.18.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [potential_utf 0.1.6](https://crates.io/api/v1/crates/potential_utf/0.1.6/download) | Unicode-3.0 | LICENSE |
| [powerfmt 0.2.1](https://crates.io/api/v1/crates/powerfmt/0.2.1/download) | MIT OR Apache-2.0 | LICENSE-Apache, LICENSE-MIT |
| [precomputed-hash 0.1.1](https://crates.io/api/v1/crates/precomputed-hash/0.1.1/download) | MIT | LICENSE |
| [proc-macro2 1.0.113](https://crates.io/api/v1/crates/proc-macro2/1.0.113/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [quick-xml 0.42.0](https://crates.io/api/v1/crates/quick-xml/0.42.0/download) | MIT | LICENSE-MIT.md |
| [quote 1.0.47](https://crates.io/api/v1/crates/quote/1.0.47/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [raw-window-handle 0.6.2](https://crates.io/api/v1/crates/raw-window-handle/0.6.2/download) | MIT OR Apache-2.0 OR Zlib | LICENSE-APACHE.md, LICENSE-MIT.md, LICENSE-ZLIB.md |
| [regex 1.13.2](https://crates.io/api/v1/crates/regex/1.13.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [regex-automata 0.4.19](https://crates.io/api/v1/crates/regex-automata/0.4.19/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [regex-syntax 0.8.12](https://crates.io/api/v1/crates/regex-syntax/0.8.12/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [rfd 0.18.0](https://crates.io/api/v1/crates/rfd/0.18.0/download) | MIT | LICENSE |
| [rustc-hash 2.1.5](https://crates.io/api/v1/crates/rustc-hash/2.1.5/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [rustc_version 0.4.1](https://crates.io/api/v1/crates/rustc_version/0.4.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [same-file 1.0.6](https://crates.io/api/v1/crates/same-file/1.0.6/download) | Unlicense/MIT | COPYING, LICENSE-MIT, UNLICENSE |
| [schemars 0.8.22](https://crates.io/api/v1/crates/schemars/0.8.22/download) | MIT | LICENSE |
| [schemars_derive 0.8.22](https://crates.io/api/v1/crates/schemars_derive/0.8.22/download) | MIT | LICENSE |
| [scopeguard 1.2.0](https://crates.io/api/v1/crates/scopeguard/1.2.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [selectors 0.41.0](https://crates.io/api/v1/crates/selectors/0.41.0/download) | MPL-2.0 | MPL-2.0 standard text + exact source headers |
| [semver 1.0.28](https://crates.io/api/v1/crates/semver/1.0.28/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde 1.0.230](https://crates.io/api/v1/crates/serde/1.0.230/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde-untagged 0.1.9](https://crates.io/api/v1/crates/serde-untagged/0.1.9/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_core 1.0.230](https://crates.io/api/v1/crates/serde_core/1.0.230/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_derive 1.0.230](https://crates.io/api/v1/crates/serde_derive/1.0.230/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_derive_internals 0.29.1](https://crates.io/api/v1/crates/serde_derive_internals/0.29.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_json 1.0.157](https://crates.io/api/v1/crates/serde_json/1.0.157/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_repr 0.1.21](https://crates.io/api/v1/crates/serde_repr/0.1.21/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_spanned 1.1.3](https://crates.io/api/v1/crates/serde_spanned/1.1.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_with 3.25.0](https://crates.io/api/v1/crates/serde_with/3.25.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serde_with_macros 3.25.0](https://crates.io/api/v1/crates/serde_with_macros/3.25.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serialize-to-javascript 0.1.2](https://crates.io/api/v1/crates/serialize-to-javascript/0.1.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [serialize-to-javascript-impl 0.1.2](https://crates.io/api/v1/crates/serialize-to-javascript-impl/0.1.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [servo_arc 0.5.0](https://crates.io/api/v1/crates/servo_arc/0.5.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [sha2 0.11.3](https://crates.io/api/v1/crates/sha2/0.11.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [shlex 2.0.1](https://crates.io/api/v1/crates/shlex/2.0.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [simd-adler32 0.3.10](https://crates.io/api/v1/crates/simd-adler32/0.3.10/download) | MIT | LICENSE.md |
| [siphasher 1.0.6](https://crates.io/api/v1/crates/siphasher/1.0.6/download) | MIT OR Apache-2.0 | COPYING, LICENSE-APACHE, LICENSE-MIT |
| [sirocco 0.4.3](https://crates.io/api/v1/crates/sirocco/0.4.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [smallvec 1.16.7](https://crates.io/api/v1/crates/smallvec/1.16.7/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [socket2 0.6.7](https://crates.io/api/v1/crates/socket2/0.6.7/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [stable_deref_trait 1.2.1](https://crates.io/api/v1/crates/stable_deref_trait/1.2.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [static_vcruntime 3.0.0](https://crates.io/api/v1/crates/static_vcruntime/3.0.0/download) | MIT OR Apache-2.0 OR Zlib | LICENSE, LICENSE-APACHE, LICENSE-MIT, LICENSE-ZLIB |
| [string_cache 0.11.0](https://crates.io/api/v1/crates/string_cache/0.11.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [string_cache_codegen 0.11.2](https://crates.io/api/v1/crates/string_cache_codegen/0.11.2/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [strsim 0.11.1](https://crates.io/api/v1/crates/strsim/0.11.1/download) | MIT | LICENSE |
| [syn 2.0.119](https://crates.io/api/v1/crates/syn/2.0.119/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [syn 3.0.12](https://crates.io/api/v1/crates/syn/3.0.12/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [synstructure 0.14.0](https://crates.io/api/v1/crates/synstructure/0.14.0/download) | MIT | LICENSE |
| [tao 0.38.0](https://crates.io/api/v1/crates/tao/0.38.0/download) | Apache-2.0 | LICENSE, LICENSE.spdx |
| [tauri 2.13.1](https://crates.io/api/v1/crates/tauri/2.13.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-build 2.8.1](https://crates.io/api/v1/crates/tauri-build/2.8.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-codegen 2.8.1](https://crates.io/api/v1/crates/tauri-codegen/2.8.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-macros 2.8.1](https://crates.io/api/v1/crates/tauri-macros/2.8.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-plugin 2.8.1](https://crates.io/api/v1/crates/tauri-plugin/2.8.1/download) | Apache-2.0 OR MIT | exact upstream tauri-plugin-LICENSE-MIT, exact upstream tauri-plugin-LICENSE-APACHE-2.0 |
| [tauri-plugin-dialog 2.9.0](https://crates.io/api/v1/crates/tauri-plugin-dialog/2.9.0/download) | Apache-2.0 OR MIT | LICENSE.spdx, LICENSE_APACHE-2.0, LICENSE_MIT |
| [tauri-plugin-fs 2.8.0](https://crates.io/api/v1/crates/tauri-plugin-fs/2.8.0/download) | Apache-2.0 OR MIT | LICENSE.spdx, LICENSE_APACHE-2.0, LICENSE_MIT |
| [tauri-plugin-global-shortcut 2.4.1](https://crates.io/api/v1/crates/tauri-plugin-global-shortcut/2.4.1/download) | Apache-2.0 OR MIT | LICENSE.spdx, LICENSE_APACHE-2.0, LICENSE_MIT |
| [tauri-runtime 2.13.1](https://crates.io/api/v1/crates/tauri-runtime/2.13.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-runtime-wry 2.14.0](https://crates.io/api/v1/crates/tauri-runtime-wry/2.14.0/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-utils 2.11.1](https://crates.io/api/v1/crates/tauri-utils/2.11.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE-2.0, LICENSE-MIT |
| [tauri-winres 0.3.7](https://crates.io/api/v1/crates/tauri-winres/0.3.7/download) | MIT | LICENSE |
| [tendril 0.5.1](https://crates.io/api/v1/crates/tendril/0.5.1/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [thiserror 2.0.27](https://crates.io/api/v1/crates/thiserror/2.0.27/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [thiserror-impl 2.0.27](https://crates.io/api/v1/crates/thiserror-impl/2.0.27/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [time 0.3.55](https://crates.io/api/v1/crates/time/0.3.55/download) | MIT OR Apache-2.0 | LICENSE-Apache, LICENSE-MIT |
| [time-core 0.1.9](https://crates.io/api/v1/crates/time-core/0.1.9/download) | MIT OR Apache-2.0 | LICENSE-Apache, LICENSE-MIT |
| [time-macros 0.2.32](https://crates.io/api/v1/crates/time-macros/0.2.32/download) | MIT OR Apache-2.0 | LICENSE-Apache, LICENSE-MIT |
| [tinystr 0.8.5](https://crates.io/api/v1/crates/tinystr/0.8.5/download) | Unicode-3.0 | LICENSE |
| [tokio 1.55.1](https://crates.io/api/v1/crates/tokio/1.55.1/download) | MIT | LICENSE |
| [toml 1.2.3+spec-1.1.0](https://crates.io/api/v1/crates/toml/1.2.3+spec-1.1.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [toml_datetime 1.1.3+spec-1.1.0](https://crates.io/api/v1/crates/toml_datetime/1.1.3+spec-1.1.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [toml_parser 1.1.7+spec-1.1.0](https://crates.io/api/v1/crates/toml_parser/1.1.7+spec-1.1.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [toml_writer 1.2.0+spec-1.1.0](https://crates.io/api/v1/crates/toml_writer/1.2.0+spec-1.1.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [tray-icon 0.27.0](https://crates.io/api/v1/crates/tray-icon/0.27.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT, LICENSE.spdx |
| [typeid 1.0.3](https://crates.io/api/v1/crates/typeid/1.0.3/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [typenum 1.20.1](https://crates.io/api/v1/crates/typenum/1.20.1/download) | MIT OR Apache-2.0 | LICENSE, LICENSE-APACHE, LICENSE-MIT |
| [unicode-ident 1.0.27](https://crates.io/api/v1/crates/unicode-ident/1.0.27/download) | (MIT OR Apache-2.0) AND Unicode-3.0 | LICENSE-APACHE, LICENSE-MIT, LICENSE-UNICODE |
| [unicode-segmentation 1.14.0](https://crates.io/api/v1/crates/unicode-segmentation/1.14.0/download) | MIT OR Apache-2.0 | COPYRIGHT, LICENSE-APACHE, LICENSE-MIT |
| [url 2.5.9](https://crates.io/api/v1/crates/url/2.5.9/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [urlpattern 0.6.0](https://crates.io/api/v1/crates/urlpattern/0.6.0/download) | MIT | LICENSE |
| [utf8_iter 1.1.0](https://crates.io/api/v1/crates/utf8_iter/1.1.0/download) | Apache-2.0 OR MIT | COPYRIGHT, LICENSE-APACHE, LICENSE-MIT |
| [utf_types 1.0.0](https://crates.io/api/v1/crates/utf_types/1.0.0/download) | Apache-2.0 OR MIT | COPYRIGHT, LICENSE-APACHE, LICENSE-MIT |
| [uuid 1.30.0](https://crates.io/api/v1/crates/uuid/1.30.0/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT |
| [version_check 0.9.5](https://crates.io/api/v1/crates/version_check/0.9.5/download) | MIT/Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [vswhom 0.1.0](https://crates.io/api/v1/crates/vswhom/0.1.0/download) | MIT | LICENSE |
| [vswhom-sys 0.1.3](https://crates.io/api/v1/crates/vswhom-sys/0.1.3/download) | MIT | LICENSE |
| [walkdir 2.5.1](https://crates.io/api/v1/crates/walkdir/2.5.1/download) | Unlicense/MIT | COPYING, LICENSE-MIT, UNLICENSE |
| [web-time 1.1.0](https://crates.io/api/v1/crates/web-time/1.1.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [web_atoms 0.3.0](https://crates.io/api/v1/crates/web_atoms/0.3.0/download) | MIT OR Apache-2.0 | LICENSE-APACHE, LICENSE-MIT |
| [webview2-com 0.39.1](https://crates.io/api/v1/crates/webview2-com/0.39.1/download) | MIT | exact upstream webview2-com-LICENSE |
| [webview2-com-macros 0.8.1](https://crates.io/api/v1/crates/webview2-com-macros/0.8.1/download) | MIT | exact upstream webview2-com-macros-LICENSE |
| [webview2-com-sys 0.39.1](https://crates.io/api/v1/crates/webview2-com-sys/0.39.1/download) | MIT | exact upstream webview2-com-LICENSE |
| [winapi-util 0.1.11](https://crates.io/api/v1/crates/winapi-util/0.1.11/download) | Unlicense OR MIT | COPYING, LICENSE-MIT, UNLICENSE |
| [window-vibrancy 0.8.1](https://crates.io/api/v1/crates/window-vibrancy/0.8.1/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT, LICENSE.spdx |
| [windows 0.62.2](https://crates.io/api/v1/crates/windows/0.62.2/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-collections 0.3.2](https://crates.io/api/v1/crates/windows-collections/0.3.2/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-core 0.62.2](https://crates.io/api/v1/crates/windows-core/0.62.2/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-future 0.3.2](https://crates.io/api/v1/crates/windows-future/0.3.2/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-implement 0.60.2](https://crates.io/api/v1/crates/windows-implement/0.60.2/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-interface 0.59.3](https://crates.io/api/v1/crates/windows-interface/0.59.3/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-link 0.101.0](https://crates.io/api/v1/crates/windows-link/0.101.0/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-link 0.2.1](https://crates.io/api/v1/crates/windows-link/0.2.1/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-numerics 0.3.1](https://crates.io/api/v1/crates/windows-numerics/0.3.1/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-result 0.4.1](https://crates.io/api/v1/crates/windows-result/0.4.1/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-strings 0.5.1](https://crates.io/api/v1/crates/windows-strings/0.5.1/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-sys 0.101.0](https://crates.io/api/v1/crates/windows-sys/0.101.0/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-sys 0.59.0](https://crates.io/api/v1/crates/windows-sys/0.59.0/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-sys 0.61.2](https://crates.io/api/v1/crates/windows-sys/0.61.2/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-targets 0.52.6](https://crates.io/api/v1/crates/windows-targets/0.52.6/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-threading 0.2.1](https://crates.io/api/v1/crates/windows-threading/0.2.1/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows-version 0.1.7](https://crates.io/api/v1/crates/windows-version/0.1.7/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [windows_x86_64_msvc 0.52.6](https://crates.io/api/v1/crates/windows_x86_64_msvc/0.52.6/download) | MIT OR Apache-2.0 | license-apache-2.0, license-mit |
| [winnow 1.0.5](https://crates.io/api/v1/crates/winnow/1.0.5/download) | MIT | LICENSE-MIT |
| [winreg 0.56.0](https://crates.io/api/v1/crates/winreg/0.56.0/download) | MIT | LICENSE |
| [writeable 0.6.4](https://crates.io/api/v1/crates/writeable/0.6.4/download) | Unicode-3.0 | LICENSE |
| [wry 0.58.2](https://crates.io/api/v1/crates/wry/0.58.2/download) | Apache-2.0 OR MIT | LICENSE-APACHE, LICENSE-MIT, LICENSE.spdx |
| [yoke 0.8.4](https://crates.io/api/v1/crates/yoke/0.8.4/download) | Unicode-3.0 | LICENSE |
| [yoke-derive 0.8.4](https://crates.io/api/v1/crates/yoke-derive/0.8.4/download) | Unicode-3.0 | LICENSE |
| [zerofrom 0.1.8](https://crates.io/api/v1/crates/zerofrom/0.1.8/download) | Unicode-3.0 | LICENSE |
| [zerofrom-derive 0.1.8](https://crates.io/api/v1/crates/zerofrom-derive/0.1.8/download) | Unicode-3.0 | LICENSE |
| [zerotrie 0.2.5](https://crates.io/api/v1/crates/zerotrie/0.2.5/download) | Unicode-3.0 | LICENSE |
| [zerovec 0.11.9](https://crates.io/api/v1/crates/zerovec/0.11.9/download) | Unicode-3.0 | LICENSE |
| [zerovec-derive 0.11.7](https://crates.io/api/v1/crates/zerovec-derive/0.11.7/download) | Unicode-3.0 | LICENSE |
| [zlib-rs 0.6.10](https://crates.io/api/v1/crates/zlib-rs/0.6.10/download) | Zlib | LICENSE |
| [zmij 1.0.23](https://crates.io/api/v1/crates/zmij/1.0.23/download) | MIT | LICENSE-MIT |

This collection supports review; it is not a legal determination or assertion of complete binary redistribution compliance. Confirm distribution requirements before making public assets available.
