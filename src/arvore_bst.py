"""Implementação de Árvore Binária de Busca (BST) do zero para EDA2."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from src.modelos import Produto


@dataclass
class NoBST:
    """Nó de uma Árvore Binária de Busca."""

    produto: Produto
    esquerda: NoBST | None = None
    direita: NoBST | None = None


@dataclass
class ResultadoBusca:
    """Resultado detalhado de uma busca na árvore."""

    encontrado: bool
    produto: Produto | None
    comparacoes: int
    caminho: list[int]


class ArvoreBST:
    """Árvore Binária de Busca (BST) sem balanceamento automático.

    Útil para comparar diretamente com a Árvore AVL em cenários reais
    onde códigos chegam em ordem crescente e causam degeneração da árvore.
    """

    def __init__(self) -> None:
        self.raiz: NoBST | None = None
        self._tamanho: int = 0

    def __len__(self) -> int:
        return self._tamanho

    def vazia(self) -> bool:
        return self.raiz is None

    def altura(self) -> int:
        """Retorna a altura da árvore (árvore vazia = 0, apenas raiz = 1)."""
        return self._altura_no(self.raiz)

    def _altura_no(self, no: NoBST | None) -> int:
        if no is None:
            return 0
        return 1 + max(self._altura_no(no.esquerda), self._altura_no(no.direita))

    def inserir(self, produto: Produto) -> bool:
        """Insere ou atualiza um produto pelo código. Retorna True se novo nó."""
        if self.raiz is None:
            self.raiz = NoBST(produto=produto)
            self._tamanho += 1
            return True

        atual = self.raiz
        while True:
            if produto.codigo < atual.produto.codigo:
                if atual.esquerda is None:
                    atual.esquerda = NoBST(produto=produto)
                    self._tamanho += 1
                    return True
                atual = atual.esquerda
            elif produto.codigo > atual.produto.codigo:
                if atual.direita is None:
                    atual.direita = NoBST(produto=produto)
                    self._tamanho += 1
                    return True
                atual = atual.direita
            else:
                atual.produto = produto
                return False

    def buscar(self, codigo: int) -> ResultadoBusca:
        """Busca um produto pelo código registrando comparações e caminho."""
        atual = self.raiz
        comparacoes = 0
        caminho: list[int] = []

        while atual is not None:
            caminho.append(atual.produto.codigo)
            comparacoes += 1
            if codigo == atual.produto.codigo:
                return ResultadoBusca(
                    encontrado=True,
                    produto=atual.produto,
                    comparacoes=comparacoes,
                    caminho=caminho,
                )
            if codigo < atual.produto.codigo:
                atual = atual.esquerda
            else:
                atual = atual.direita

        return ResultadoBusca(
            encontrado=False,
            produto=None,
            comparacoes=comparacoes,
            caminho=caminho,
        )

    def remover(self, codigo: int) -> bool:
        """Remove o nó com o código informado. Retorna True se removido."""
        self.raiz, removido = self._remover_rec(self.raiz, codigo)
        if removido:
            self._tamanho -= 1
        return removido

    def _remover_rec(self, no: NoBST | None, codigo: int) -> tuple[NoBST | None, bool]:
        if no is None:
            return None, False

        if codigo < no.produto.codigo:
            no.esquerda, removido = self._remover_rec(no.esquerda, codigo)
            return no, removido
        if codigo > no.produto.codigo:
            no.direita, removido = self._remover_rec(no.direita, codigo)
            return no, removido

        if no.esquerda is None:
            return no.direita, True
        if no.direita is None:
            return no.esquerda, True

        sucessor = no.direita
        while sucessor.esquerda is not None:
            sucessor = sucessor.esquerda
        no.produto = sucessor.produto
        no.direita, _ = self._remover_rec(no.direita, sucessor.produto.codigo)
        return no, True

    def busca_intervalo(self, minimo: int, maximo: int) -> list[Produto]:
        """Retorna produtos com código em [minimo, maximo] ordenados por código."""
        if minimo > maximo:
            minimo, maximo = maximo, minimo
        resultado: list[Produto] = []

        def _visitar(no: NoBST | None) -> None:
            if no is None:
                return
            if minimo < no.produto.codigo:
                _visitar(no.esquerda)
            if minimo <= no.produto.codigo <= maximo:
                resultado.append(no.produto)
            if no.produto.codigo < maximo:
                _visitar(no.direita)

        _visitar(self.raiz)
        return resultado

    def em_ordem(self) -> list[Produto]:
        """Percurso Em-ordem (In-order): retorna os produtos ordenados pelo código."""
        itens: list[Produto] = []

        def _visitar(no: NoBST | None) -> None:
            if no is None:
                return
            _visitar(no.esquerda)
            itens.append(no.produto)
            _visitar(no.direita)

        _visitar(self.raiz)
        return itens

    def pre_ordem(self) -> list[Produto]:
        """Percurso Pré-ordem (Pre-order)."""
        itens: list[Produto] = []

        def _visitar(no: NoBST | None) -> None:
            if no is None:
                return
            itens.append(no.produto)
            _visitar(no.esquerda)
            _visitar(no.direita)

        _visitar(self.raiz)
        return itens

    def pos_ordem(self) -> list[Produto]:
        """Percurso Pós-ordem (Post-order)."""
        itens: list[Produto] = []

        def _visitar(no: NoBST | None) -> None:
            if no is None:
                return
            _visitar(no.esquerda)
            _visitar(no.direita)
            itens.append(no.produto)

        _visitar(self.raiz)
        return itens

    def por_nivel(self) -> list[Produto]:
        """Percurso em Largura / Por Nível (BFS na árvore)."""
        if self.raiz is None:
            return []
        itens: list[Produto] = []
        fila: deque[NoBST] = deque([self.raiz])
        while fila:
            atual = fila.popleft()
            itens.append(atual.produto)
            if atual.esquerda is not None:
                fila.append(atual.esquerda)
            if atual.direita is not None:
                fila.append(atual.direita)
        return itens

    def para_dict(self) -> dict | None:
        """Serializa a estrutura hierárquica da árvore para JSON."""

        def _serializar(no: NoBST | None) -> dict | None:
            if no is None:
                return None
            return {
                "codigo": no.produto.codigo,
                "produto": no.produto.para_dict(),
                "altura": self._altura_no(no),
                "fator_balanceamento": self._altura_no(no.esquerda) - self._altura_no(no.direita),
                "esquerda": _serializar(no.esquerda),
                "direita": _serializar(no.direita),
            }

        return _serializar(self.raiz)
