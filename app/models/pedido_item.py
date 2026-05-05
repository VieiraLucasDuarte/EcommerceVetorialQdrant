from dataclasses import dataclass, asdict


@dataclass
class PedidoItem:
    """Modelo de Item do Pedido."""
    id_produto: str
    quantidade: int

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "PedidoItem":
        """Create instance from dictionary."""
        return cls(**data)

    def validate(self) -> bool:
        """Validate pedido item data."""
        if not self.id_produto or not isinstance(self.id_produto, str):
            raise ValueError("PedidoItem id_produto must be a non-empty string")
        if not isinstance(self.quantidade, int) or self.quantidade <= 0:
            raise ValueError("PedidoItem quantidade must be a positive integer")
        return True

