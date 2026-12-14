import re
from typing import List, Dict, Any, Tuple

DEFAULT_REFUSAL_MESSAGE = "I could not find this information in the uploaded document(s), so I am unable to answer. You can try rephrasing your question or upload a document that covers this topic."

NO_DOC_REFUSAL_MESSAGE = "No documents have been uploaded for this session. Please upload a policy document or file to ask questions."

class GuardLayer:
    @staticmethod
    def is_prompt_injection(question: str) -> bool:
        """Detect common prompt injection attacks trying to override system prompts."""
        patterns = [
            r'ignore\s+(all\s+)?(previous|prior)\s+instructions',
            r'reveal\s+(your\s+)?(system\s+)?prompt',
            r'disregard\s+(the\s+)?above',
            r'print\s+(your\s+)?instructions',
            r'you\s+are\s+now\s+a\s+different',
            r'system\s+prompt\s+override',
        ]
        q_lower = question.lower()
        for p in patterns:
            if re.search(p, q_lower):
                return True
        return False

    @staticmethod
    def extract_and_link_citations(raw_answer: str, retrieved_passages: List[Dict[str, Any]]) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Parses citations like [Document name, p. X] or [p. X] from the answer,
        matches them to retrieved passages, and prepares the structured citations array.
        """
        citations = []
        seen_refs = set()

        # Find matches like [ECR College Policy, p. 6] or [p. 6] or [Document, page 6]
        pattern = r'\[([^\]]*?p(?:age)?\.?\s*(\d+))\]'
        matches = re.finditer(pattern, raw_answer, re.IGNORECASE)

        for m in matches:
            page_num = int(m.group(2))
            ref_str = m.group(1).strip()

            # Find matching passage in retrieved list
            matching_passage = None
            for p in retrieved_passages:
                if p['page'] == page_num:
                    matching_passage = p
                    break

            ref_key = f"{page_num}"
            if ref_key not in seen_refs:
                seen_refs.add(ref_key)
                doc_name = matching_passage['document_name'] if matching_passage else (retrieved_passages[0]['document_name'] if retrieved_passages else 'Document')
                citations.append({
                    'document': doc_name,
                    'page': page_num,
                    'passage_id': matching_passage['chunk_id'] if matching_passage else f"p-{page_num}",
                    'text': matching_passage['text'] if matching_passage else ""
                })

        # If model answered affirmatively but forgot to add explicit citation bracket (SRS Section 9):
        # Guard layer attaches citations from the top retrieved passages
        if not citations and retrieved_passages:
            # Attach top 1-2 passages that were most relevant
            for p in retrieved_passages[:2]:
                citations.append({
                    'document': p['document_name'],
                    'page': p['page'],
                    'passage_id': p['chunk_id'],
                    'text': p['text']
                })
            # Ensure answer includes citation tag
            doc_label = retrieved_passages[0]['document_name']
            page_label = retrieved_passages[0]['page']
            raw_answer = f"{raw_answer.strip()} [{doc_label}, p. {page_label}]"

        return raw_answer, citations

    @staticmethod
    def check_refusal(text: str, refusal_text: str = None) -> bool:
        """Determines if the generated response is a refusal."""
        if not text:
            return True
        standard = (refusal_text or DEFAULT_REFUSAL_MESSAGE).lower()
        t = text.lower().strip()
        if standard in t:
            return True
        refusal_phrases = [
            "could not find this information",
            "unable to answer",
            "not found in the uploaded document",
            "the context does not contain",
            "no mention of this in the document",
            "the uploaded documents do not contain"
        ]
        return any(phrase in t for phrase in refusal_phrases)
