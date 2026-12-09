# Cahier des charges · S12 Transcription de cours avec vocabulaire tech

- **Groupe** :
- **Membres** :
- **Validé par le directeur de labo le** :

## Contexte
Les sous-titres automatiques reconnaissent mal le jargon data (Spark, Kafka, dbt), ce qui rend les cours enregistrés difficiles à suivre.

## Objectif
Fine-tuner un modèle de transcription pour mieux reconnaître le vocabulaire technique en français.

## Périmètre
| Dans le périmètre | Hors périmètre |
|---|---|
| 30 à 60 minutes d'audio enregistré par le groupe, LoRA, démo Gradio avec upload audio | Transcription en temps réel, séparation des locuteurs |

## Données
30 à 60 minutes d'audio enregistré par le groupe (segments de 5 à 30 s, 16 kHz) avec transcriptions de référence (`data/audio/metadata.csv`, format audiofolder), autour d'une liste de 30 termes techniques (`data/termes_techniques.txt`). Accord écrit de chaque personne enregistrée. Dataset publié sur le Hub.

## Solution technique
| | |
|---|---|
| Modèle de base | `openai/whisper-small` |
| Techniques | LoRA / PEFT, quantization |
| Métrique | WER (taux d'erreur par mot) |
| Démo | Space Gradio |

## Critères de réussite
- [ ] WER en baisse par rapport au modèle de base
- [ ] Taux de bonne reconnaissance mesuré sur la liste de 30 termes techniques

## Découpage
| Demi-journée | Contenu |
|---|---|
| 1 | Analyse du sujet et validation du cahier des charges, liste des termes, écriture des textes, enregistrements |
| 2 | Transcriptions de référence, découpage audio, publication du dataset, baseline |
| 3 | Fine-tuning LoRA, itérations |
| 4 | Évaluation, model card, publication et Space, REX et mémoire technique |

## Points d'attention
- Accord écrit des personnes enregistrées avant de publier leur voix.

## Répartition des rôles
| Membre | Rôle principal | Notebook / fichier |
|---|---|---|
| | | |
| | | |
| | | |
