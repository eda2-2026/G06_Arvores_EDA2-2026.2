"""Implementação de Trie (Árvore de Prefixos) para autocompletar por nome."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

from src.modelos import Produto


def _normalizar(texto: str) -> str:
    """Remove acentos e converte para minúsculas para busca amigável."""
    decomposto = unicodedata.normalize("NFD", texto.strip().lower())
    return "".join(ch for ch in decomposto if unicodedata.category(ch) != "Mn")


@dataclass
class NoTrie:
    """Nó de uma Trie indexando caracteres de nomes de produtos."""

    filhos: dict[str, NoTrie] = field(default_factory=dict)
    produtos: dict[int, Produto] = field(default_factory=dict)


class Trie:
    """Árvore de Prefixos (Trie) para busca e autocompletar de nomes em O(M).

    Onde M é o tamanho do prefixo consultado, independente do número total
    de produtos cadastrados.
    """

    def __init__(self) -> None:
        self.raiz = NoTrie()

    def inserir(self, produto: Produto) -> None:
        """Indexa o nome completo do produto (e suas palavras) na Trie."""
        chave = _normalizar(produto.nome)
        if not chave:
            return
        self._inserir_chave(chave, produto)

    def _inserir_chave(self, chave: str, produto: Produto) -> None:
        atual = self.raiz
        for caractere in chave:
            if caractere not in atual.filhos:
                atual.filhos[caractere] = NoTrie()
            atual = atual.filhos[caractere]
        atual.produtos[produto.codigo] = produto

    def remover(self, produto: Produto) -> bool:
        """Remove o produto associado ao nome da Trie."""
        chave = _normalizar(produto.nome)
        atual = self.raiz
        caminho: list[tuple[NoTrie, str]] = []
        for caractere in chave:
            if caractere not in atual.filhos:
                return False
            caminho.append((atual, caractere))
            atual = atual.filhos[caractere]

        if produto.codigo not in atual.produtos:
            return False

        del atual.produtos[produto.codigo]
        for pai, caractere in reversed(caminho):
            filho = pai.filhos[caractere]
            if not filho.produtos and not filho.filhos:
                del pai.filhos[caractere]
            else:
                break
        return True

    def buscar_exato(self, nome: str) -> list[Produto]:
        """Retorna produtos cujo nome normalizado casa exatamente com `nome`."""
        no = self._caminhar_prefixo(nome)
        if no is None:
            return []
        return sorted(no.produtos.values(), key=lambda p: p.codigo)

    def autocompletar(self, prefixo: str, limite: int = 10) -> list[Produto]:
        """Retorna até `limite` produtos cujo nome começa com `prefixo`."""
        no = self._caminhar_prefixo(prefixo)
        if no is None:
            return []

        resultados: list[Produto] = []
        self._coletar(no, resultados, limite)
        return sorted(resultados, key=lambda p: (p.nome.lower(), p.codigo))[:limite]

    def _caminhar_prefixo(self, prefixo: str) -> NoTrie | None:
        chave = _normalizar(prefixo)
        atual = self.raiz
        for caractere in chave:
            if caractere not in atual.filhos:
                return None
            atual = atual.filhos[caractere]
        return atual

    def _coletar(self, no: NoTrie, acumulador: list[Produto], limite: int) -> None:
        if len(acumulador) >= limite:
            return
        for produto in no.produtos.values():
            acumulador.append(produto)
            if len(acumulador) >= limite:
                return
        for caractere in sorted(no.filhos.keys()):
            self._coletar(no.filhos[caractere], acumulador, limite)
            if len(acumulador) >= limite:
                return
