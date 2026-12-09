# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "accelerate",
#     "bitsandbytes",
#     "datasets>=3,<4",
#     "huggingface_hub",
#     "librosa",
#     "pandas",
#     "peft",
#     "protobuf",
#     "requests",
#     "sentencepiece",
#     "soundfile",
#     "torch",
#     "transformers",
# ]
# ///

# S12 · Transcription de cours avec vocabulaire tech · Fine-tuning + publication du modèle
# Lancer sur GPU Hugging Face : tâche VS Code "HF Job : lancer un script"
#   ou  .\job.ps1 -Script scripts\02_training_lora.py -Flavor a10g-small

import os
import pandas as pd
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 80)

# 02 · Fine-tuning LoRA (Whisper 8 bits)
# Modèle chargé en **8 bits** (quantization) + adaptateurs **LoRA** sur l'attention. Peu de données : beaucoup d'epochs, surveiller le surapprentissage.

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
creer_repo(MODEL_ID + "-lora")

import pandas as pd, requests
from datasets import load_dataset, Audio
ds = load_dataset(DATASET_ID).cast_column("audio", Audio(sampling_rate=16000))
TERMES = [t.strip() for t in requests.get(f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/data/termes_techniques.txt").text.splitlines() if t.strip()]
print(ds); print(len(TERMES), "termes")

from transformers import WhisperProcessor
proc = WhisperProcessor.from_pretrained(CHECKPOINT, language="french", task="transcribe")

def preparer(ex):
    a = ex["audio"]
    ex["input_features"] = proc.feature_extractor(a["array"], sampling_rate=a["sampling_rate"]).input_features[0]
    ex["labels"] = proc.tokenizer(ex["transcription"]).input_ids
    return ex
ds_p = ds.map(preparer, remove_columns=ds["train"].column_names)

import torch
class Collator:
    def __call__(self, feats):
        batch = proc.feature_extractor.pad([{"input_features": f["input_features"]} for f in feats], return_tensors="pt")
        lab = proc.tokenizer.pad([{"input_ids": f["labels"]} for f in feats], return_tensors="pt")
        labels = lab["input_ids"].masked_fill(lab.attention_mask.ne(1), -100)
        if (labels[:, 0] == proc.tokenizer.bos_token_id).all():
            labels = labels[:, 1:]
        batch["labels"] = labels
        return batch

from transformers import WhisperForConditionalGeneration, BitsAndBytesConfig, Seq2SeqTrainingArguments, Seq2SeqTrainer
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training

model = WhisperForConditionalGeneration.from_pretrained(CHECKPOINT, quantization_config=BitsAndBytesConfig(load_in_8bit=True), device_map="auto")
model.generation_config.language, model.generation_config.task = "french", "transcribe"
model.generation_config.forced_decoder_ids = None
model = prepare_model_for_kbit_training(model)
model.model.encoder.conv1.register_forward_hook(lambda m, i, o: o.requires_grad_(True))
model = get_peft_model(model, LoraConfig(r=32, lora_alpha=64, lora_dropout=0.05, target_modules=["q_proj", "v_proj"]))
model.print_trainable_parameters()

args = Seq2SeqTrainingArguments(
    output_dir="outputs", per_device_train_batch_size=8, gradient_accumulation_steps=2, per_device_eval_batch_size=8,
    learning_rate=1e-3, warmup_steps=20, num_train_epochs=10, fp16=True,
    eval_strategy="epoch", save_strategy="epoch", save_total_limit=1, logging_steps=10,
    load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False,
    remove_unused_columns=False, label_names=["labels"], report_to="none")
trainer = Seq2SeqTrainer(model=model, args=args, train_dataset=ds_p["train"], eval_dataset=ds_p["test"], data_collator=Collator())
model.config.use_cache = False
trainer.train()

# Publication
# Adaptateur → `MODEL_ID-lora` ; modèle fusionné en fp16 (pour `03` et le Space) → `MODEL_ID`.

model.push_to_hub(MODEL_ID + "-lora")
from peft import PeftModel
base = WhisperForConditionalGeneration.from_pretrained(CHECKPOINT, torch_dtype=torch.float16)
merged = PeftModel.from_pretrained(base, MODEL_ID + "-lora").merge_and_unload()
merged.generation_config.language, merged.generation_config.task = "french", "transcribe"
merged.push_to_hub(MODEL_ID); proc.push_to_hub(MODEL_ID)
print("https://huggingface.co/" + MODEL_ID)

# Journal des essais
# | Essai | r | lr | epochs | eval loss | WER test | termes reconnus | remarque |
# |---|---|---|---|---|---|---|---|
# | 1 | 32 | 1e-3 | 10 | | | | |
