import re

CHUNK_SIZE = 350   # target words per chunk
CHUNK_MAX  = 480   # hard cap — never exceed this


def _split_paragraphs(text: str) -> list[str]:
    paras = re.split(r'\n\s*\n', text.strip())
    return [p.strip() for p in paras if p.strip()]


def split_into_chunks(text: str) -> list[str]:
    """
    Split text into ~CHUNK_SIZE word chunks at paragraph boundaries.
    Never splits a paragraph in the middle.
    """
    paras = _split_paragraphs(text)
    chunks, current, count = [], [], 0

    for para in paras:
        wc = len(para.split())
        # If a single paragraph exceeds hard cap, split it by sentences
        if wc > CHUNK_MAX:
            if current:
                chunks.append('\n\n'.join(current))
                current, count = [], 0
            for sub in _split_long_para(para):
                chunks.append(sub)
            continue

        if count + wc > CHUNK_SIZE and current:
            chunks.append('\n\n'.join(current))
            current, count = [para], wc
        else:
            current.append(para)
            count += wc

    if current:
        chunks.append('\n\n'.join(current))

    return chunks


def _split_long_para(para: str) -> list[str]:
    """Split an oversized paragraph by sentences into sub-chunks."""
    sentences = re.split(r'(?<=[.!?])\s+', para)
    chunks, current, count = [], [], 0
    for sent in sentences:
        wc = len(sent.split())
        if count + wc > CHUNK_SIZE and current:
            chunks.append(' '.join(current))
            current, count = [sent], wc
        else:
            current.append(sent)
            count += wc
    if current:
        chunks.append(' '.join(current))
    return chunks


def reassemble(chunks: list[str]) -> str:
    return '\n\n'.join(chunks)


def last_sentences(text: str, n: int = 2) -> str:
    """Return last n sentences of text — used as context bridge between chunks."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return ' '.join(sentences[-n:]) if len(sentences) >= n else text
