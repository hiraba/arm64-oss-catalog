[CmdletBinding()]
param([Parameter(Mandatory)][string]$PackageDirectory)

$ErrorActionPreference = 'Stop'
$pandoc = Join-Path (Resolve-Path -LiteralPath $PackageDirectory) 'pandoc.cmd'
$work = Join-Path ([IO.Path]::GetTempPath()) ('pandoc checks ' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $work | Out-Null
Push-Location $work
try {
    $version = & $pandoc --version
    if ($LASTEXITCODE -ne 0 -or $version[0] -ne 'pandoc 3.14') { throw "Unexpected version: $version" }
    $version
    $text = "# ARM64 document`n`nTokyo to Kyoto by **train**.`n"
    [IO.File]::WriteAllText("$work/input text.md", $text)
    & $pandoc 'input text.md' -f markdown -t docx -o 'round trip.docx'
    if ($LASTEXITCODE -ne 0) { throw 'DOCX export failed' }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $docx = [IO.Compression.ZipFile]::OpenRead("$work/round trip.docx")
    try {
        if (!$docx.GetEntry('word/document.xml')) { throw 'DOCX document XML missing' }
    } finally { $docx.Dispose() }
    & $pandoc 'round trip.docx' -f docx -t markdown -o 'round trip.md'
    if ($LASTEXITCODE -ne 0) { throw 'DOCX import failed' }
    $readBack = [IO.File]::ReadAllText("$work/round trip.md")
    if (!$readBack.Contains('# ARM64 document') -or !$readBack.Contains('Tokyo to Kyoto by **train**.')) { throw $readBack }
    Write-Output 'Passed Markdown -> DOCX -> Markdown on Windows ARM64.'
} finally {
    Pop-Location
    Remove-Item -LiteralPath $work -Recurse -Force
}
