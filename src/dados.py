"""Conjunto de dados realistas e fachada sincronizada (BST, AVL e Trie)."""

from __future__ import annotations

from src.arvore_avl import ArvoreAVL
from src.arvore_bst import ArvoreBST
from src.modelos import Produto
from src.trie import Trie

PRODUTOS_INICIAIS: list[Produto] = [
    Produto(105, "Arroz Integral 1kg", "Grãos", 8.90),
    Produto(102, "Feijão Carioca 1kg", "Grãos", 7.50),
    Produto(115, "Café Torrado 500g", "Bebidas", 18.90),
    Produto(101, "Açúcar Cristal 1kg", "Mercearia", 4.80),
    Produto(103, "Café Solúvel 200g", "Bebidas", 16.40),
    Produto(110, "Leite Integral 1L", "Laticínios", 5.20),
    Produto(120, "Leite Desnatado 1L", "Laticínios", 5.40),
    Produto(108, "Macarrão Espaguete 500g", "Massas", 4.20),
    Produto(112, "Azeite Extra Virgem 500ml", "Óleos", 34.90),
    Produto(118, "Café Gourmet em Grãos 1kg", "Bebidas", 49.90),
    Produto(125, "Queijo Minas Frescal 500g", "Laticínios", 22.50),
]


class CatalogoArvores:
    """Mantém BST, AVL e Trie sincronizadas para um catálogo de produtos."""

    def __init__(self, carregar_iniciais: bool = True) -> None:
        self.bst = ArvoreBST()
        self.avl = ArvoreAVL()
        self.trie = Trie()
        if carregar_iniciais:
            for produto in PRODUTOS_INICIAIS:
                self.cadastrar(produto)

    def cadastrar(self, produto: Produto) -> dict:
        """Insere ou atualiza um produto nos três índices."""
        anterior = self.avl.buscar(produto.codigo)
        if anterior.encontrado and anterior.produto is not None:
            self.trie.remover(anterior.produto)

        novo_bst = self.bst.inserir(produto)
        self.avl.inserir(produto)
        self.trie.inserir(produto)
        return {
            "novo": novo_bst,
            "rotacoes_avl": list(self.avl.ultimas_rotacoes),
            "altura_bst": self.bst.altura(),
            "altura_avl": self.avl.altura(),
        }

    def remover(self, codigo: int) -> dict:
        """Remove um produto pelo código dos três índices."""
        busca = self.avl.buscar(codigo)
        if not busca.encontrado or busca.produto is None:
            return {"removido": False, "rotacoes_avl": []}

        self.trie.remover(busca.produto)
        self.bst.remover(codigo)
        self.avl.remover(codigo)
        return {
            "removido": True,
            "produto": busca.produto,
            "rotacoes_avl": list(self.avl.ultimas_rotacoes),
            "altura_bst": self.bst.altura(),
            "altura_avl": self.avl.altura(),
        }

    def buscar_codigo(self, codigo: int) -> dict:
        """Busca o código na BST e na AVL para comparar eficiência."""
        res_bst = self.bst.buscar(codigo)
        res_avl = self.avl.buscar(codigo)
        return {
            "bst": res_bst,
            "avl": res_avl,
        }


def simular_insercao_sequencial(quantidade: int = 15) -> dict:
    """Compara inserção em ordem crescente na BST vs Árvore AVL."""
    bst = ArvoreBST()
    avl = ArvoreAVL()
    total_rotacoes = 0

    for i in range(1, quantidade + 1):
        prod = Produto(
            codigo=100 + i,
            nome=f"Item Lote {100 + i}",
            categoria="Lote Sequencial",
            preco=10.0 + i,
        )
        bst.inserir(prod)
        avl.inserir(prod)
        total_rotacoes += len(avl.ultimas_rotacoes)

    alvo = 100 + quantidade
    res_bst = bst.buscar(alvo)
    res_avl = avl.buscar(alvo)

    return {
        "quantidade": quantidade,
        "bst": bst,
        "avl": avl,
        "altura_bst": bst.altura(),
        "altura_avl": avl.altura(),
        "comparacoes_bst": res_bst.comparacoes,
        "comparacoes_avl": res_avl.comparacoes,
        "total_rotacoes_avl": total_rotacoes,
    }
