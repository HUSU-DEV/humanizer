import os
import time
from google import genai
from google.genai import types
from analyzer import analyze
from prompts import (
    STAGE_1_RESTRUCTURE,
    STAGE_2_VOICE,
    STAGE_3_IMPERFECTIONS,
    STAGE_4_AUTHENTICITY,
    FAST_PASS,
    build_chunk_prompt,
    with_dialect,
)
from chunker import split_into_chunks, reassemble, last_sentences

MODEL = "gemini-2.5-pro-preview-05-06"
TARGET_AI_LIKELIHOOD = 0.18
MAX_FAST_ITERATIONS = 3
INTER_CHUNK_DELAY = 1.2

_client = None

def _get_client():
    global _client
    if _client is None:
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not set")
        _client = genai.Client(api_key=api_key)
    return _client


def _call(client, system_prompt: str, text: str, temperature: float = 1.0) -> str:
    response = client.models.generate_content(
        model=MODEL,
        contents=f"{system_prompt}\n\n---TEXT TO REWRITE---\n\n{text}",
        config=types.GenerateContentConfig(
            temperature=temperature,
            top_p=0.98,
            top_k=64,
        ),
    )
    return response.text.strip()


def _best_of_two(client, prompt: str, text: str, temperature: float = 1.0) -> str:
    a = _call(client, prompt, text, temperature)
    b = _call(client, prompt, text, temperature)
    return a if analyze(a)["ai_likelihood"] <= analyze(b)["ai_likelihood"] else b


# ── SINGLE TEXT (full pipeline) ──────────────────────────────────────────────

def humanize_quality(text: str, dialect: str = "uk") -> dict:
    """4-stage pipeline for single text input. Best quality."""
    client = _get_client()
    stages = [{"stage": "input", "analysis": analyze(text)}]

    s1 = _best_of_two(client, with_dialect(STAGE_1_RESTRUCTURE, dialect), text, temperature=0.95)
    stages.append({"stage": "restructure", "analysis": analyze(s1)})

    s2 = _best_of_two(client, with_dialect(STAGE_2_VOICE, dialect), s1, temperature=1.0)
    stages.append({"stage": "voice", "analysis": analyze(s2)})

    s3 = _call(client, with_dialect(STAGE_3_IMPERFECTIONS, dialect), s2, temperature=1.0)
    stages.append({"stage": "imperfections", "analysis": analyze(s3)})

    s4 = _call(client, with_dialect(STAGE_4_AUTHENTICITY, dialect), s3, temperature=1.0)
    a4 = analyze(s4)
    stages.append({"stage": "authenticity", "analysis": a4})

    result = s4
    if a4["ai_likelihood"] > TARGET_AI_LIKELIHOOD or len(a4["ai_tells"]) > 1:
        result = _call(client, with_dialect(FAST_PASS, dialect), s4, temperature=1.0)
        final = analyze(result)
        stages.append({"stage": "cleanup", "analysis": final})
    else:
        final = a4

    return {"text": result, "analysis": final, "mode": "quality", "dialect": dialect, "stages": stages}


def humanize_fast(text: str, dialect: str = "uk") -> dict:
    """Iterative single-pass for quick results."""
    client = _get_client()
    stages = [{"stage": "input", "analysis": analyze(text)}]
    current = text
    prompt = with_dialect(FAST_PASS, dialect)

    for i in range(MAX_FAST_ITERATIONS):
        current = _call(client, prompt, current, temperature=1.0)
        a = analyze(current)
        stages.append({"stage": f"iter_{i+1}", "analysis": a})
        if a["ai_likelihood"] <= TARGET_AI_LIKELIHOOD and len(a["ai_tells"]) == 0:
            break

    return {"text": current, "analysis": stages[-1]["analysis"], "mode": "fast", "dialect": dialect, "stages": stages}


# ── CHUNK PIPELINE (files / long text) ───────────────────────────────────────

def _humanize_single_chunk(client, chunk: str, context: str,
                            chunk_index: int, total_chunks: int,
                            mode: str, dialect: str) -> str:
    prompt = build_chunk_prompt(context, chunk_index, total_chunks, dialect)
    if mode == "quality":
        result = _best_of_two(client, prompt, chunk, temperature=1.0)
        a = analyze(result)
        if a["ai_likelihood"] > TARGET_AI_LIKELIHOOD or len(a["ai_tells"]) > 1:
            result = _call(client, prompt, result, temperature=1.0)
    else:
        result = _call(client, prompt, chunk, temperature=1.0)
    return result


def humanize_chunks_generator(text: str, mode: str = "quality", dialect: str = "uk"):
    """
    Generator yielding SSE-ready progress events.
        {"type": "start",      "total_chunks": N, "word_count": N}
        {"type": "progress",   "chunk": N, "total": N, "stage": str}
        {"type": "chunk_done", "chunk": N, "total": N}
        {"type": "complete",   "text": str, "analysis": dict}
        {"type": "error",      "message": str}
    """
    try:
        client = _get_client()
        chunks = split_into_chunks(text)
        total = len(chunks)

        yield {"type": "start", "total_chunks": total, "word_count": len(text.split())}

        results = []
        context = ""

        for i, chunk in enumerate(chunks):
            stage_label = "quality pass" if mode == "quality" else "fast pass"
            yield {"type": "progress", "chunk": i + 1, "total": total, "stage": stage_label}

            result = _humanize_single_chunk(client, chunk, context, i, total, mode, dialect)
            results.append(result)
            context = last_sentences(result, 2)

            yield {"type": "chunk_done", "chunk": i + 1, "total": total}

            if i < total - 1:
                time.sleep(INTER_CHUNK_DELAY)

        final_text = reassemble(results)
        final_analysis = analyze(final_text)

        yield {"type": "complete", "text": final_text, "analysis": final_analysis, "dialect": dialect}

    except Exception as e:
        yield {"type": "error", "message": str(e)}
