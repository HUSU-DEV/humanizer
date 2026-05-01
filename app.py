import os
import json
import uuid
import asyncio
from datetime import datetime, timedelta
from typing import Optional

import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Humanizer")

# In-memory result store: {result_id: {"docx": bytes, "expires": datetime}}
_result_store: dict = {}


# ── CLEANUP EXPIRED RESULTS ──────────────────────────────────────────────────

def _cleanup_store():
    now = datetime.utcnow()
    expired = [k for k, v in _result_store.items() if v["expires"] < now]
    for k in expired:
        del _result_store[k]


# ── REQUEST MODELS ────────────────────────────────────────────────────────────

class HumanizeRequest(BaseModel):
    text: str
    mode: str = "quality"
    dialect: str = "uk"


class AnalyzeRequest(BaseModel):
    text: str


# ── TEXT ENDPOINTS ────────────────────────────────────────────────────────────

@app.post("/api/humanize")
async def humanize_text(req: HumanizeRequest):
    if not req.text.strip():
        raise HTTPException(400, "Text is empty")
    if len(req.text.split()) < 5:
        raise HTTPException(400, "Text too short (min 5 words)")

    dialect = req.dialect if req.dialect in ("uk", "us") else "uk"
    from humanizer import humanize_quality, humanize_fast
    if req.mode == "quality":
        result = await asyncio.to_thread(humanize_quality, req.text, dialect)
    else:
        result = await asyncio.to_thread(humanize_fast, req.text, dialect)
    return result


@app.post("/api/analyze")
async def analyze_text(req: AnalyzeRequest):
    from analyzer import analyze
    return analyze(req.text)


# ── FILE + STREAMING SSE ENDPOINT ────────────────────────────────────────────

@app.post("/api/process-stream")
async def process_stream(
    file: Optional[UploadFile] = File(None),
    text: Optional[str]        = Form(None),
    mode: str                  = Form("quality"),
    dialect: str               = Form("uk"),
):
    """
    Accepts either a file (PDF/DOCX/TXT) or raw text via multipart form.
    Streams SSE events for chunk-by-chunk progress.
    Final event includes result_id for DOCX download.
    """
    # Extract raw text
    if file and file.filename:
        content = await file.read()
        from file_reader import read_pdf, read_docx, read_txt, detect_file_type
        ft = detect_file_type(file.filename)
        if ft == "pdf":
            raw = await asyncio.to_thread(read_pdf, content)
        elif ft == "docx":
            raw = await asyncio.to_thread(read_docx, content)
        elif ft == "txt":
            raw = read_txt(content)
        else:
            raise HTTPException(400, f"Unsupported file type: {file.filename}")
    elif text and text.strip():
        raw = text.strip()
    else:
        raise HTTPException(400, "No text or file provided")

    if len(raw.split()) < 5:
        raise HTTPException(400, "Extracted text too short")

    original_filename = file.filename if file else "text"

    async def event_stream():
        from humanizer import humanize_chunks_generator
        from file_writer import write_docx

        def run_chunks():
            return list(humanize_chunks_generator(raw, mode))

        # Run synchronous generator in thread, collect all events
        # We stream them as they come using a queue
        queue: asyncio.Queue = asyncio.Queue()

        _dialect = dialect if dialect in ("uk", "us") else "uk"

        def _produce():
            for event in humanize_chunks_generator(raw, mode, _dialect):
                asyncio.run_coroutine_threadsafe(queue.put(event), loop)
            asyncio.run_coroutine_threadsafe(queue.put(None), loop)  # sentinel

        loop = asyncio.get_event_loop()
        loop.run_in_executor(None, _produce)

        while True:
            event = await queue.get()
            if event is None:
                break

            if event["type"] == "complete":
                # Generate DOCX and store for download
                docx_bytes = await asyncio.to_thread(write_docx, event["text"], original_filename)
                result_id = str(uuid.uuid4())
                _cleanup_store()
                _result_store[result_id] = {
                    "docx": docx_bytes,
                    "expires": datetime.utcnow() + timedelta(minutes=30),
                    "filename": "humanized_" + (original_filename.rsplit(".", 1)[0] + ".docx"
                                                if "." in original_filename else "output.docx"),
                }
                event["result_id"] = result_id

            yield f"data: {json.dumps(event)}\n\n"

        yield "data: {\"type\": \"done\"}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
        },
    )


# ── DOWNLOAD ENDPOINT ─────────────────────────────────────────────────────────

@app.get("/api/download/{result_id}")
async def download_result(result_id: str):
    _cleanup_store()
    entry = _result_store.pop(result_id, None)
    if not entry:
        raise HTTPException(404, "Result not found or expired")
    return Response(
        content=entry["docx"],
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{entry["filename"]}"'},
    )


# ── HEALTH ────────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health():
    return {"status": "ok", "api_key_set": bool(os.environ.get("GEMINI_API_KEY"))}


# ── STATIC FRONTEND ───────────────────────────────────────────────────────────

app.mount("/", StaticFiles(directory="static", html=True), name="static")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)
