"""Normalize extracted document text before chunking."""

from __future__ import annotations

import re
import unicodedata

_HYPHEN_LINEBREAK = re.compile(r"(\w)-\n(\w)")
_MULTI_SPACE = re.compile(r"[ \t]+")
_MULTI_NEWLINE = re.compile(r"\n{3,}")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]")


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = _HYPHEN_LINEBREAK.sub(r"\1\2", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL_CHARS.sub("", text)
    text = _MULTI_SPACE.sub(" ", text)
    text = _MULTI_NEWLINE.sub("\n\n", text)
    return text.strip()


def clean_extracted_data(extracted_data: list[dict]) -> list[dict]:
    cleaned_data: list[dict] = []

    for item in extracted_data:
        cleaned_item = dict(item)
        cleaned_item["content"] = clean_text(item.get("content", ""))
        if cleaned_item["content"]:
            cleaned_data.append(cleaned_item)

    return cleaned_data
