"""Implementação de Árvore AVL (auto-balanceada) do zero para EDA2."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from src.arvore_bst import ResultadoBusca
from src.modelos import Produto


@dataclass
class NoAVL:
    """Nó de uma Árvore AVL com altura armazenada em O(1)."""

    produto: Produto
    esquerda: NoAVL | None = None
    direita: NoAVL | None = None
    altura: int = 1


class ArvoreAVL:
    """Árvore Binária de Busca Balanceada (AVL).

    Mantém o fator de balanceamento `FB = altura(esq) - altura(dir)` em
    `{-1, 0, +1}` por meio de rotações simples (LL, RR) e duplas (LR, RL),
    garantindo altura O(log N) mesmo com inserções em ordem crescente.
    """

    def __init__(self) -> None:
        self.raiz: NoAVL | None = None
        self._tamanho: int = 0
        self.ultimas_rotacoes: list[str] = []

    def __len__(self) -> int:
        return self._tamanho

    def vazia(self) -> bool:
        return self.raiz is None

    def altura(self) -> int:
        """Retorna a altura da árvore (vazia = 0)."""
        return self._altura(self.raiz)

    @staticmethod
    def _altura(no: NoAVL | None) -> int:
        return no.altura if no is not None else 0

    @staticmethod
    def _atualizar_altura(no: NoAVL) -> None:
        no.altura = 1 + max(ArvoreAVL._altura(no.esquerda), ArvoreAVL._altura(no.direita))

    @staticmethod
    def _fator_balanceamento(no: NoAVL | None) -> int:
        if no is None:
            return 0
        return ArvoreAVL._altura(no.esquerda) - ArvoreAVL._altura(no.direita)

    def _rotacao_direita(self, y: NoAVL) -> NoAVL:
        x = y.esquerda
        assert x is not None
        t2 = x.direita

        x.direita = y
        y.esquerda = t2

        self._atualizar_altura(y)
        self._atualizar_altura(x)
        return x

    def _rotacao_esquerda(self, x: NoAVL) -> NoAVL:
        y = x.direita
        assert y is not None
        t2 = y.esquerda

        y.esquerda = x
        x.direita = t2

        self._atualizar_altura(x)
        self._atualizar_altura(y)
        return y

    def _rebalancear(self, no: NoAVL) -> NoAVL:
        self._atualizar_altura(no)
        fb = self._fator_balanceamento(no)

        # Caso Esquerda-Esquerda (LL) ou Esquerda-Direita (LR)
        if fb > 1:
            assert no.esquerda is not None
            if self._fator_balanceamento(no.esquerda) < 0:
                self.ultimas_rotacoes.append(f"Dupla Direita (LR) no nó {no.produto.codigo}")
                no.esquerda = self._rotacao_esquerda(no.esquerda)
            else:
                self.ultimas_rotacoes.append(f"Simples à Direita (LL) no nó {no.produto.codigo}")
            return self._rotacao_direita(no)

        # Caso Direita-Direita (RR) ou Direita-Esquerda (RL)
        if fb < -1:
            assert no.direita is not None
            if self._fator_balanceamento(no.direita) > 0:
                self.ultimas_rotacoes.append(f"Dupla Esquerda (RL) no nó {no.produto.codigo}")
                no.direita = self._rotacao_direita(no.direita)
            else:
                self.ultimas_rotacoes.append(f"Simples à Esquerda (RR) no nó {no.produto.codigo}")
            return self._rotacao_esquerda(no)

        return no

    def inserir(self, produto: Produto) -> bool:
        """Insere ou atualiza um produto e rebalanceia o caminho de volta à raiz."""
        self.ultimas_rotacoes = []
        self.raiz, inserido = self._inserir_rec(self.raiz, produto)
        if inserido:
            self._tamanho += 1
        return inserido

    def _inserir_rec(self, no: NoAVL | None, produto: Produto) -> tuple[NoAVL, bool]:
        if no is None:
            return NoAVL(produto=produto), True

        if produto.codigo < no.produto.codigo:
            no.esquerda, inserido = self._inserir_rec(no.esquerda, produto)
        elif produto.codigo > no.produto.codigo:
            no.direita, inserido = self._inserir_rec(no.direita, produto)
        else:
            no.produto = produto
            return no, False

        return self._rebalancear(no), inserido

    def remover(self, codigo: int) -> bool:
        """Remove o produto pelo código mantendo a árvore balanceada."""
        self.ultimas_rotacoes = []
        self.raiz, removido = self._remover_rec(self.raiz, codigo)
        if removido:
            self._tamanho -= 1
        return removido

    def _remover_rec(self, no: NoAVL | None, codigo: int) -> tuple[NoAVL | None, bool]:
        if no is None:
            return None, False

        if codigo < no.produto.codigo:
            no.esquerda, removido = self._remover_rec(no.esquerda, codigo)
        elif codigo > no.produto.codigo:
            no.direita, removido = self._remover_rec(no.direita, codigo)
        else:
            if no.esquerda is None:
                return no.direita, True
            if no.direita is None:
                return no.esquerda, True

            sucessor = no.direita
            while sucessor.esquerda is not None:
                sucessor = sucessor.esquerda
            no.produto = sucessor.produto
            no.direita, _ = self._remover_rec(no.direita, sucessor.produto.codigo)
            removido = True

        if not removido:
            return no, False
        return self._rebalancear(no), True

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

    def busca_intervalo(self, minimo: int, maximo: int) -> list[Produto]:
        """Retorna produtos com código em [minimo, maximo] ordenados."""
        if minimo > maximo:
            minimo, maximo = maximo, minimo
        resultado: list[Produto] = []

        def _visitar(no: NoAVL | None) -> None:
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
        """Percurso Em-ordem (In-order): retorna os produtos ordenados."""
        itens: list[Produto] = []

        def _visitar(no: NoAVL | None) -> None:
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

        def _visitar(no: NoAVL | None) -> None:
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

        def _visitar(no: NoAVL | None) -> None:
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
        fila: deque[NoAVL] = deque([self.raiz])
        while fila:
            atual = fila.popleft()
            itens.append(atual.produto)
            if atual.esquerda is not None:
                fila.append(atual.esquerda)
            if atual.direita is not None:
                fila.append(atual.direita)
        return itens

    def esta_balanceada(self) -> bool:
        """Verifica se todos os nós respeitam |FB| <= 1."""

        def _verificar(no: NoAVL | None) -> bool:
            if no is None:
                return True
            if abs(self._fator_balanceamento(no)) > 1:
                return False
            return _verificar(no.esquerda) and _verificar(no.direita)

        return _verificar(self.raiz)

    def para_dict(self) -> dict | None:
        """Serializa a árvore AVL para JSON com altura e fator de balanceamento."""

        def _serializar(no: NoAVL | None) -> dict | None:
            if no is None:
                return None
            return {
                "codigo": no.produto.codigo,
                "produto": no.produto.para_dict(),
                "altura": no.altura,
                "fator_balanceamento": self._fator_balanceamento(no),
                "esquerda": _serializar(no.esquerda),
                "direita": _serializar(no.direita),
            }

        return _serializar(self.raiz)
