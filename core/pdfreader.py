from pathlib import Path

from pypdf import PdfReader


def read_pdf(path, max_chars=8000):
    """Returns (text, pages_read, total_pages). Raises ValueError if there is no text layer."""
    reader = PdfReader(str(path))
    total = len(reader.pages)
    parts, size, used = [], 0, 0
    for page in reader.pages:
        t = " ".join((page.extract_text() or "").split())
        used += 1
        if t:
            parts.append(t)
            size += len(t)
        if size >= max_chars:
            break
    text = "\n\n".join(parts)[:max_chars]
    if not text.strip():
        raise ValueError("This PDF has no selectable text (it may be a scan), so it can't be summarized.")
    return text, used, total
