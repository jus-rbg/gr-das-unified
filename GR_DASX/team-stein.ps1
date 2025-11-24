[CmdletBinding()]
param(
    [switch]$Replay,
    [string]$Host = "127.0.0.1",
    [int]$Port = 5005,
    [double]$Speed = 10.0,
    [string]$ExportDir
)

$argsList = @("team-stein")
if ($Replay) { $argsList += "--replay" }
$argsList += @("--host", $Host, "--port", $Port, "--speed", $Speed)
if ($ExportDir) {
    $resolved = Resolve-Path -LiteralPath $ExportDir -ErrorAction SilentlyContinue
    if (-not $resolved) {
        New-Item -ItemType Directory -Path $ExportDir -Force | Out-Null
        $resolved = Resolve-Path -LiteralPath $ExportDir
    }
    $argsList += @("--export-dir", $resolved.ProviderPath)
}

& "$PSScriptRoot/gr-das.ps1" @argsList
