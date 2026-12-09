# Setup du projet (Windows). Lancer : powershell -ExecutionPolicy Bypass -File .\setup.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
Write-Host "== Installation du projet ==" -ForegroundColor Green

$py = $null
foreach ($c in @("py", "python")) { if (Get-Command $c -ErrorAction SilentlyContinue) { $py = $c; break } }
if (-not $py) { Write-Host "Python introuvable : winget install Python.Python.3.12" -ForegroundColor Red; exit 1 }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Write-Host "Git introuvable : winget install Git.Git" -ForegroundColor Red; exit 1 }

if (-not (Test-Path ".venv")) { & $py -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install -q --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -q -r requirements-dev.txt
Write-Host "Environnement Python OK (.venv)" -ForegroundColor Green

if (-not (Test-Path ".git")) { git init -b main | Out-Null }

if (Get-Command code -ErrorAction SilentlyContinue) {
    foreach ($e in @("ms-python.python", "ms-vsliveshare.vsliveshare", "github.vscode-pull-request-github")) {
        code --install-extension $e --force | Out-Null
    }
    Write-Host "Extensions VS Code installées" -ForegroundColor Green
} else { Write-Host "Commande 'code' introuvable : installe les extensions recommandées depuis VS Code" -ForegroundColor Yellow }

& .\.venv\Scripts\hf.exe auth whoami *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Connexion Hugging Face (colle un token en écriture : https://huggingface.co/settings/tokens)" -ForegroundColor Yellow
    & .\.venv\Scripts\hf.exe auth login
}
& .\.venv\Scripts\hf.exe auth whoami

Write-Host ""
Write-Host "Ensuite : remplis projet.env, puis Ctrl+Shift+P > Tasks: Run Task dans VS Code" -ForegroundColor Cyan
