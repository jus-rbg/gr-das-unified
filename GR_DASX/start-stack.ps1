[CmdletBinding()]
param(
    [switch]$Trainer,
    [switch]$NoApi,
    [ValidateSet('mega', 'starter', 'what-if')]
    [string]$Dashboard = 'mega'
)

$argsList = @("up", "--dashboard", $Dashboard)
if ($Trainer) { $argsList += "--trainer" }
if ($NoApi) { $argsList += "--no-api" }

& "$PSScriptRoot/gr-das.ps1" @argsList
