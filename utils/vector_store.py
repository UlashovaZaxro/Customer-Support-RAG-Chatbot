"""
ChromaDB vector store - hujjatlarni saqlash va semantik qidiruv.
"""
import chromadb
from chromadb.utils import embedding_functions
from config import CHROMA_PATH, COLLECTION_NAME, TOP_K_RESULTS


class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.embed_fn = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self.embed_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def add_documents(self, chunks: list, batch_size: int = 100) -> None:
        """Chunk'larni vector store'ga qo'shadi."""
        if not chunks:
            return

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i : i + batch_size]
            ids = [c["id"] for c in batch]
            docs = [c["text"] for c in batch]
            metas = [
                {
                    "filename": c["filename"],
                    "page": str(c["page"]) if c["page"] else "N/A",
                    "source": c["source"],
                }
                for c in batch
            ]

            # Mavjud IDlarni o'tkazib yuborish
            existing = set(self.collection.get(ids=ids)["ids"])
            new_idx = [j for j, id_ in enumerate(ids) if id_ not in existing]

            if new_idx:
                self.collection.add(
                    ids=[ids[j] for j in new_idx],
                    documents=[docs[j] for j in new_idx],
                    metadatas=[metas[j] for j in new_idx],
                )
            print(f"  {min(i + batch_size, len(chunks))}/{len(chunks)} chunk qo'shildi...", end="\r")

        print(f"\n✅ Jami {self.collection.count()} chunk saqlandi.")

    def search(self, query: str, n_results: int = TOP_K_RESULTS) -> list:
        """Semantik qidiruv - eng mos chunk'larni qaytaradi."""
        count = self.collection.count()
        if count == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(n_results, count),
            include=["documents", "metadatas", "distances"],
        )

        output = []
        if results["documents"]:
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                output.append({
                    "text": doc,
                    "filename": meta.get("filename", "Noma'lum"),
                    "page": meta.get("page", "N/A"),
                    "score": round(1 - dist, 3),
                })
        return output

    def get_count(self) -> int:
        return self.collection.count()

    def get_files(self) -> list:
        if self.collection.count() == 0:
            return []
        results = self.collection.get(include=["metadatas"])
        return sorted(set(m.get("filename", "") for m in results["metadatas"]))

    def clear(self) -> None:
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self.embed_fn,
            metadata={"hnsw:space": "cosine"},
        )
