from typing import List, Optional
from qdrant_client.models import PointStruct
from app.database import get_client, create_embedding, COLLECTION_PESSOAS
from app.models.pessoa import Pessoa
import uuid
import logging

logger = logging.getLogger(__name__)


class PessoaRepository:
    """Repository para gerenciar pessoas no Qdrant."""

    @staticmethod
    def create(pessoa_data: dict) -> Pessoa:
        """Criar nova pessoa."""
        try:
            pessoa_id = f"pes_{uuid.uuid4().hex[:8]}"
            pessoa = Pessoa(
                id=pessoa_id,
                nome=pessoa_data['nome']
            )

            # Validate
            pessoa.validate()

            # Generate embedding
            text = pessoa.get_search_text()
            embedding = create_embedding(text)

            # Store in Qdrant
            client = get_client()
            point = PointStruct(
                id=hash(pessoa_id) % (10 ** 8),
                vector=embedding,
                payload=pessoa.to_dict()
            )
            client.upsert(
                collection_name=COLLECTION_PESSOAS,
                points=[point]
            )

            logger.info(f"Pessoa created: {pessoa_id}")
            return pessoa
        except Exception as e:
            logger.error(f"Error creating pessoa: {str(e)}")
            raise

    @staticmethod
    def get_by_id(pessoa_id: str) -> Optional[Pessoa]:
        """Obter pessoa por ID."""
        try:
            client = get_client()
            point_id = hash(pessoa_id) % (10 ** 8)

            # Try to retrieve the point
            points = client.retrieve(
                collection_name=COLLECTION_PESSOAS,
                ids=[point_id]
            )

            if points and len(points) > 0:
                payload = points[0].payload
                return Pessoa.from_dict(payload)

            return None
        except Exception as e:
            logger.error(f"Error getting pessoa {pessoa_id}: {str(e)}")
            return None

    @staticmethod
    def get_all() -> List[Pessoa]:
        """Obter todas as pessoas."""
        try:
            client = get_client()

            # Retrieve all points (paginated)
            points, _ = client.scroll(
                collection_name=COLLECTION_PESSOAS,
                limit=100
            )

            pessoas = []
            for point in points:
                pessoas.append(Pessoa.from_dict(point.payload))

            return pessoas
        except Exception as e:
            logger.error(f"Error getting all pessoas: {str(e)}")
            return []

    @staticmethod
    def update(pessoa_id: str, pessoa_data: dict) -> Optional[Pessoa]:
        """Atualizar pessoa."""
        try:
            # Get existing pessoa
            existing = PessoaRepository.get_by_id(pessoa_id)
            if not existing:
                return None

            # Update fields
            nome = pessoa_data.get('nome', existing.nome)

            pessoa = Pessoa(
                id=pessoa_id,
                nome=nome
            )

            # Validate
            pessoa.validate()

            # Generate embedding
            text = pessoa.get_search_text()
            embedding = create_embedding(text)

            # Update in Qdrant
            client = get_client()
            point = PointStruct(
                id=hash(pessoa_id) % (10 ** 8),
                vector=embedding,
                payload=pessoa.to_dict()
            )
            client.upsert(
                collection_name=COLLECTION_PESSOAS,
                points=[point]
            )

            logger.info(f"Pessoa updated: {pessoa_id}")
            return pessoa
        except Exception as e:
            logger.error(f"Error updating pessoa {pessoa_id}: {str(e)}")
            raise

    @staticmethod
    def delete(pessoa_id: str) -> bool:
        """Deletar pessoa."""
        try:
            client = get_client()
            point_id = hash(pessoa_id) % (10 ** 8)

            client.delete(
                collection_name=COLLECTION_PESSOAS,
                points_selector=[point_id]
            )

            logger.info(f"Pessoa deleted: {pessoa_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting pessoa {pessoa_id}: {str(e)}")
            return False

    @staticmethod
    def exists(pessoa_id: str) -> bool:
        """Verificar se pessoa existe."""
        return PessoaRepository.get_by_id(pessoa_id) is not None

