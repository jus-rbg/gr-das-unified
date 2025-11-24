[CmdletBinding()]
param(
    [string]$PythonCommand = "py",
    [string[]]$PythonArgs = @("-3.10"),
    [switch]$NoEditable
)

$ErrorActionPreference = "Stop"

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Split-Path $here
$venvPath = Join-Path $here "venv"
$scriptsPath = Join-Path $venvPath "Scripts"
$pythonExe = Join-Path $scriptsPath "python.exe"
$pipExe = Join-Path $scriptsPath "pip.exe"
$requirementsPath = Join-Path $projectRoot "requirements.txt"

function Invoke-Python {
    param([string[]]$ExtraArgs)
    & $PythonCommand @PythonArgs @ExtraArgs
}

if (-not (Test-Path $requirementsPath)) {
    throw "requirements.txt not found at $requirementsPath"
}

if (-not (Test-Path $venvPath)) {
    Write-Host "Creating virtual environment at $venvPath" -ForegroundColor Cyan
    Invoke-Python @("-m", "venv", $venvPath)
} else {
    Write-Host "Virtual environment already exists at $venvPath" -ForegroundColor Yellow
}

if (-not (Test-Path $pythonExe)) {
    throw "Python executable not found in $scriptsPath. Virtual environment creation may have failed."
}

Write-Host "Upgrading pip" -ForegroundColor Cyan
& $pythonExe "-m" "pip" "install" "--upgrade" "pip"

Write-Host "Installing dependencies from requirements.txt" -ForegroundColor Cyan
& $pythonExe "-m" "pip" "install" "-r" $requirementsPath

if (-not $NoEditable) {
    Write-Host "Installing project in editable mode" -ForegroundColor Cyan
    & $pythonExe "-m" "pip" "install" "-e" $projectRoot
} else {
    Write-Host "Skipping editable install (NoEditable flag set)" -ForegroundColor Yellow
}

Write-Host "GR-DAS Windows environment ready." -ForegroundColor Green
