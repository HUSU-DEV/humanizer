import re
import math

AI_TELLS = {
    # Transition words
    "furthermore", "moreover", "additionally", "consequently", "subsequently",
    "nevertheless", "notwithstanding", "henceforth",
    # Filler phrases
    "it's worth noting", "it is worth noting", "it's important to note",
    "it is important to note", "it should be noted", "noteworthy",
    "as previously mentioned", "as mentioned above", "as noted earlier",
    "in conclusion", "to summarize", "in summary", "to conclude",
    "in today's world", "in today's society", "in the modern world",
    "in the contemporary world",
    # Overused AI vocabulary
    "delve", "delves", "delving", "delved",
    "certainly", "straightforward",
    "utilize", "utilization", "utilise",
    "facilitate", "facilitation",
    "demonstrate",
    "leverage", "leveraging",
    "paradigm",
    "groundbreaking",
    "cutting-edge", "state-of-the-art",
    "revolutionary", "transformative",
    "multifaceted", "nuanced",
    "robust", "comprehensive",
    "pivotal", "crucial", "vital",
    "underscores",
    "highlights the importance",
    "plays a crucial role", "plays a key role", "plays a vital role",
    "it is imperative",
    "one must consider",
    "tapestry", "embark", "embarking",
    "navigate", "realm", "testament",
    "in order to facilitate",
    "it cannot be overstated",
    "it goes without saying",
}

# Phrases that indicate AI-style paragraph openings (too formal/clean)
AI_OPENERS = {
    "the following", "this section", "this paper", "this essay",
    "this document", "this article", "as we have seen",
    "as discussed", "as mentioned",
}

# Discourse markers that indicate human writing (their ABSENCE is AI signal)
HUMAN_MARKERS = {
    "anyway", "so,", "well,", "look,", "right,", "now,",
    "here's the thing", "thing is,", "honestly,", "to be fair,",
    "i mean,", "actually,", "for what it's worth",
    "at the end of the day", "the bottom line",
    "i think", "i'd argue", "in my view", "i'd say",
}


def count_ai_tells(text: str) -> list[str]:
    lower = text.lower()
    return [tell for tell in AI_TELLS if tell in lower]


def count_human_markers(text: str) -> int:
    lower = text.lower()
    return sum(1 for m in HUMAN_MARKERS if m in lower)


def sentence_stats(text: str) -> dict:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s for s in sentences if len(s.split()) > 1]
    if not sentences:
        return {"count": 0, "avg_len": 0, "burstiness": 0, "min_len": 0, "max_len": 0,
                "short_count": 0, "long_count": 0}

    lengths = [len(s.split()) for s in sentences]
    mean = sum(lengths) / len(lengths)
    variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    std = math.sqrt(variance)
    burstiness = std / mean if mean > 0 else 0

    return {
        "count": len(sentences),
        "avg_len": round(mean, 1),
        "burstiness": round(burstiness, 3),
        "min_len": min(lengths),
        "max_len": max(lengths),
        "short_count": sum(1 for l in lengths if l < 8),
        "long_count": sum(1 for l in lengths if l > 30),
    }


def type_token_ratio(text: str) -> float:
    """Vocabulary diversity. AI reuses unusual words less; humans repeat common words more."""
    words = re.findall(r'\b[a-z]+\b', text.lower())
    if not words:
        return 0.0
    return round(len(set(words)) / len(words), 3)


def has_contractions(text: str) -> bool:
    return bool(re.search(r"\b(it's|don't|can't|won't|they're|wouldn't|couldn't|hasn't|"
                          r"haven't|shouldn't|that's|there's|here's|i'm|we're|you're|"
                          r"i've|we've|i'd|he's|she's|they've)\b", text, re.I))


def has_conjunction_openers(text: str) -> bool:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    for s in sentences:
        if re.match(r'^(And|But|Or|Yet|So)\s', s.strip()):
            return True
    return False


def paragraph_opener_variety(text: str) -> float:
    """Score 0-1. Low = AI (uniform openers). High = human (varied)."""
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    if len(paragraphs) < 2:
        return 1.0
    first_words = []
    for p in paragraphs:
        words = p.split()
        if words:
            first_words.append(words[0].lower().rstrip('.,'))
    unique = len(set(first_words))
    return round(unique / len(first_words), 2)


def analyze(text: str) -> dict:
    stats = sentence_stats(text)
    tells = count_ai_tells(text)
    human_markers = count_human_markers(text)
    word_count = len(text.split())
    ttr = type_token_ratio(text)
    contractions = has_contractions(text)
    conj_openers = has_conjunction_openers(text)
    para_variety = paragraph_opener_variety(text)

    # Heuristic AI likelihood (0 = human, 1 = AI)
    score = 0.0

    # Burstiness — highest weight
    if stats["burstiness"] < 0.25:
        score += 0.35
    elif stats["burstiness"] < 0.45:
        score += 0.18
    elif stats["burstiness"] < 0.6:
        score += 0.05

    # Average sentence length
    if stats["avg_len"] > 22:
        score += 0.12
    elif stats["avg_len"] > 18:
        score += 0.05

    # Length spread
    spread = stats["max_len"] - stats["min_len"]
    if spread < 10:
        score += 0.15
    elif spread < 20:
        score += 0.07

    # AI tells
    if len(tells) > 0:
        score += min(0.18, len(tells) * 0.04)

    # No contractions is AI signal
    if not contractions:
        score += 0.08

    # No conjunction openers
    if not conj_openers:
        score += 0.05

    # No human discourse markers
    if human_markers == 0:
        score += 0.07
    elif human_markers < 2:
        score += 0.03

    # Paragraph opener uniformity
    if para_variety < 0.5:
        score += 0.05

    return {
        "word_count": word_count,
        "sentence_stats": stats,
        "ai_tells": tells,
        "human_markers": human_markers,
        "has_contractions": contractions,
        "has_conjunction_openers": conj_openers,
        "type_token_ratio": ttr,
        "paragraph_variety": para_variety,
        "ai_likelihood": round(min(score, 1.0), 2),
    }
