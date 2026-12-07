"""Testes unitários para o mini projeto ArvoreIndex (EDA2 - Árvores)."""

import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from src.arvore_avl import ArvoreAVL
from src.arvore_bst import ArvoreBST
from src.dados import CatalogoArvores, simular_insercao_sequencial
from src.modelos import Produto
from src.trie import Trie
from src.web import criar_handler


def _prod(codigo: int, nome: str | None = None) -> Produto:
    return Produto(codigo, nome or f"Produto {codigo}", "Teste", float(codigo))


class TestArvoreBST(unittest.TestCase):
    def test_insercao_busca_percursos_e_remocao(self) -> None:
        bst = ArvoreBST()
        for codigo in (20, 10, 30, 5, 15, 25, 35):
            self.assertTrue(bst.inserir(_prod(codigo)))

        self.assertEqual(len(bst), 7)
        self.assertEqual(bst.altura(), 3)
        self.assertEqual([p.codigo for p in bst.em_ordem()], [5, 10, 15, 20, 25, 30, 35])
        self.assertEqual([p.codigo for p in bst.pre_ordem()], [20, 10, 5, 15, 30, 25, 35])
        self.assertEqual([p.codigo for p in bst.pos_ordem()], [5, 15, 10, 25, 35, 30, 20])
        self.assertEqual([p.codigo for p in bst.por_nivel()], [20, 10, 30, 5, 15, 25, 35])

        res = bst.buscar(15)
        self.assertTrue(res.encontrado)
        self.assertEqual(res.caminho, [20, 10, 15])
        self.assertEqual(res.comparacoes, 3)

        # Remoção de nó com dois filhos (raiz 20)
        self.assertTrue(bst.remover(20))
        self.assertFalse(bst.buscar(20).encontrado)
        self.assertEqual([p.codigo for p in bst.em_ordem()], [5, 10, 15, 25, 30, 35])

    def test_busca_intervalo(self) -> None:
        bst = ArvoreBST()
        for codigo in (10, 5, 20, 3, 7, 15, 30):
            bst.inserir(_prod(codigo))
        faixa = [p.codigo for p in bst.busca_intervalo(7, 20)]
        self.assertEqual(faixa, [7, 10, 15, 20])


class TestArvoreAVL(unittest.TestCase):
    def test_rotacao_simples_ll_e_rr(self) -> None:
        avl_ll = ArvoreAVL()
        for codigo in (30, 20, 10):
            avl_ll.inserir(_prod(codigo))
        self.assertEqual(avl_ll.raiz.produto.codigo, 20)
        self.assertTrue(avl_ll.esta_balanceada())
        self.assertTrue(any("LL" in r for r in avl_ll.ultimas_rotacoes))

        avl_rr = ArvoreAVL()
        for codigo in (10, 20, 30):
            avl_rr.inserir(_prod(codigo))
        self.assertEqual(avl_rr.raiz.produto.codigo, 20)
        self.assertTrue(avl_rr.esta_balanceada())
        self.assertTrue(any("RR" in r for r in avl_rr.ultimas_rotacoes))

    def test_rotacao_dupla_lr_e_rl(self) -> None:
        avl_lr = ArvoreAVL()
        for codigo in (30, 10, 20):
            avl_lr.inserir(_prod(codigo))
        self.assertEqual(avl_lr.raiz.produto.codigo, 20)
        self.assertTrue(avl_lr.esta_balanceada())
        self.assertTrue(any("LR" in r for r in avl_lr.ultimas_rotacoes))

        avl_rl = ArvoreAVL()
        for codigo in (10, 30, 20):
            avl_rl.inserir(_prod(codigo))
        self.assertEqual(avl_rl.raiz.produto.codigo, 20)
        self.assertTrue(avl_rl.esta_balanceada())
        self.assertTrue(any("RL" in r for r in avl_rl.ultimas_rotacoes))

    def test_insercao_sequencial_e_remocao_mantem_balanceamento(self) -> None:
        avl = ArvoreAVL()
        for codigo in range(1, 32):
            avl.inserir(_prod(codigo))
        self.assertTrue(avl.esta_balanceada())
        self.assertLessEqual(avl.altura(), 6)

        for codigo in (1, 2, 3, 16, 15, 20):
            self.assertTrue(avl.remover(codigo))
            self.assertTrue(avl.esta_balanceada())


class TestTrieECatalogo(unittest.TestCase):
    def test_trie_autocompletar_normalizado_e_remocao(self) -> None:
        trie = Trie()
        cafe1 = _prod(1, "Café Torrado 500g")
        cafe2 = _prod(2, "Café Solúvel 200g")
        leite = _prod(3, "Leite Integral 1L")
        trie.inserir(cafe1)
        trie.inserir(cafe2)
        trie.inserir(leite)

        sugestoes = trie.autocompletar("cafe")
        self.assertEqual({p.codigo for p in sugestoes}, {1, 2})

        self.assertTrue(trie.remover(cafe1))
        self.assertEqual([p.codigo for p in trie.autocompletar("caf")], [2])

    def test_simulacao_sequencial_bst_vs_avl(self) -> None:
        sim = simular_insercao_sequencial(15)
        self.assertEqual(sim["altura_bst"], 15)
        self.assertEqual(sim["altura_avl"], 4)
        self.assertEqual(sim["comparacoes_bst"], 15)
        self.assertLessEqual(sim["comparacoes_avl"], 4)


class TestServidorWebAPI(unittest.TestCase):
    def test_endpoints_principais(self) -> None:
        estado = {"catalogo": CatalogoArvores()}
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), criar_handler(estado))
        port = servidor.server_address[1]
        thread = threading.Thread(target=servidor.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/estado") as resp:
                self.assertEqual(resp.status, 200)
                dados = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(dados["tamanho"], 11)
                self.assertTrue(dados["avl_balanceada"])

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/autocompletar?q=caf") as resp:
                self.assertEqual(resp.status, 200)
                auto = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(auto["resultados"]), 3)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/simular-sequencial",
                data=json.dumps({"quantidade": 10}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                self.assertEqual(resp.status, 200)
                sim = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(sim["estado"]["altura_bst"], 10)
                self.assertEqual(sim["estado"]["altura_avl"], 4)
        finally:
            servidor.shutdown()
            servidor.server_close()


if __name__ == "__main__":
    unittest.main()
