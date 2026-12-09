# Récupère les figures / tableaux publiés par le script d'évaluation (dossier eval/ du repo du modèle)
Set-Location $PSScriptRoot
$cfg = @{}
Get-Content projet.env | Where-Object { $_ -match '^\s*([A-Z_]+)\s*=\s*(.*)$' } | ForEach-Object { $cfg[$matches[1]] = $matches[2].Trim() }
& .\.venv\Scripts\hf.exe download "$($cfg.HF_ORG)/datalab-s12-transcription-whisper-$($cfg.GROUPE)" --include "eval/*" --local-dir docs/figures
