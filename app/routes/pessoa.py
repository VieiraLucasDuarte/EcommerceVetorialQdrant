from fastapi import APIRouter, HTTPException
from app.services.pessoa_service import PessoaService
from app.schemas.pessoa import PessoaCreate, PessoaUpdate, PessoaResponse
from typing import List

router = APIRouter(prefix="/pessoas", tags=["pessoas"])


@router.post("", response_model=PessoaResponse, status_code=201)
async def criar_pessoa(pessoa_data: PessoaCreate):
    """Criar nova pessoa."""
    try:
        pessoa = PessoaService.criar_pessoa(nome=pessoa_data.nome)
        return PessoaResponse(id=pessoa.id, nome=pessoa.nome)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{pessoa_id}", response_model=PessoaResponse)
async def obter_pessoa(pessoa_id: str):
    """Obter pessoa por ID."""
    try:
        pessoa = PessoaService.obter_pessoa(pessoa_id)
        if not pessoa:
            raise HTTPException(status_code=404, detail="Pessoa not found")
        return PessoaResponse(id=pessoa.id, nome=pessoa.nome)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=List[PessoaResponse])
async def listar_pessoas():
    """Listar todas as pessoas."""
    try:
        pessoas = PessoaService.listar_pessoas()
        return [PessoaResponse(id=p.id, nome=p.nome) for p in pessoas]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{pessoa_id}", response_model=PessoaResponse)
async def atualizar_pessoa(pessoa_id: str, pessoa_data: PessoaUpdate):
    """Atualizar pessoa."""
    try:
        pessoa = PessoaService.atualizar_pessoa(pessoa_id=pessoa_id, nome=pessoa_data.nome)
        if not pessoa:
            raise HTTPException(status_code=404, detail="Pessoa not found")
        return PessoaResponse(id=pessoa.id, nome=pessoa.nome)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{pessoa_id}", status_code=204)
async def deletar_pessoa(pessoa_id: str):
    """Deletar pessoa."""
    try:
        success = PessoaService.deletar_pessoa(pessoa_id)
        if not success:
            raise HTTPException(status_code=404, detail="Pessoa not found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

