import chromadb
from chromadb.config import Settings
from pathlib import Path
import json

def create_vector_store():
    """
    Create a Chroma vector store with award descriptions.
    """
    # Load processed awards
    awards_file = Path("data/processed_awards.json")
    if not awards_file.exists():
        print("No processed awards found. Run data processor first.")
        return None

    with open(awards_file, 'r') as f:
        awards = json.load(f)

    # Initialize Chroma client
    client = chromadb.PersistentClient(path="./chroma_db")

    # Create or get collection
    collection = client.get_or_create_collection(name="awards")

    # Add awards to collection
    documents = []
    metadatas = []
    ids = []

    for i, award in enumerate(awards):
        # Create document text from award info
        doc_text = f"{award.get('title', '')} {award.get('description', '')} "
        doc_text += f"Eligibility: {' '.join(award.get('eligibility', []))}"

        documents.append(doc_text)
        metadatas.append({
            "title": award.get("title", "Unknown"),
            "url": award.get("url", ""),
            "amount": str(award.get("amount", "")),
            "deadline": str(award.get("deadline", "")),
            "tags": ",".join(award.get("tags", []))
        })
        ids.append(f"award_{i}")

    # Add to collection
    if documents:
        collection.upsert(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

        print(f"Added {len(documents)} awards to vector store")
        return collection

    return None

def search_awards(query, n_results=5):
    """
    Search for awards using semantic search.
    """
    client = chromadb.PersistentClient(path="./chroma_db")

    try:
        collection = client.get_collection(name="awards")
    except:
        print("No vector store found. Run create_vector_store() first.")
        return []

    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )

    awards = []
    if results['documents'] and results['documents'][0]:
        for i in range(len(results['documents'][0])):
            awards.append({
                "title": results['metadatas'][0][i].get('title'),
                "url": results['metadatas'][0][i].get('url'),
                "amount": results['metadatas'][0][i].get('amount'),
                "deadline": results['metadatas'][0][i].get('deadline'),
                "tags": results['metadatas'][0][i].get('tags', '').split(','),
                "relevance_score": results['distances'][0][i] if 'distances' in results else None
            })

    return awards

if __name__ == "__main__":
    create_vector_store()
