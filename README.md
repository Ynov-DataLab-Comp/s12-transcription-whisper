# S12 · Transcription de cours avec vocabulaire tech

Datalab Comp. · YLabs Ynov · Projet Hugging Face n°12

Adapter un modèle de transcription au jargon data (Spark, Kafka, dbt...) pour sous-titrer des cours.

| Tâche ML | Durée | Difficulté | Modèle de base | Métrique |
|---|---|---|---|---|
| Audio (reconnaissance vocale) | 16 h et + (4 demi-journées) | Difficile | `openai/whisper-small` | WER (taux d'erreur par mot) |

## Liens du projet (à compléter)
| | Lien |
|---|---|
| Modèle | https://huggingface.co/datalab-comp-ynov/s12-transcription-whisper-groupeA |
| Dataset | https://huggingface.co/datasets/datalab-comp-ynov/s12-transcription-whisper-dataset-groupeA |
| Space | https://huggingface.co/spaces/datalab-comp-ynov/s12-transcription-whisper-groupeA-demo |

## Démarrer
1. Sur GitHub : **Use this template** > owner `Ynov-DataLab-Comp` > nom `s12-transcription-whisper-<groupe>`
2. Cloner le repo, puis dans le dossier : `powershell -ExecutionPolicy Bypass -File .\setup.ps1`
3. `code .` > ouvrir un notebook > **Select Kernel** > **Colab** > **New Colab Server** > **GPU T4**
4. Remplir la cellule de config (`HF_ORG`, `GROUPE`) en haut de chaque notebook
5. Dupliquer le "Modèle de projet" dans Notion et y coller le lien de ce repo

## Organisation
```
notebooks/    00_dataset · 01_baseline · 02_training_lora · 03_evaluation
data/         termes_techniques.txt, textes/, audio/ (metadata.csv, audios non commités)
app/          Space Gradio (app.py, requirements.txt, README du Space)
docs/         cahier des charges, analyse, REX, mémoire, figures/
```

## Avancement
### Demi-journée 1
- [ ] Cahier des charges validé
- [ ] Liste des 30 termes validée
- [ ] Textes écrits
- [ ] Accords signés
- [ ] Enregistrements

### Demi-journée 2
- [ ] Transcriptions de référence + découpage
- [ ] Dataset publié (00)
- [ ] Baseline WER + termes (01)

### Demi-journée 3
- [ ] Fine-tuning LoRA (02)
- [ ] Itérations (journal des essais)

### Demi-journée 4
- [ ] WER + taux de termes vs baseline (03)
- [ ] Model card + Space
- [ ] REX + mémoire

## Règles Git du groupe
- 1 issue par tâche, 1 branche par tâche (`feat/...`), PR relue par un autre membre avant merge
- 1 notebook = 1 personne à la fois (un `.ipynb` modifié à deux = conflit JSON)
- Les sorties des notebooks sont nettoyées au commit (nbstripout, installé par `setup.ps1`)
- Poids des modèles et gros fichiers de données : sur le Hub, jamais sur Git
- Le runtime Colab ne voit pas les fichiers du PC : passer par le Hub ou par GitHub

## Livrables
1. Cahier des charges validé par le directeur de labo (`docs/cahier_des_charges.md`)
2. Analyse du sujet (`docs/analyse.md`)
3. Réalisation : dataset, notebooks reproductibles, modèle publié sur le Hub avec sa model card
4. REX (`docs/rex.md`)
5. Mémoire technique, 5 à 10 pages (`docs/memoire_technique.md`)

Rendu : fin de la 4e demi-journée. Renseigner les liens du dataset, du modèle et du Space dans la fiche projet Notion.
