from typing import List, Optional
from qdrant_client.models import PointStruct
from app.database import get_client, create_embedding, COLLECTION_PRODUTOS
from app.models.produto import Produto
import uuid
import logging

logger = logging.getLogger(__name__)


class ProdutoRepository:
    """Repository para gerenciar produtos no Qdrant."""

    @staticmethod
    def create(produto_data: dict) -> Produto:
        """Criar novo produto."""
        try:
            produto_id = f"prod_{uuid.uuid4().hex[:8]}"
            produto = Produto(
                id=produto_id,
                nome=produto_data['nome'],
                descricao=produto_data['descricao'],
                valor=produto_data['valor'],
                quantidade=produto_data['quantidade']
            )
            
            # Validate
            produto.validate()
            
            # Generate embedding
            text = produto.get_search_text()
            embedding = create_embedding(text)
            
            # Store in Qdrant
            client = get_client()
            point = PointStruct(
                id=hash(produto_id) % (10 ** 8),  # Convert to positive int
                vector=embedding,
                payload=produto.to_dict()
            )
            client.upsert(
                collection_name=COLLECTION_PRODUTOS,
                points=[point]
            )
            
            logger.info(f"Produto created: {produto_id}")
            return produto
        except Exception as e:
            logger.error(f"Error creating produto: {str(e)}")
            raise

    @staticmethod
    def get_by_id(produto_id: str) -> Optional[Produto]:
        """Obter produto por ID."""
        try:
            client = get_client()
            point_id = hash(produto_id) % (10 ** 8)
            
            # Try to retrieve the point
            points = client.retrieve(
                collection_name=COLLECTION_PRODUTOS,
                ids=[point_id]
            )
            
            if points and len(points) > 0:
                payload = points[0].payload
                return Produto.from_dict(payload)
            
            return None
        except Exception as e:
            logger.error(f"Error getting produto {produto_id}: {str(e)}")
            return None

    @staticmethod
    def get_all() -> List[Produto]:
        """Obter todos os produtos."""
        try:
            client = get_client()
            
            # Retrieve all points (paginated)
            points, _ = client.scroll(
                collection_name=COLLECTION_PRODUTOS,
                limit=100
            )
            
            produtos = []
            for point in points:
                produtos.append(Produto.from_dict(point.payload))
            
            return produtos
        except Exception as e:
            logger.error(f"Error getting all produtos: {str(e)}")
            return []

    @staticmethod
    def update(produto_id: str, produto_data: dict) -> Optional[Produto]:
        """Atualizar produto."""
        try:
            # Get existing product
            existing = ProdutoRepository.get_by_id(produto_id)
            if not existing:
                return None
            
            # Update fields
            nome = produto_data.get('nome', existing.nome)
            descricao = produto_data.get('descricao', existing.descricao)
            valor = produto_data.get('valor', existing.valor)
            quantidade = produto_data.get('quantidade', existing.quantidade)
            
            produto = Produto(
                id=produto_id,
                nome=nome,
                descricao=descricao,
                valor=valor,
                quantidade=quantidade
            )
            
            # Validate
            produto.validate()
            
            # Generate embedding
            text = produto.get_search_text()
            embedding = create_embedding(text)
            
            # Update in Qdrant
            client = get_client()
            point = PointStruct(
                id=hash(produto_id) % (10 ** 8),
                vector=embedding,
                payload=produto.to_dict()
            )
            client.upsert(
                collection_name=COLLECTION_PRODUTOS,
                points=[point]
            )
            
            logger.info(f"Produto updated: {produto_id}")
            return produto
        except Exception as e:
            logger.error(f"Error updating produto {produto_id}: {str(e)}")
            raise

    @staticmethod
    def delete(produto_id: str) -> bool:
        """Deletar produto."""
        try:
            client = get_client()
            point_id = hash(produto_id) % (10 ** 8)
            
            client.delete(
                collection_name=COLLECTION_PRODUTOS,
                points_selector=[point_id]
            )
            
            logger.info(f"Produto deleted: {produto_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting produto {produto_id}: {str(e)}")
            return False

    @staticmethod
    def search_semantic(text: str, limit: int = 10) -> List[dict]:
        """Busca semântica de produtos."""
        try:
            # Generate embedding for search text
            query_embedding = create_embedding(text)
            
            client = get_client()
            
            # Search in Qdrant
            results = client.search(
                collection_name=COLLECTION_PRODUTOS,
                query_vector=query_embedding,
                limit=limit
            )
            
            produtos_encontrados = []
            for result in results:
                produto_dict = result.payload.copy()
                produto_dict['score'] = result.score
                produtos_encontrados.append(produto_dict)
            
            logger.info(f"Semantic search completed with {len(produtos_encontrados)} results")
            return produtos_encontrados
        except Exception as e:
            logger.error(f"Error in semantic search: {str(e)}")
            return []

    @staticmethod
    def decrease_quantity(produto_id: str, quantity: int) -> bool:
        """Diminuir quantidade de produto."""
        try:
            produto = ProdutoRepository.get_by_id(produto_id)
            if not produto:
                logger.warning(f"Produto not found: {produto_id}")
                return False
            
            if produto.quantidade < quantity:
                logger.warning(f"Insufficient quantity for produto {produto_id}")
                return False
            
            # Update quantity
            new_quantity = produto.quantidade - quantity
            produto.quantidade = new_quantity
            
            # Generate embedding
            text = produto.get_search_text()
            embedding = create_embedding(text)
            
            # Update in Qdrant
            client = get_client()
            point = PointStruct(
                id=hash(produto_id) % (10 ** 8),
                vector=embedding,
                payload=produto.to_dict()
            )
            client.upsert(
                collection_name=COLLECTION_PRODUTOS,
                points=[point]
            )
            
            logger.info(f"Produto quantity decreased: {produto_id}")
            return True
        except Exception as e:
            logger.error(f"Error decreasing produto quantity: {str(e)}")
            return False
