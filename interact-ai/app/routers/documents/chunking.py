from uuid import uuid4


def chunking(
    cleaned_data: list,
    shop_id: str,
    document_id: str,
    knowledge_base_id: int,
    chunk_size: int = 1000,
    overlap: int = 100
):
    chunks = []
    chunk_index = 0

    for paragraph in cleaned_data:

        text = paragraph["content"].strip()
        paragraph_number = paragraph.get("paragraph_number")

        if not text:
            continue

        words = text.split()

        start = 0

        while start < len(words):
            end = start + chunk_size

            chunk_text = " ".join(words[start:end])

            chunks.append({
                "chunk_id": str(uuid4()),
                "shop_id": shop_id,
                "document_id": document_id,
                "knowledge_base_id": knowledge_base_id,
                "paragraph_number": paragraph_number,
                "chunk_index": chunk_index,
                "text": chunk_text,
                "character_count": len(chunk_text)
            })

            chunk_index += 1

            if end >= len(words):
                break

            start = end - overlap

    return chunks