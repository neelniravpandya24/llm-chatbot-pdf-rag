
import re
from rank_bm25 import BM25Okapi


def create_chunks(pages, chunk_size=500, overlap=150):
    """Split PDF pages into smaller searchable text chunks."""

    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            chunk_text = text[start:start + chunk_size].strip()

            if chunk_text:
                chunks.append({
                    "page": page["page"],
                    "text": chunk_text
                })

            start += chunk_size - overlap

    return chunks


def retrieve_relevant_chunks(pages, query, top_k=3):
    """Find the most relevant PDF chunks using BM25."""

    chunks = create_chunks(pages)

    if not chunks:
        return []

    tokenized_chunks = [
        re.findall(r"\b\w+\b", chunk["text"].lower())
        for chunk in chunks
    ]

    tokenized_query = re.findall(r"\b\w+\b", query.lower())

    if not tokenized_query:
        return []

    bm25 = BM25Okapi(tokenized_chunks)
    scores = bm25.get_scores(tokenized_query)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for index in ranked_indices[:top_k]:
        if scores[index] > 0:
            results.append(chunks[index])

    return results
