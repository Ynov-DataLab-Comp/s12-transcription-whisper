# Lance un script sur un GPU Hugging Face (Jobs), avec la config de projet.env.
# Ex. : .\job.ps1 -Script scripts\02_training.py -Flavor a10g-small -Timeout 2h
param(
    [Parameter(Mandatory = $true)][string]$Script,
    [string]$Flavor = "a10g-small",
    [string]$Timeout = "2h"
)
Set-Location $PSScriptRoot
$cfg = @{}
Get-Content projet.env | Where-Object { $_ -match '^\s*([A-Z_]+)\s*=\s*(.*)$' } | ForEach-Object { $cfg[$matches[1]] = $matches[2].Trim() }
$hf = ".\.venv\Scripts\hf.exe"
$a = @("jobs", "uv", "run", "--flavor", $Flavor, "--timeout", $Timeout, "--secrets", "HF_TOKEN",
       "-e", "HF_ORG=$($cfg.HF_ORG)", "-e", "GROUPE=$($cfg.GROUPE)")
if ($cfg.NAMESPACE) { $a += @("--namespace", $cfg.NAMESPACE) }
if ($cfg.RESOURCE_GROUP_ID) { $a += @("--resource-group-id", $cfg.RESOURCE_GROUP_ID, "-e", "RESOURCE_GROUP_ID=$($cfg.RESOURCE_GROUP_ID)") }
elseif ($cfg.NAMESPACE) { Write-Host "RESOURCE_GROUP_ID vide dans projet.env : le job risque d'être refusé (403)." -ForegroundColor Yellow }
$a += ($Script -replace "\\", "/")
Write-Host "hf $($a -join ' ')" -ForegroundColor Cyan
& $hf @a
