# uli-voice

Uli's voice: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) speaking English in the
Indian voice `hf_alpha`, served as a small Python function on Vercel.

- `POST /speak` `{"text": "..."}` → `audio/mpeg`. Needs `Authorization: Bearer $VOICE_TOKEN`.
  Only Uli's Cloudflare worker (`../gyani-worker`) calls it; the worker caches lines and rate-limits visitors.
- `GET /health` wakes the function.

The model files are not in git: `fetch-models.sh` downloads them during the Vercel build (and locally).

Vercel project settings: Root Directory `uli-voice`, environment variable `VOICE_TOKEN` (the same value as the
worker's `VOICE_TOKEN` secret).

Run locally:

    sh fetch-models.sh
    pip install -r requirements.txt uvicorn
    VOICE_TOKEN=localtest uvicorn api.index:app --port 8790
