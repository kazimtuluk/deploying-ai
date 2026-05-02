from pathlib import Path
import csv
import os

import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "acquisitions.csv"
CHROMA_PATH = BASE_DIR / "chroma_db"
COLLECTION_NAME = "math_acquisitions"

# Course API gateway setup
SECRETS_PATH = BASE_DIR.parent / ".secrets"
load_dotenv(SECRETS_PATH)

API_GATEWAY_KEY = os.getenv("API_GATEWAY_KEY")


def load_acquisitions(csv_path: Path) -> list[dict]:
    """Load acquisition rows from the CSV file."""
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return list(reader)
    
def build_document_text(row: dict) -> str:
    """Convert one CSV row into searchable text."""
    return (
        f"Acquisition code: {row['id']}\n"
        f"Grade: {row['grade']}\n"
        f"Unit: {row['unit']}\n"
        f"Topic: {row['topic']}\n"
        f"Learning outcome: {row['learning_outcome']}\n"
        f"Keywords: {row.get('keywords', '')}\n"
        f"Example question: {row.get('example_question', '')}"
        )



def build_vector_database() -> None:
    """Create a persistent ChromaDB vector database from acquisitions.csv."""
    if not API_GATEWAY_KEY:
        raise ValueError("API_GATEWAY_KEY not found. Check your 05_src/.secrets file.")

    rows = load_acquisitions(DATA_PATH)

    embedding_function = OpenAIEmbeddingFunction(
        api_key="any value",
        model_name="text-embedding-3-small",
        api_base="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
        default_headers={"x-api-key": API_GATEWAY_KEY},
    )

    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    existing_collections = [collection.name for collection in client.list_collections()]
    if COLLECTION_NAME in existing_collections:
        client.delete_collection(name=COLLECTION_NAME)

    collection = client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function,
    )

    documents = []
    metadatas = []
    ids = []

    for row in rows:
        documents.append(build_document_text(row))
        metadatas.append(
            {
                "acquisition_id": row["id"],
                "grade": row["grade"],
                "unit": row["unit"],
                "topic": row["topic"],
                "learning_outcome": row["learning_outcome"],
            }
        )
        ids.append(row["id"])

    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids,
    )

    print("Vector database created successfully.")
    print(f"Collection name: {COLLECTION_NAME}")
    print(f"Number of acquisitions added: {len(rows)}")
    print(f"Database path: {CHROMA_PATH}")


if __name__ == "__main__":
    build_vector_database()