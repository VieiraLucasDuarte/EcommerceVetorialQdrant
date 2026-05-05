from fastapi import APIRouter, HTTPException
from app.services.pedido_service import PedidoService
from app.schemas.pedido import PedidoCreate, PedidoResponse, PedidoUpdateResponse
from typing import List

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


@router.post("", response_model=PedidoResponse, status_code=201)
async def criar_pedido(pedido_data: PedidoCreate):
    """Criar novo pedido com validações de pessoa, produtos e estoque."""
    try:
        pedido = PedidoService.criar_pedido(
            id_pessoa=pedido_data.id_pessoa,
            itens_data=[item.dict() for item in pedido_data.itens]
        )
        return PedidoResponse(
            id=pedido.id,
            id_pessoa=pedido.id_pessoa,
            valor=pedido.valor,
            itens=[{"id_produto": item.id_produto, "quantidade": item.quantidade} for item in pedido.itens]
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{pedido_id}", response_model=PedidoResponse)
async def obter_pedido(pedido_id: str):
    """Obter pedido por ID."""
    try:
        pedido = PedidoService.obter_pedido(pedido_id)
        if not pedido:
            raise HTTPException(status_code=404, detail="Pedido not found")
        return PedidoResponse(
            id=pedido.id,
            id_pessoa=pedido.id_pessoa,
            valor=pedido.valor,
            itens=[{"id_produto": item.id_produto, "quantidade": item.quantidade} for item in pedido.itens]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=List[PedidoResponse])
async def listar_pedidos():
    """Listar todos os pedidos."""
    try:
        pedidos = PedidoService.listar_pedidos()
        return [
            PedidoResponse(
                id=p.id,
                id_pessoa=p.id_pessoa,
                valor=p.valor,
                itens=[{"id_produto": item.id_produto, "quantidade": item.quantidade} for item in p.itens]
            )
            for p in pedidos
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/pessoa/{pessoa_id}", response_model=List[PedidoResponse])
async def listar_pedidos_pessoa(pessoa_id: str):
    """Listar pedidos de uma pessoa específica."""
    try:
        pedidos = PedidoService.listar_pedidos_pessoa(pessoa_id)
        return [
            PedidoResponse(
                id=p.id,
                id_pessoa=p.id_pessoa,
                valor=p.valor,
                itens=[{"id_produto": item.id_produto, "quantidade": item.quantidade} for item in p.itens]
            )
            for p in pedidos
        ]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{pedido_id}", status_code=204)
async def deletar_pedido(pedido_id: str):
    """Deletar pedido e restaurar estoque."""
    try:
        success = PedidoService.deletar_pedido(pedido_id)
        if not success:
            raise HTTPException(status_code=404, detail="Pedido not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

