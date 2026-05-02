from pathlib import Path
import os

import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
CHROMA_PATH = BASE_DIR / "chroma_db"
COLLECTION_NAME = "math_acquisitions"

SECRETS_PATH = BASE_DIR.parent / ".secrets"
load_dotenv(SECRETS_PATH)

API_GATEWAY_KEY = os.getenv("API_GATEWAY_KEY")


def get_embedding_function() -> OpenAIEmbeddingFunction:
    """Create the embedding function used for querying ChromaDB."""
    if not API_GATEWAY_KEY:
        raise ValueError("API_GATEWAY_KEY not found. Check your 05_src/.secrets file.")

    return OpenAIEmbeddingFunction(
        api_key="any value",
        model_name="text-embedding-3-small",
        api_base="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
        default_headers={"x-api-key": API_GATEWAY_KEY},
    )


def get_collection():
    """Load the persistent ChromaDB collection."""
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    embedding_function = get_embedding_function()

    return client.get_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_function,
    )


def search_acquisitions(query: str, n_results: int = 3) -> list[dict]:
    """
    Search the acquisition vector database.

    Args:
        query: Student question or topic description.
        n_results: Number of closest acquisitions to return.

    Returns:
        A list of matching acquisitions with metadata and distance score.
    """
    collection = get_collection()

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
    )

    matches = []

    for index in range(len(results["ids"][0])):
        metadata = results["metadatas"][0][index]
        document = results["documents"][0][index]
        distance = results["distances"][0][index]

        matches.append(
            {
                "id": metadata["acquisition_id"],
                "grade": metadata["grade"],
                "unit": metadata["unit"],
                "topic": metadata["topic"],
                "learning_outcome": metadata["learning_outcome"],
                "document": document,
                "distance": distance,
            }
        )

    return matches


def format_acquisition_results(matches: list[dict]) -> str:
    """Format search results for display in the chat interface."""
    if not matches:
        return "No matching acquisition found."

    formatted_results = []

    for match in matches:
        formatted_results.append(
            f"Acquisition: {match['id']}\n"
            f"Grade: {match['grade']}\n"
            f"Unit: {match['unit']}\n"
            f"Topic: {match['topic']}\n"
            f"Learning outcome: {match['learning_outcome']}\n"
            f"Distance score: {match['distance']:.4f}"
        )

    return "\n\n---\n\n".join(formatted_results)


if __name__ == "__main__":
    test_query = "Two bells ring every 12 and 18 minutes. When will they ring together again?"

    matches = search_acquisitions(test_query)
    print(format_acquisition_results(matches))