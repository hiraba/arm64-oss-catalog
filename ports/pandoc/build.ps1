# Build Pandoc's WASI module for a Windows ARM64 host with the matching runtime.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$OutputDirectory)

$ErrorActionPreference = 'Stop'
if ([Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString() -ne 'Arm64' -or $env:OS -ne 'Windows_NT') {
    throw 'Run this build on Windows ARM64.'
}

function Get-VerifiedZip($Uri, $Digest, $Destination) {
    $archive = "$Destination.zip"
    Invoke-WebRequest -Uri $Uri -OutFile $archive
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $Digest) {
        throw "Downloaded archive did not match its SHA-256 digest: $Uri"
    }
    Expand-Archive -LiteralPath $archive -DestinationPath $Destination
}

$out = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if (Test-Path -LiteralPath $out) { throw "Choose a new output directory: $out" }
$tmp = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    Get-VerifiedZip 'https://github.com/jgm/pandoc/releases/download/3.14/pandoc-3.14-wasm.zip' '84e1023db1892cfdeb9ee518b8d95e6f6c667bbde7c99f24ec889a2099367ee5' "$tmp/pandoc"
    Get-VerifiedZip 'https://github.com/bytecodealliance/wasmtime/releases/download/v51.0.0/wasmtime-v51.0.0-aarch64-windows.zip' '6f59fea3e69543a24e95ed97de12b1ec3c693e58b261e660ae545c1187254cb9' "$tmp/wasmtime"
    $pandoc = "$tmp/pandoc/pandoc-3.14-wasm"
    $runtime = "$tmp/wasmtime/wasmtime-v51.0.0-aarch64-windows"
    $package = New-Item -ItemType Directory -Path "$tmp/package"
    $runtimeBytes = [IO.File]::ReadAllBytes("$runtime/wasmtime.exe")
    $peOffset = [BitConverter]::ToInt32($runtimeBytes, 60)
    if ([BitConverter]::ToUInt16($runtimeBytes, $peOffset + 4) -ne 0xaa64) { throw 'Expected ARM64 PE runtime' }

    & "$runtime/wasmtime.exe" compile -C cache=n --target aarch64-pc-windows-msvc -o "$package/pandoc.cwasm" "$pandoc/pandoc.wasm"
    if ($LASTEXITCODE -ne 0) { throw "AOT compilation failed ($LASTEXITCODE)" }

    Copy-Item "$runtime/wasmtime.exe", "$pandoc/COPYING.md", "$pandoc/COPYRIGHT", "$PSScriptRoot/pandoc.cmd", "$PSScriptRoot/README.md" -Destination $package
    Copy-Item "$runtime/LICENSE" "$package/WASMTIME-LICENSE"
    # The output is complete before it is moved into the requested location.
    New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null
    Move-Item -LiteralPath $package.FullName -Destination $out
} finally {
    Remove-Item -LiteralPath $tmp -Recurse -Force
}
