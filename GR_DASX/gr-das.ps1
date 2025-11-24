[CmdletBinding()]
param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Args
)

$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPath = Join-Path $here "venv"
$pythonExe = Join-Path $venvPath "Scripts" "python.exe"

if (-not (Test-Path $pythonExe)) {
    Write-Error "Virtual environment not found. Run .\setup.ps1 first."
    exit 1
}

& $pythonExe "-m" "gr_das.cli.app" @Args
