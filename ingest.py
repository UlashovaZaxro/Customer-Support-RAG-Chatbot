"""
Hujjatlarni vector store'ga yuklash skripti.

Ishlatish:
    python ingest.py           # data/ papkasidagi barcha hujjatlarni yuklash
    python ingest.py --clear   # Eski indeksni o'chirib, qaytadan yuklash
    python ingest.py --status  # Hozirgi holat
"""
import argparse
from utils.pdf_processor import load_all_documents
from utils.vector_store import VectorStore


def show_status(vs):
    files = vs.get_files()
    print(f"\n{'='*45}")
    print(f"  Vector Store Holati")
    print(f"{'='*45}")
    print(f"  Jami chunk: {vs.get_count()}")
    print(f"  Fayllar ({len(files)} ta):")
    for f in files:
        print(f"    • {f}")
    print(f"{'='*45}\n")


def main():
    parser = argparse.ArgumentParser(description="RAG hujjatlarni yuklash")
    parser.add_argument("--clear", action="store_true", help="Eski indeksni o'chirish")
    parser.add_argument("--status", action="store_true", help="Holat ko'rish")
    parser.add_argument("--dir", default="./data", help="Hujjatlar papkasi")
    args = parser.parse_args()

    vs = VectorStore()

    if args.status:
        show_status(vs)
        return

    if args.clear:
        print("Eski indeks o'chirilmoqda...")
        vs.clear()

    chunks = load_all_documents(args.dir)
    if not chunks:
        print(f"\nHujjat topilmadi: '{args.dir}' papkasiga PDF/TXT fayl qo'ying.")
        return

    vs.add_documents(chunks)
    show_status(vs)
    print("Tayyor! Dasturni ishga tushirish: python -m streamlit run app.py")


if __name__ == "__main__":
    main()
