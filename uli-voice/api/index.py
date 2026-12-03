"""Uli's voice: Kokoro-82M (Apache-2.0) speaking English in the Indian voice "hf_alpha".

POST /speak {"text": "..."} -> audio/mpeg. Only Uli's Cloudflare worker calls this: it sends
the shared secret VOICE_TOKEN, caches repeated lines and limits how often visitors can ask.
GET /health wakes the function and says whether the model is loaded.
"""
import os
import threading
import time
from pathlib import Path

import lameenc
import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import JSONResponse, Response
from kokoro_onnx import Kokoro
from pydantic import BaseModel

MODELS = Path(__file__).resolve().parent.parent / "models"
VOICE = os.environ.get("VOICE", "hf_alpha")
SPEED = float(os.environ.get("SPEED", "1.0"))
TOKEN = os.environ.get("VOICE_TOKEN", "")
MAX_CHARS = 400

opts = ort.SessionOptions()
THREADS = int(os.environ.get("THREADS", "1"))  # Vercel gives ~1 vCPU; more threads only fight over it
opts.intra_op_num_threads = THREADS
opts.inter_op_num_threads = 1
t0 = time.time()
kokoro = Kokoro.from_session(
    ort.InferenceSession(str(MODELS / "kokoro-v1.0.int8.onnx"), opts, providers=["CPUExecutionProvider"]),
    str(MODELS / "voices-v1.0.bin"),
)
kokoro.create("Hi.", voice=VOICE, speed=SPEED, lang="en-us")  # warm-up, so the first visitor isn't slow
LOAD_MS = round((time.time() - t0) * 1000)
# how many pieces are made at once (each on THREADS threads); Vercel gives the function 2 CPUs
slots = threading.Semaphore(int(os.environ.get("CONCURRENCY", "2")))

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class Speak(BaseModel):
    text: str


def to_mp3(audio: np.ndarray, rate: int) -> bytes:
    enc = lameenc.Encoder()
    enc.set_bit_rate(64)
    enc.set_in_sample_rate(rate)
    enc.set_channels(1)
    enc.set_quality(2)
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
    return bytes(enc.encode(pcm) + enc.flush())


@app.get("/health")
def health():
    return {"ok": True, "voice": VOICE, "load_ms": LOAD_MS, "threads": THREADS, "cpus": os.cpu_count(),
            "affinity": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None}


@app.post("/speak")
def speak(body: Speak, authorization: str = Header(default="")):
    if TOKEN and authorization != f"Bearer {TOKEN}":
        raise HTTPException(status_code=401, detail="unauthorized")
    text = " ".join(body.text.split())[:MAX_CHARS]
    if not text:
        raise HTTPException(status_code=400, detail="empty text")
    t = time.time()
    with slots:
        audio, rate = kokoro.create(text, voice=VOICE, speed=SPEED, lang="en-us")
    mp3 = to_mp3(audio, rate)
    return Response(mp3, media_type="audio/mpeg", headers={"X-Synth-Ms": str(round((time.time() - t) * 1000))})


@app.exception_handler(Exception)
def crash(_req, exc):
    return JSONResponse({"error": "voice failed"}, status_code=500)
