# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "accelerate",
#     "datasets>=3,<4",
#     "evaluate",
#     "jiwer",
#     "librosa",
#     "pandas",
#     "protobuf",
#     "requests",
#     "sentencepiece",
#     "soundfile",
#     "torch",
#     "transformers",
# ]
# ///

# S12 · Transcription de cours avec vocabulaire tech · Baseline du modèle de base (avant fine-tuning)
# Lancer sur GPU Hugging Face : tâche VS Code "HF Job : lancer un script"
#   ou  .\job.ps1 -Script scripts\01_baseline.py -Flavor a10g-small

import os
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 01 · Baseline Whisper
# WER et reconnaissance des 30 termes avec `openai/whisper-small` **sans** fine-tuning.

# Config du groupe : lue dans projet.env (passée par job.ps1 / local.ps1)
HF_ORG = os.environ.get("HF_ORG", "ynov")   # défini dans projet.env
GROUPE = os.environ.get("GROUPE", "groupeA")       # défini dans projet.env
MODEL_ID = f"{HF_ORG}/datalab-s12-transcription-whisper-{GROUPE}"
DATASET_ID = f"{HF_ORG}/datalab-s12-transcription-whisper-dataset-{GROUPE}"
CHECKPOINT = "openai/whisper-small"
GITHUB_REPO = f"Ynov-DataLab-Comp/s12-transcription-whisper-{GROUPE}"   # pour lire data/termes_techniques.txt

import pandas as pd, requests
from datasets import load_dataset, Audio
ds = load_dataset(DATASET_ID).cast_column("audio", Audio(sampling_rate=16000))
TERMES = [t.strip() for t in requests.get(f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/data/termes_techniques.txt").text.splitlines() if t.strip()]
print(ds); print(len(TERMES), "termes")

import re, unicodedata
def normaliser(t):
    t = t.lower().replace("’", "'")
    t = re.sub(r"[^\w\s'+#./-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def taux_termes(refs, preds, termes):
    """Pour chaque terme : parmi les phrases de référence qui le contiennent, % où la transcription le contient aussi."""
    lignes = []
    for terme in termes:
        tn = normaliser(terme)
        idx = [k for k, r in enumerate(refs) if tn in normaliser(r)]
        if idx:
            ok = sum(tn in normaliser(preds[k]) for k in idx)
            lignes.append({"terme": terme, "occurrences": len(idx), "reconnu": ok, "taux": ok / len(idx)})
    return pd.DataFrame(lignes)

import torch, evaluate
from transformers import pipeline
wer = evaluate.load("wer")

def transcrire(model_id, split="test"):
    asr = pipeline("automatic-speech-recognition", model=model_id, device=0 if torch.cuda.is_available() else -1,
                   torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32)
    out = asr([{"raw": x["audio"]["array"], "sampling_rate": 16000} for x in ds[split]], batch_size=8,
              generate_kwargs={"language": "french", "task": "transcribe"})
    return [o["text"] for o in out]

refs = ds["test"]["transcription"]
base = transcrire(CHECKPOINT)
print("WER baseline :", round(100 * wer.compute(predictions=[normaliser(p) for p in base], references=[normaliser(r) for r in refs]), 1), "%")
t = taux_termes(refs, base, TERMES)
print(f"Termes reconnus : {t.reconnu.sum() / t.occurrences.sum():.0%}")
print(t.sort_values("taux"))

print(pd.DataFrame({"référence": refs, "baseline": base}).head(10))

# > Piste bonus : passer la liste des termes en *prompt* à Whisper (`prompt_ids`) et comparer avec le fine-tuning.
