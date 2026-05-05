from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Qdrant configuration
QDRANT_URL = "http://localhost:6333"
VECTOR_SIZE = 384  # all-MiniLM-L6-v2 output size
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# Collection names
COLLECTION_PRODUTOS = "produtos"
COLLECTION_PESSOAS = "pessoas"
COLLECTION_PEDIDOS = "pedidos"

# Global instances
client: Optional[QdrantClient] = None
embedding_model: Optional[SentenceTransformer] = None


def get_client() -> QdrantClient:
    """Get or create Qdrant client instance."""
    global client
    if client is None:
        client = QdrantClient(QDRANT_URL)
    return client


def get_embedding_model() -> SentenceTransformer:
    """Get or create embedding model instance."""
    global embedding_model
    if embedding_model is None:
        embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return embedding_model


def create_embedding(text: str) -> list:
    """Create embedding for given text."""
    model = get_embedding_model()
    embedding = model.encode(text, convert_to_tensor=False)
    return embedding.tolist()


def initialize_database():
    """Initialize Qdrant client and create collections if they don't exist."""
    try:
        client = get_client()
        logger.info("Connected to Qdrant successfully")

        # Initialize embedding model
        get_embedding_model()
        logger.info(f"Loaded embedding model {EMBEDDING_MODEL_NAME}")

        # Create collections
        _create_collection_if_not_exists(client, COLLECTION_PRODUTOS)
        _create_collection_if_not_exists(client, COLLECTION_PESSOAS)
        _create_collection_if_not_exists(client, COLLECTION_PEDIDOS)

        logger.info("All collections initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise


def _create_collection_if_not_exists(client: QdrantClient, collection_name: str):
    """Create a collection if it doesn't exist."""
    try:
        # Check if collection exists
        collections = client.get_collections()
        collection_names = [col.name for col in collections.collections]

        if collection_name in collection_names:
            logger.info(f"Collection '{collection_name}' already exists")
            return

        # Create collection
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            ),
        )
        logger.info(f"Collection '{collection_name}' created successfully")
    except Exception as e:
        logger.error(f"Error creating collection '{collection_name}': {str(e)}")
        raise


def delete_collection(collection_name: str):
    """Delete a collection."""
    try:
        client = get_client()
        client.delete_collection(collection_name)
        logger.info(f"Collection '{collection_name}' deleted successfully")
    except Exception as e:
        logger.error(f"Error deleting collection '{collection_name}': {str(e)}")


def reset_database():
    """Reset all collections."""
    try:
        for collection in [COLLECTION_PRODUTOS, COLLECTION_PESSOAS, COLLECTION_PEDIDOS]:
            try:
                delete_collection(collection)
            except:
                pass
        initialize_database()
        logger.info("Database reset successfully")
    except Exception as e:
        logger.error(f"Error resetting database: {str(e)}")
        raise
