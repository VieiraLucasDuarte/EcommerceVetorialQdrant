from pydantic import BaseModel, Field
from typing import Optional


class PessoaCreate(BaseModel):
    """Schema para criação de Pessoa."""
    nome: str = Field(..., min_length=1, description="Nome da pessoa")

    model_config = {
        "json_schema_extra": {
            "example": {
                "nome": "João Silva"
            }
        }
    }


class PessoaUpdate(BaseModel):
    """Schema para atualização de Pessoa."""
    nome: Optional[str] = Field(None, min_length=1, description="Nome da pessoa")

    model_config = {
        "json_schema_extra": {
            "example": {
                "nome": "João da Silva"
            }
        }
    }


class PessoaResponse(BaseModel):
    """Schema para resposta de Pessoa."""
    id: str
    nome: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "pes_1",
                "nome": "João Silva"
            }
        }
    }
