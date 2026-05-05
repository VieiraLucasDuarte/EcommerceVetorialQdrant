from dataclasses import dataclass, asdict


@dataclass
class Pessoa:
    """Modelo de Pessoa para a API de e-commerce."""
    id: str
    nome: str

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Pessoa":
        """Create instance from dictionary."""
        return cls(**data)

    def get_search_text(self) -> str:
        """Get text for embedding creation."""
        return self.nome

    def validate(self) -> bool:
        """Validate pessoa data."""
        if not self.id or not isinstance(self.id, str):
            raise ValueError("Pessoa id must be a non-empty string")
        if not self.nome or not isinstance(self.nome, str):
            raise ValueError("Pessoa nome must be a non-empty string")
        return True

