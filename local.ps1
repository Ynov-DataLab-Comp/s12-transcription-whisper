# Lance un script en local avec uv (installe tout seul ses dépendances), avec la config de projet.env.
# -Rapide : mode test (petit échantillon, 1 epoch, rien n'est publié), pour vérifier un script avant de payer un GPU
param([Parameter(Mandatory = $true)][string]$Script, [switch]$Rapide)
Set-Location $PSScriptRoot
if ($Rapide) { $env:TEST_RAPIDE = "1" } else { Remove-Item env:TEST_RAPIDE -ErrorAction SilentlyContinue }
Get-Content projet.env | Where-Object { $_ -match '^\s*([A-Z_]+)\s*=\s*(.*)$' } | ForEach-Object { Set-Item "env:$($matches[1])" $matches[2].Trim() }
& .\.venv\Scripts\uv.exe run $Script
