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
    "can",
    "did",
    "do",
    "does",
    "for",
    "from",
    "how",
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
    "what",
    "when",
    "where",
    "who",
    "why",
    "with",
}


def answer_question(text, question, max_paragraphs=3):
    """Answer from PDF text only by matching question keywords to paragraphs."""
    if not text.strip():
        return "No PDF text is available to answer from."

    keywords = _keywords(question)
    if not keywords:
        return "Please ask a more specific question with searchable keywords."

    paragraphs = _paragraphs(text)
    matches = []

    for paragraph in paragraphs:
        score = _score_paragraph(paragraph, keywords)
        if score > 0:
            matches.append((score, paragraph))

    if not matches:
        return (
            "I could not find a relevant answer in the extracted PDF text. "
            "Try using words that appear in the document."
        )

    matches.sort(key=lambda item: item[0], reverse=True)
    relevant = [paragraph for _score, paragraph in matches[:max_paragraphs]]
    return "Based only on the PDF text:\n\n" + "\n\n".join(relevant)


def _paragraphs(text):
    blocks = re.split(r"\n\s*\n", text)
    return [" ".join(block.split()) for block in blocks if block.strip()]


def _keywords(question):
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9-]*\b", question.lower())
    return [word for word in words if word not in STOP_WORDS and len(word) > 2]


def _score_paragraph(paragraph, keywords):
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9-]*\b", paragraph.lower())
    counts = Counter(words)
    exact_score = sum(counts.get(keyword, 0) * 3 for keyword in keywords)

    # Light fuzzy matching catches simple plural/suffix differences without AI.
    fuzzy_score = 0
    for keyword in keywords:
        fuzzy_score += sum(1 for word in words if word.startswith(keyword) or keyword.startswith(word))

    return exact_score + fuzzy_score
