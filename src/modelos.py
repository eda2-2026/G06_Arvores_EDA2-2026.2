"""Modelos de domínio para o sistema de índice de produtos."""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Produto:
    """Representa um produto real indexado por código (SKU) e nome."""

    codigo: int
    nome: str
    categoria: str
    preco: float

    def para_dict(self) -> dict:
        """Converte o produto para dicionário serializável em JSON."""
        return asdict(self)
