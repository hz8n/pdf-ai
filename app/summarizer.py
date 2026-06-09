import re
from collections import Counter


STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "for",
    "from",
    "has",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "this",
    "to",
    "was",
    "were",
    "with",
}


def summarize_text(text, sentence_count=5):
    """Create a simple extractive summary using word frequency scoring."""
    clean_text = " ".join(text.split())
    if not clean_text:
        return "No extractable text is available to summarize."

    sentences = _split_sentences(clean_text)
    if len(sentences) <= sentence_count:
        return clean_text

    frequencies = _word_frequencies(clean_text)
    scored = []

    for index, sentence in enumerate(sentences):
        words = _tokenize(sentence)
        score = sum(frequencies.get(word, 0) for word in words)
        if words:
            score = score / len(words)
        scored.append((score, index, sentence))

    best = sorted(scored, reverse=True)[:sentence_count]
    ordered = sorted(best, key=lambda item: item[1])
    return "\n\n".join(sentence for _score, _index, sentence in ordered)


def _split_sentences(text):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def _word_frequencies(text):
    words = [word for word in _tokenize(text) if word not in STOP_WORDS and len(word) > 2]
    return Counter(words)


def _tokenize(text):
    return re.findall(r"\b[a-zA-Z][a-zA-Z0-9-]*\b", text.lower())
