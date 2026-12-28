$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:Path = "$env:USERPROFILE\.cargo\bin;$env:Path"
cargo test --manifest-path engine/Cargo.toml --features serde --locked
if ($LASTEXITCODE -ne 0) { throw 'Engine tests failed' }
npm test
if ($LASTEXITCODE -ne 0) { throw 'Frontend tests failed' }
cargo build --release --manifest-path src-tauri/Cargo.toml --locked
if ($LASTEXITCODE -ne 0) { throw 'Windows release build failed' }
$binary = Join-Path $PSScriptRoot 'src-tauri\target\release\clickglass.exe'
Get-Item -LiteralPath $binary
Get-FileHash -LiteralPath $binary -Algorithm SHA256
