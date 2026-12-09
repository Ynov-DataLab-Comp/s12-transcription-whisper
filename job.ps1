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
$a = @("--flavor", $Flavor, "--timeout", $Timeout, "--secrets", "HF_TOKEN",
       "-e", "HF_ORG=$($cfg.HF_ORG)", "-e", "GROUPE=$($cfg.GROUPE)")
if ($cfg.NAMESPACE) { $a += @("--namespace", $cfg.NAMESPACE) }
if ($cfg.RESOURCE_GROUP_ID) { $a += @("--resource-group-id", $cfg.RESOURCE_GROUP_ID, "-e", "RESOURCE_GROUP_ID=$($cfg.RESOURCE_GROUP_ID)") }
elseif ($cfg.NAMESPACE) { Write-Host "RESOURCE_GROUP_ID vide dans projet.env : le job risque d'être refusé (403)." -ForegroundColor Yellow }
# Le job lit le script depuis GitHub (URL brute) : rien n'est envoyé dans le bucket jobs-artifacts de l'orga,
# souvent interdit aux élèves. Il faut donc avoir poussé (git push) la version à lancer.
$chemin = $Script -replace "\\", "/"
$origin = git remote get-url origin 2>$null
$branche = git rev-parse --abbrev-ref HEAD 2>$null
if ($origin -match "github\.com[:/](.+?)(\.git)?$") {
    $repo = $matches[1]
    $nonPousse = "$(git status --porcelain -- $chemin)$(git log "origin/$branche..HEAD" --oneline -- $chemin 2>$null)"
    if ($nonPousse) { Write-Host "Attention : $chemin a des modifications non poussées, le job lance la version GitHub (fais un git push avant)." -ForegroundColor Yellow }
    $url = "https://raw.githubusercontent.com/$repo/$branche/$chemin"
    # hf jobs run + uv run <url> : le CLI n'envoie rien dans le bucket jobs-artifacts de l'orga
    $a = @("jobs", "run") + $a + @("ghcr.io/astral-sh/uv:python3.12-bookworm", "--", "uv", "run", $url)
} else {
    Write-Host "Pas de remote GitHub : envoi du script dans le bucket de l'orga (peut être refusé)." -ForegroundColor Yellow
    $a = @("jobs", "uv", "run") + $a + @($chemin)
}
Write-Host "hf $($a -join ' ')" -ForegroundColor Cyan
& $hf @a
