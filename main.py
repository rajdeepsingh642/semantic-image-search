from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io

import torch
from sentence_transformers import SentenceTransformer

app = FastAPI(title="CLIP Embedding Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_model: SentenceTransformer | None = None
_device = "cuda" if torch.cuda.is_available() else "cpu"


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        # Use the correct SentenceTransformer model name for CLIP ViT-B/32
        model_name = "sentence-transformers/clip-ViT-B-32"
        _model = SentenceTransformer(model_name, device="cpu")
    return _model


@app.get("/health")
def health():
    return {"status": "ok", "device": _device}


@app.post("/embed")
def embed(file: UploadFile = File(...)):
    content = file.file.read()
    image = Image.open(io.BytesIO(content)).convert("RGB")

    model = get_model()
    emb = model.encode(image, convert_to_numpy=True, normalize_embeddings=True)

    return {
        "dims": int(emb.shape[0]),
        "embedding": emb.astype(float).tolist(),
    }
