import gradio as gr
import torch
from transformers import pipeline

MODEL_ID = "datalab-comp-ynov/s12-transcription-whisper-groupeA"  # à adapter
asr = pipeline("automatic-speech-recognition", model=MODEL_ID, chunk_length_s=30)

def transcrire(audio):
    return asr(audio, generate_kwargs={"language": "french", "task": "transcribe"})["text"]

gr.Interface(
    fn=transcrire,
    inputs=gr.Audio(sources=["upload", "microphone"], type="filepath", label="Audio"),
    outputs=gr.Textbox(label="Transcription"),
    title="Transcription de cours avec vocabulaire tech",
    description="Adapter un modèle de transcription au jargon data (Spark, Kafka, dbt...) pour sous-titrer des cours.",
).launch()
