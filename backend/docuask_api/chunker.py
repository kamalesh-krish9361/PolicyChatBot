import re

def chunk_text_by_words(text: str, chunk_size: int = 400, overlap: int = 50):
    """
    Splits text into overlapping word windows.
    Default: ~400 words with 50-word overlap (FR-11).
    """
    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_words = words[start:end]
        chunks.append(" ".join(chunk_words))
        if end == len(words):
            break
        start += (chunk_size - overlap)
    return chunks

def create_document_chunks(pages, chunk_size: int = 400, overlap: int = 50):
    """
    Takes list of (page_num, page_text) tuples and returns list of dicts:
    [{ 'page': int, 'chunk_index': int, 'text': str }]
    """
    all_chunks = []
    chunk_index = 0

    for page_num, page_text in pages:
        if not page_text:
            continue
        # If page text is within chunk_size, keep as a single chunk
        words = page_text.split()
        if len(words) <= chunk_size:
            all_chunks.append({
                'page': page_num,
                'chunk_index': chunk_index,
                'text': page_text
            })
            chunk_index += 1
        else:
            page_chunks = chunk_text_by_words(page_text, chunk_size=chunk_size, overlap=overlap)
            for c_text in page_chunks:
                all_chunks.append({
                    'page': page_num,
                    'chunk_index': chunk_index,
                    'text': c_text
                })
                chunk_index += 1

    return all_chunks
