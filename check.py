"""Deterministic, sentence-level support checker based on word overlap."""

import argparse
import json
import re
from pathlib import Path


THRESHOLD = 0.5
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "because", "but", "by",
    "can", "do", "for", "from", "has", "have", "if", "in", "into", "is",
    "it", "its", "of", "on", "or", "our", "so", "that", "the", "their",
    "then", "there", "this", "to", "us", "was", "we", "were", "will",
    "with", "you", "your",
}


def split_sentences(text):
    """Split on sentence-ending punctuation followed by whitespace or end."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def content_words(sentence):
    words = (word for word in re.findall(r"[a-z]+", sentence.lower()) if word not in STOPWORDS)
    return {word[:-1] if len(word) > 3 and word.endswith("s") else word for word in words}


def numbers(sentence):
    return set(re.findall(r"\d+(?:[.,]\d+)?", sentence))


def check(reference_text, answer_text):
    reference_sentences = split_sentences(reference_text)
    claims = []

    for claim in split_sentences(answer_text):
        words = content_words(claim)
        best_sentence = None
        best_score = 0.0
        for reference in reference_sentences:
            overlap = len(words & content_words(reference)) / len(words) if words else 0.0
            if best_sentence is None or overlap > best_score:
                best_sentence = reference
                best_score = overlap

        number_check = numbers(claim).issubset(numbers(best_sentence or ""))
        verdict = "supported" if best_score > THRESHOLD and number_check else "not_supported"
        claims.append({
            "claim": claim,
            "verdict": verdict,
            "matched_reference_sentence": best_sentence,
            "score": round(best_score, 4),
        })

    supported_count = sum(claim["verdict"] == "supported" for claim in claims)
    if supported_count == len(claims) and claims:
        overall = "supported"
    elif supported_count == 0:
        overall = "not_supported"
    else:
        overall = "partial"

    return {"claims": claims, "overall_verdict": overall}


def main():
    parser = argparse.ArgumentParser(description="Check answer sentences against reference text.")
    parser.add_argument("reference_file", type=Path)
    parser.add_argument("answer")
    args = parser.parse_args()

    result = check(args.reference_file.read_text(encoding="utf-8"), args.answer)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
