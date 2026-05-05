from fastapi import APIRouter, HTTPException, Query
from app.services.produto_service import ProdutoService
from app.schemas.produto import ProdutoCreate, ProdutoUpdate, ProdutoResponse, ProdutosBuscaResponse
from typing import List

router = APIRouter(prefix="/produtos", tags=["produtos"])


@router.post("", response_model=ProdutoResponse, status_code=201)
async def criar_produto(produto_data: ProdutoCreate):
    """Criar novo produto."""
    try:
        produto = ProdutoService.criar_produto(
            nome=produto_data.nome,
            descricao=produto_data.descricao,
            valor=produto_data.valor,
            quantidade=produto_data.quantidade
        )
        return ProdutoResponse(
            id=produto.id,
            nome=produto.nome,
            descricao=produto.descricao,
            valor=produto.valor,
            quantidade=produto.quantidade
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{produto_id}", response_model=ProdutoResponse)
async def obter_produto(produto_id: str):
    """Obter produto por ID."""
    try:
        produto = ProdutoService.obter_produto(produto_id)
        if not produto:
            raise HTTPException(status_code=404, detail="Produto not found")
        return ProdutoResponse(
            id=produto.id,
            nome=produto.nome,
            descricao=produto.descricao,
            valor=produto.valor,
            quantidade=produto.quantidade
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=List[ProdutoResponse])
async def listar_produtos():
    """Listar todos os produtos."""
    try:
        produtos = ProdutoService.listar_produtos()
        return [
            ProdutoResponse(
                id=p.id,
                nome=p.nome,
                descricao=p.descricao,
                valor=p.valor,
                quantidade=p.quantidade
            )
            for p in produtos
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{produto_id}", response_model=ProdutoResponse)
async def atualizar_produto(produto_id: str, produto_data: ProdutoUpdate):
    """Atualizar produto."""
    try:
        produto = ProdutoService.atualizar_produto(
            produto_id=produto_id,
            nome=produto_data.nome,
            descricao=produto_data.descricao,
            valor=produto_data.valor,
            quantidade=produto_data.quantidade
        )
        if not produto:
            raise HTTPException(status_code=404, detail="Produto not found")
        return ProdutoResponse(
            id=produto.id,
            nome=produto.nome,
            descricao=produto.descricao,
            valor=produto.valor,
            quantidade=produto.quantidade
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{produto_id}", status_code=204)
async def deletar_produto(produto_id: str):
    """Deletar produto."""
    try:
        success = ProdutoService.deletar_produto(produto_id)
        if not success:
            raise HTTPException(status_code=404, detail="Produto not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/busca/semantica", response_model=List[ProdutosBuscaResponse])
async def buscar_produtos_semantica(texto: str = Query(..., min_length=1), limit: int = Query(10, ge=1, le=100)):
    """Busca semântica de produtos."""
    try:
        resultados = ProdutoService.buscar_produtos(texto, limit)
        return [
            ProdutosBuscaResponse(
                id=r['id'],
                nome=r['nome'],
                descricao=r['descricao'],
                valor=r['valor'],
                quantidade=r['quantidade'],
                score=r['score']
            )
            for r in resultados
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
