from typing import List, Optional
from app.repositories.pedido_repository import PedidoRepository
from app.repositories.pessoa_repository import PessoaRepository
from app.repositories.produto_repository import ProdutoRepository
from app.models.pedido import Pedido
from app.models.pedido_item import PedidoItem
import logging

logger = logging.getLogger(__name__)


class PedidoService:
    """Service para gerenciar lógica de negócio de pedidos."""

    @staticmethod
    def criar_pedido(id_pessoa: str, itens_data: List[dict]) -> Pedido:
        """Criar novo pedido com validações."""
        try:
            # Validate pessoa exists
            pessoa = PessoaRepository.get_by_id(id_pessoa)
            if not pessoa:
                raise ValueError(f"Pessoa {id_pessoa} not found")

            # Validate and process itens
            itens = []
            valor_total = 0.0

            for item_data in itens_data:
                produto_id = item_data['id_produto']
                quantidade = item_data['quantidade']

                # Validate produto exists
                produto = ProdutoRepository.get_by_id(produto_id)
                if not produto:
                    raise ValueError(f"Produto {produto_id} not found")

                # Validate stock
                if produto.quantidade < quantidade:
                    raise ValueError(f"Insufficient stock for produto {produto_id}. Available: {produto.quantidade}, Requested: {quantidade}")

                # Create item
                item = PedidoItem(
                    id_produto=produto_id,
                    quantidade=quantidade
                )
                item.validate()
                itens.append(item)

                # Calculate valor
                valor_total += produto.valor * quantidade

            # Create pedido
            pedido_data = {
                'id_pessoa': id_pessoa,
                'valor': valor_total,
                'itens': [item.to_dict() for item in itens]
            }

            pedido = PedidoRepository.create(pedido_data)

            # Decrease stock for all items
            for item in itens:
                ProdutoRepository.decrease_quantity(item.id_produto, item.quantidade)

            logger.info(f"Pedido created: {pedido.id}")
            return pedido
        except Exception as e:
            logger.error(f"Error creating pedido: {str(e)}")
            raise

    @staticmethod
    def obter_pedido(pedido_id: str) -> Optional[Pedido]:
        """Obter pedido por ID."""
        try:
            pedido = PedidoRepository.get_by_id(pedido_id)
            if not pedido:
                logger.warning(f"Pedido not found: {pedido_id}")
            return pedido
        except Exception as e:
            logger.error(f"Error getting pedido: {str(e)}")
            raise

    @staticmethod
    def listar_pedidos() -> List[Pedido]:
        """Listar todos os pedidos."""
        try:
            return PedidoRepository.get_all()
        except Exception as e:
            logger.error(f"Error listing pedidos: {str(e)}")
            raise

    @staticmethod
    def listar_pedidos_pessoa(pessoa_id: str) -> List[Pedido]:
        """Listar pedidos de uma pessoa."""
        try:
            # Validate pessoa exists
            pessoa = PessoaRepository.get_by_id(pessoa_id)
            if not pessoa:
                raise ValueError(f"Pessoa {pessoa_id} not found")

            return PedidoRepository.get_by_pessoa_id(pessoa_id)
        except Exception as e:
            logger.error(f"Error listing pedidos for pessoa: {str(e)}")
            raise

    @staticmethod
    def deletar_pedido(pedido_id: str) -> bool:
        """Deletar pedido."""
        try:
            # Get pedido before deletion to restore stock
            pedido = PedidoRepository.get_by_id(pedido_id)
            if not pedido:
                return False

            # Restore stock for all items
            for item in pedido.itens:
                produto = ProdutoRepository.get_by_id(item.id_produto)
                if produto:
                    # Manually restore by updating quantity
                    produto.quantidade += item.quantidade
                    from qdrant_client.models import PointStruct
                    from app.database import get_client, create_embedding, COLLECTION_PRODUTOS

                    text = produto.get_search_text()
                    embedding = create_embedding(text)
                    client = get_client()
                    point = PointStruct(
                        id=hash(produto.id) % (10 ** 8),
                        vector=embedding,
                        payload=produto.to_dict()
                    )
                    client.upsert(
                        collection_name=COLLECTION_PRODUTOS,
                        points=[point]
                    )

            # Delete pedido
            result = PedidoRepository.delete(pedido_id)
            if result:
                logger.info(f"Pedido deleted and stock restored: {pedido_id}")
            return result
        except Exception as e:
            logger.error(f"Error deleting pedido: {str(e)}")
            raise

    @staticmethod
    def calcular_valor_total(itens_data: List[dict]) -> float:
        """Calcular valor total de itens."""
        try:
            valor_total = 0.0
            for item_data in itens_data:
                produto_id = item_data['id_produto']
                quantidade = item_data['quantidade']

                produto = ProdutoRepository.get_by_id(produto_id)
                if not produto:
                    raise ValueError(f"Produto {produto_id} not found")

                valor_total += produto.valor * quantidade

            return valor_total
        except Exception as e:
            logger.error(f"Error calculating total value: {str(e)}")
            raise

