# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "accelerate",
#     "datasets>=3,<4",
#     "evaluate",
#     "huggingface_hub",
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

# S12 · Transcription de cours avec vocabulaire tech · Évaluation, figures, analyse d'erreurs
# Lancer sur GPU Hugging Face : tâche VS Code "HF Job : lancer un script"
#   ou  .\job.ps1 -Script scripts\03_evaluation.py -Flavor a10g-small

import os
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 03 · Évaluation
# WER et taux de reconnaissance des 30 termes : modèle de base vs fine-tuné.

# Config du groupe : lue dans projet.env (passée par job.ps1 / local.ps1)
HF_ORG = os.environ.get("HF_ORG", "ynov")   # défini dans projet.env
GROUPE = os.environ.get("GROUPE", "groupeA")       # défini dans projet.env
MODEL_ID = f"{HF_ORG}/datalab-s12-transcription-whisper-{GROUPE}"
DATASET_ID = f"{HF_ORG}/datalab-s12-transcription-whisper-dataset-{GROUPE}"
CHECKPOINT = "openai/whisper-small"
GITHUB_REPO = f"Ynov-DataLab-Comp/s12-transcription-whisper-{GROUPE}"   # pour lire data/termes_techniques.txt

# Création des repos dans le resource group Ynov du labo (sinon le Hub refuse l'écriture)
from huggingface_hub import create_repo
RESOURCE_GROUP_ID = os.environ.get("RESOURCE_GROUP_ID") or None
def creer_repo(repo_id, repo_type="model"):
    create_repo(repo_id, repo_type=repo_type, exist_ok=True, resource_group_id=RESOURCE_GROUP_ID)
creer_repo(MODEL_ID)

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

from huggingface_hub import upload_file
def publier_figure(path):
    """Envoie une figure / un CSV dans le repo du modèle (dossier eval/) pour la récupérer et la mettre dans docs/figures/."""
    upload_file(path_or_fileobj=path, path_in_repo=f"eval/{path}", repo_id=MODEL_ID)
    print("→", f"https://huggingface.co/{MODEL_ID}/blob/main/eval/{path}")

refs = ds["test"]["transcription"]
base, ft = transcrire(CHECKPOINT), transcrire(MODEL_ID)
w = lambda preds: round(100 * wer.compute(predictions=[normaliser(p) for p in preds], references=[normaliser(r) for r in refs]), 1)
tb, tf = taux_termes(refs, base, TERMES), taux_termes(refs, ft, TERMES)
comp = pd.DataFrame({"WER %": [w(base), w(ft)],
                     "termes reconnus %": [round(100 * tb.reconnu.sum() / tb.occurrences.sum(), 1), round(100 * tf.reconnu.sum() / tf.occurrences.sum(), 1)]},
                    index=["whisper-small", "fine-tuné"])
comp.to_csv("wer_termes.csv"); publier_figure("wer_termes.csv")
print(comp)

# Détail par terme

par_terme = tb[["terme", "taux"]].merge(tf[["terme", "taux"]], on="terme", suffixes=("_base", "_finetune"))
par_terme.to_csv("termes.csv", index=False); publier_figure("termes.csv")
print(par_terme.sort_values("taux_finetune"))

print(pd.DataFrame({"référence": refs, "base": base, "fine-tuné": ft}).head(15))
