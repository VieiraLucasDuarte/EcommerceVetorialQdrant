from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Produto:
    """Modelo de Produto para a API de e-commerce."""
    id: str
    nome: str
    descricao: str
    valor: float
    quantidade: int

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Produto":
        """Create instance from dictionary."""
        return cls(**data)

    def get_search_text(self) -> str:
        """Get text for embedding creation."""
        return f"{self.nome} {self.descricao}"

    def validate(self) -> bool:
        """Validate produto data."""
        if not self.id or not isinstance(self.id, str):
            raise ValueError("Produto id must be a non-empty string")
        if not self.nome or not isinstance(self.nome, str):
            raise ValueError("Produto nome must be a non-empty string")
        if not self.descricao or not isinstance(self.descricao, str):
            raise ValueError("Produto descricao must be a non-empty string")
        if not isinstance(self.valor, (int, float)) or self.valor < 0:
            raise ValueError("Produto valor must be a non-negative number")
        if not isinstance(self.quantidade, int) or self.quantidade < 0:
            raise ValueError("Produto quantidade must be a non-negative integer")
        return True

