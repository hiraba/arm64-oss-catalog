# Run from the expanded source bundle in a Visual Studio 2026 ARM64 developer shell.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$WorkDir)

$ErrorActionPreference = "Stop"
$bundle = $PSScriptRoot
$work = [IO.Path]::GetFullPath($WorkDir)
if (Test-Path $work) { throw "Choose a new working directory: $work" }
$null = New-Item -ItemType Directory -Path $work

function Run-Checked([string]$program, [string[]]$arguments) {
    & $program @arguments
    if ($LASTEXITCODE -ne 0) { throw "$program exited with code $LASTEXITCODE" }
}

function Expand-Source([string]$archive, [string]$destination) {
    $null = New-Item -ItemType Directory -Path $destination
    Run-Checked "tar.exe" @("-xf", $archive, "--strip-components", "1", "-C", $destination)
}

$inputs = Get-Content "$bundle/sources.json" -Raw | ConvertFrom-Json
foreach ($line in Get-Content "$bundle/SHA256SUMS") {
    if ($line -notmatch '^([a-f0-9]{64})  (.+)$') { throw "Invalid checksum line: $line" }
    $expected = $Matches[1]
    $path = Join-Path $bundle $Matches[2]
    if ((Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash -ne $expected) {
        throw "Digest mismatch for $path"
    }
}

$src = Join-Path $work "SLADE"
Expand-Source "$bundle/SLADE-3.3.2-source.tar.gz" $src
Run-Checked "git" @("-C", $src, "apply", "$bundle/rebuild/windows-arm64.patch")

# Fetch the repository objects needed by the versioned vcpkg registry.
$vcpkg = Join-Path $work "vcpkg"
Run-Checked "git" @("clone", "--filter=blob:none", "--no-checkout", "https://github.com/microsoft/vcpkg.git", $vcpkg)
Run-Checked "git" @("-C", $vcpkg, "checkout", "--detach", $inputs.vcpkgBaseline)
Run-Checked "$vcpkg/bootstrap-vcpkg.bat" @("-disableMetrics")
$downloadCache = Join-Path $work "downloads"
$null = New-Item -ItemType Directory -Path $downloadCache
Copy-Item "$bundle/vcpkg-downloads/*" $downloadCache
$env:VCPKG_DOWNLOADS = $downloadCache

$build = Join-Path $work "build"
$options = @("-S", $src, "-B", $build, "-G", "Visual Studio 18 2026", "-A", "ARM64",
    "-DCMAKE_TOOLCHAIN_FILE=$vcpkg/scripts/buildsystems/vcpkg.cmake",
    "-DVCPKG_TARGET_TRIPLET=arm64-windows-static",
    "-DVCPKG_OVERLAY_TRIPLETS=$bundle/rebuild/triplets",
    "-DBUILD_WX=ON", "-DGIT_DESCRIPTION=3.3.2-arm64")
foreach ($dep in $inputs.cmakeSources) {
    $extracted = Join-Path $work $dep.name
    Expand-Source "$bundle/cmake-sources/$($dep.filename)" $extracted
    $options += "-DFETCHCONTENT_SOURCE_DIR_$($dep.name.ToUpperInvariant())=$extracted"
}
Run-Checked "cmake" $options
Run-Checked "cmake" @("--build", $build, "--config", "Release", "--parallel", "4")
Write-Output "Editor: $src/dist/Release/SLADE.exe"
Write-Output "Resources: $src/dist/slade.pk3"
