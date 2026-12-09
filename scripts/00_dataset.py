# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "huggingface_hub",
#     "librosa",
#     "pandas",
#     "soundfile",
# ]
# ///

# S12 · Transcription de cours avec vocabulaire tech · Contrôle et publication du dataset sur le Hub
# Lancer en LOCAL (lit les fichiers du repo) : tâche VS Code "Local : lancer un script"
#   ou  .\local.ps1 -Script scripts\00_dataset.py

import os
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 00 · Contrôle et publication du corpus audio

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
creer_repo(DATASET_ID, "dataset")
creer_repo(MODEL_ID)

CONSENTEMENTS_OK = False   # passer à True uniquement quand TOUS les accords écrits sont signés
import pandas as pd, wave, os
DOSSIER = "data/audio"
meta = pd.read_csv(f"{DOSSIER}/metadata.csv")
meta = meta[meta.file_name != "exemple_001.wav"]

# Contrôle des fichiers : existence, WAV 16 kHz mono, 1 à 30 s

lignes, problemes = [], []
for _, row in meta.iterrows():
    p = os.path.join(DOSSIER, row.file_name)
    if not os.path.exists(p):
        problemes.append((row.file_name, "fichier absent")); continue
    with wave.open(p) as w:
        sr, ch, duree = w.getframerate(), w.getnchannels(), w.getnframes() / w.getframerate()
    if sr != 16000 or ch != 1: problemes.append((row.file_name, f"{sr} Hz, {ch} canal(aux)"))
    if not 1 <= duree <= 30: problemes.append((row.file_name, f"durée {duree:.1f} s"))
    lignes.append({**row, "duree": duree})
df = pd.DataFrame(lignes)
print(f"{len(df)} fichiers, {df.duree.sum() / 60:.1f} min au total")
print(df.groupby("locuteur").duree.sum().div(60).round(1).rename("minutes"))
for p in problemes: print("⚠️", *p)

# Découpage train / test par phrase
# Le test doit contenir chaque terme technique au moins une fois.

import shutil, random
termes = [t.strip() for t in open("data/termes_techniques.txt", encoding="utf-8") if t.strip()]
idx = list(df.index); random.Random(42).shuffle(idx)
test_idx = set(idx[: max(1, int(0.2 * len(idx)))])
df["split"] = ["test" if k in test_idx else "train" for k in df.index]
manquants = [t for t in termes if not df[(df.split == "test") & df.transcription.str.lower().str.contains(t.lower(), regex=False)].shape[0]]
print("Termes absents du test :", manquants or "aucun")

BUILD = "build_audio"
shutil.rmtree(BUILD, ignore_errors=True)
for split in ["train", "test"]:
    os.makedirs(f"{BUILD}/{split}", exist_ok=True)
    part = df[df.split == split]
    for f in part.file_name: shutil.copy(os.path.join(DOSSIER, f), f"{BUILD}/{split}/{f}")
    part[["file_name", "transcription", "locuteur"]].to_csv(f"{BUILD}/{split}/metadata.csv", index=False)
print(df.split.value_counts())

assert CONSENTEMENTS_OK, "Accords écrits manquants : ne pas publier"
assert not problemes, "Corriger les fichiers signalés"
from huggingface_hub import create_repo, upload_folder
create_repo(DATASET_ID, repo_type="dataset", exist_ok=True)
upload_folder(repo_id=DATASET_ID, repo_type="dataset", folder_path=BUILD, path_in_repo="data")
print("https://huggingface.co/datasets/" + DATASET_ID)

from huggingface_hub import DatasetCard
card = DatasetCard(f"""---
language: [fr]
license: cc-by-4.0
task_categories: [automatic-speech-recognition]
---
# {DATASET_ID}

Dataset créé par le groupe {GROUPE} du Datalab Comp. (YLabs Ynov), projet S12 Transcription de cours avec vocabulaire tech.

## Contenu
Enregistrements en français (16 kHz) de phrases de cours contenant du vocabulaire data, avec transcriptions de référence. Locuteurs volontaires ayant donné leur accord écrit.

## Constitution
(qui a écrit / collecté les données, comment, en combien de temps)

## Limites et biais
(style limité, nombre d'auteurs, couverture des cas, anonymisation)
""")
card.push_to_hub(DATASET_ID)
print("Dataset card publiée : https://huggingface.co/datasets/" + DATASET_ID)
