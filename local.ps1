# Lance un script en local avec uv (installe tout seul ses dépendances), avec la config de projet.env.
param([Parameter(Mandatory = $true)][string]$Script)
Set-Location $PSScriptRoot
Get-Content projet.env | Where-Object { $_ -match '^\s*([A-Z_]+)\s*=\s*(.*)$' } | ForEach-Object { Set-Item "env:$($matches[1])" $matches[2].Trim() }
& .\.venv\Scripts\uv.exe run $Script
