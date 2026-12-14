import re
import os
import zipfile
import xml.etree.ElementTree as ET
import pypdf

def clean_text(text: str) -> str:
    """Strip hidden or control characters and normalise whitespace (FR-15)."""
    if not text:
        return ""
    # Remove control characters except standard whitespace
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    # Normalize whitespaces
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def extract_from_pdf(file_path: str):
    """
    Extract text per page using pypdf (FR-10).
    Detects scanned or image-only PDFs (FR-13).
    Returns list of tuples: [(page_number, page_text)]
    """
    pages = []
    total_text_length = 0
    try:
        reader = pypdf.PdfReader(file_path)
        for idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            cleaned = clean_text(page_text)
            total_text_length += len(cleaned)
            pages.append((idx + 1, cleaned))
    except Exception as e:
        raise ValueError(f"Corrupt or unreadable PDF: {str(e)}")

    if total_text_length < 10:
        raise ValueError("Scanned or image-only PDF: The document contains almost no extractable text. DocuAsk requires text-based documents.")

    return pages

def extract_from_docx(file_path: str):
    """
    Extract text from DOCX file.
    """
    try:
        with zipfile.ZipFile(file_path) as z:
            xml_content = z.read('word/document.xml')
            tree = ET.fromstring(xml_content)
            paragraphs = []
            for node in tree.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
                texts = [t.text for t in node.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t') if t.text]
                if texts:
                    paragraphs.append(''.join(texts))
            full_text = '\n\n'.join(paragraphs)
            cleaned = clean_text(full_text)
            if len(cleaned) < 10:
                raise ValueError("DOCX contains no extractable text.")
            return [(1, cleaned)]
    except Exception as e:
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")

def extract_from_txt_or_md(file_path: str):
    """Extract text from TXT or MD files."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        cleaned = clean_text(content)
        if len(cleaned) < 5:
            raise ValueError("Document contains no readable text.")
        return [(1, cleaned)]
    except Exception as e:
        raise ValueError(f"Failed to read text file: {str(e)}")

def extract_document_pages(file_path: str, file_type: str):
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf' or 'pdf' in file_type.lower():
        return extract_from_pdf(file_path)
    elif ext in ['.docx'] or 'word' in file_type.lower():
        return extract_from_docx(file_path)
    elif ext in ['.txt', '.md'] or 'text' in file_type.lower():
        return extract_from_txt_or_md(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}. DocuAsk supports PDF, DOCX, TXT, and MD.")
