import re

def clean_text(text: str) -> str:
    # Replace multiple spaces and tabs with a single space
    text = re.sub(r"[ \t]+", " ", text)

    # Normalize multiple newlines
    text = re.sub(r"\n+", "\n", text)

    # Remove unwanted control characters
    text = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", text)

    # Remove leading and trailing whitespace
    text = text.strip()

    return text


def clean_extracted_data(extracted_data: list[dict]) -> list[dict]:
    cleaned_data = []

    for item in extracted_data:
        cleaned_item = item.copy()
        cleaned_item["content"] = clean_text(item["content"])

        if cleaned_item["content"]:
            cleaned_data.append(cleaned_item)

    return cleaned_data