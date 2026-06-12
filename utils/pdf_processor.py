"""
PDF va matn fayllarini o'qib, chunk'larga bo'ladi.
"""
import os
from pathlib import Path
from pypdf import PdfReader
from config import CHUNK_SIZE, CHUNK_OVERLAP


def extract_pdf_pages(pdf_path: str) -> list:
    """PDF fayldan sahifa-sahifa matn chiqaradi."""
    reader = PdfReader(pdf_path)
    filename = Path(pdf_path).name
    pages = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:
            pages.append({
                "text": text,
                "page": page_num,
                "filename": filename,
                "source": pdf_path,
            })

    return pages


def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list:
    """Matnni bir-biriga bir oz qoplayotgan bo'laklarga bo'ladi."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def process_pdf(pdf_path: str) -> list:
    """PDF faylni o'qib, chunk list qaytaradi."""
    pages = extract_pdf_pages(pdf_path)
    all_chunks = []
    idx = 0

    for page in pages:
        for chunk in split_into_chunks(page["text"]):
            if chunk.strip():
                all_chunks.append({
                    "id": f"{page['filename']}_p{page['page']}_c{idx}",
                    "text": chunk,
                    "filename": page["filename"],
                    "page": page["page"],
                    "source": page["source"],
                })
                idx += 1

    return all_chunks


def process_text_file(file_path: str) -> list:
    """TXT yoki MD faylni o'qib, chunk list qaytaradi."""
    filename = Path(file_path).name
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    all_chunks = []
    for i, chunk in enumerate(split_into_chunks(content)):
        if chunk.strip():
            all_chunks.append({
                "id": f"{filename}_c{i}",
                "text": chunk,
                "filename": filename,
                "page": None,
                "source": file_path,
            })

    return all_chunks


def load_all_documents(data_dir: str = "./data") -> list:
    """data/ papkasidagi barcha hujjatlarni yuklaydi."""
    data_path = Path(data_dir)
    if not data_path.exists():
        data_path.mkdir(parents=True)
        return []

    all_chunks = []
    for file in data_path.iterdir():
        ext = file.suffix.lower()
        if ext == ".pdf":
            chunks = process_pdf(str(file))
            all_chunks.extend(chunks)
            print(f"✅ PDF: {file.name} → {len(chunks)} chunk")
        elif ext in [".txt", ".md"]:
            chunks = process_text_file(str(file))
            all_chunks.extend(chunks)
            print(f"✅ Matn: {file.name} → {len(chunks)} chunk")

    print(f"\nJami: {len(all_chunks)} chunk yuklandi")
    return all_chunks
