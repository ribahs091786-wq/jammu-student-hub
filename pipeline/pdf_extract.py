"""PDF text extraction (PyMuPDF) with OCR fallback (Tesseract CLI).
Anything read by OCR is labelled method='ocr', machine_extracted=True, and is never auto-verified."""
import os
import shutil
import subprocess
import tempfile


def needs_ocr(text, pages, min_chars_per_page=40):
    return pages > 0 and len(text.strip()) / pages < min_chars_per_page


def ocr_image(path, lang="eng", timeout=120):
    if not shutil.which("tesseract"):
        raise RuntimeError("Tesseract is not installed")
    r = subprocess.run(["tesseract", path, "stdout", "-l", lang], capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:200])
    return r.stdout


def extract_pdf(path, lang="eng", max_pages=30):
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return {"ok": False, "error": "PyMuPDF is not installed", "method": "none", "text": "", "pages": 0,
                "machine_extracted": False}
    try:
        doc = fitz.open(path)
        pages = len(doc)
        n = min(pages, max_pages)
        text = "\n".join(doc[i].get_text() for i in range(n))
        method = "pdf_text"
        if needs_ocr(text, n):
            parts = []
            with tempfile.TemporaryDirectory() as tmp:
                for i in range(n):
                    png = os.path.join(tmp, f"p{i}.png")
                    doc[i].get_pixmap(dpi=150).save(png)
                    parts.append(ocr_image(png, lang))
            text, method = "\n".join(parts), "ocr"
        return {"ok": True, "pages": pages, "text": text, "method": method, "machine_extracted": True,
                "metadata": dict(doc.metadata or {})}
    except Exception as e:  # corrupt/encrypted PDF etc.
        return {"ok": False, "error": str(e)[:200], "method": "none", "text": "", "pages": 0, "machine_extracted": False}
