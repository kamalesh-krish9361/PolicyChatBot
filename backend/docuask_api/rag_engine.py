import math
import re
import json
from collections import Counter
from typing import List, Dict, Any, Tuple
from .models import Chunk, Document, SystemConfig

def get_config_val(key: str, default: Any):
    try:
        conf = SystemConfig.objects.filter(key=key).first()
        if conf and conf.value:
            return conf.value
    except Exception:
        pass
    return default

def tokenize(text: str) -> List[str]:
    """Tokenize and normalize words, remove simple punctuation."""
    words = re.findall(r'[a-zA-Z0-9_\-\.]{2,}', text.lower())
    # basic stop words
    stop_words = {
        'the', 'and', 'is', 'in', 'at', 'of', 'a', 'an', 'to', 'for', 'it', 'on', 'with', 'as',
        'this', 'that', 'by', 'from', 'or', 'be', 'are', 'was', 'were', 'will', 'all', 'any',
        'has', 'had', 'have', 'been', 'which', 'who', 'what', 'their', 'our', 'his', 'her'
    }
    return [w for w in words if w not in stop_words]

def compute_tf(tokens: List[str]) -> Dict[str, float]:
    counts = Counter(tokens)
    total = len(tokens) or 1
    return {word: count / total for word, count in counts.items()}

def cosine_similarity(vec1: Dict[str, float], vec2: Dict[str, float]) -> float:
    intersection = set(vec1.keys()) & set(vec2.keys())
    if not intersection:
        return 0.0
    dot_product = sum(vec1[k] * vec2[k] for k in intersection)
    mag1 = math.sqrt(sum(v * v for v in vec1.values()))
    mag2 = math.sqrt(sum(v * v for v in vec2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot_product / (mag1 * mag2)

class LocalVectorStore:
    @staticmethod
    def embed_and_index_chunks(doc: Document, chunks_data: List[Dict[str, Any]]):
        """Indexes chunks for a document."""
        chunk_objects = []
        for c in chunks_data:
            text = c['text']
            tokens = tokenize(text)
            tf_vec = compute_tf(tokens)
            chunk_obj = Chunk(
                doc=doc,
                session_id=doc.session_id,
                page=c['page'],
                chunk_index=c['chunk_index'],
                text=text,
                vector_json=json.dumps(tf_vec)
            )
            chunk_objects.append(chunk_obj)
        Chunk.objects.bulk_create(chunk_objects)

    @staticmethod
    def retrieve_top_k(session_id, question: str, doc_id: str = None, top_k: int = 5, threshold: float = 0.04) -> Tuple[List[Dict[str, Any]], float]:
        """
        Retrieves top-k chunks for a session, optionally filtered by doc_id.
        Applies similarity threshold (FR-20, FR-21).
        Returns (list_of_passages, max_similarity_score).
        """
        q_tokens = tokenize(question)
        if not q_tokens:
            return [], 0.0

        q_vec = compute_tf(q_tokens)

        # Per-session query (FR-40, NFR-24)
        chunks_qs = Chunk.objects.filter(session_id=session_id)
        if doc_id:
            chunks_qs = chunks_qs.filter(doc__doc_id=doc_id)

        scored_chunks = []
        for chk in chunks_qs.select_related('doc'):
            try:
                c_vec = json.loads(chk.vector_json) if chk.vector_json else {}
            except Exception:
                c_vec = {}

            score = cosine_similarity(q_vec, c_vec)

            # Keyword bonus for exact phrase/code matches (e.g. section numbers, specific terms)
            matched_terms = [t for t in q_tokens if t in c_vec]
            if matched_terms:
                bonus = len(matched_terms) / len(q_tokens) * 0.2
                score += bonus

            if score > 0:
                scored_chunks.append((score, chk))

        scored_chunks.sort(key=lambda x: x[0], reverse=True)

        if not scored_chunks:
            return [], 0.0

        max_score = scored_chunks[0][0]

        top_results = []
        for s, chk in scored_chunks[:top_k]:
            if s >= threshold:
                top_results.append({
                    'chunk_id': str(chk.chunk_id),
                    'doc_id': str(chk.doc.doc_id),
                    'document_name': chk.doc.file_name,
                    'page': chk.page,
                    'text': chk.text,
                    'score': round(float(s), 4)
                })

        return top_results, max_score
