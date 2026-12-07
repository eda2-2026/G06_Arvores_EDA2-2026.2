"""Servidor HTTP nativo (stdlib) para visualização interativa de Árvores."""

from __future__ import annotations

import json
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from src.dados import CatalogoArvores
from src.modelos import Produto

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def _estado_para_dict(catalogo: CatalogoArvores) -> dict[str, Any]:
    return {
        "tamanho": len(catalogo.avl),
        "altura_avl": catalogo.avl.altura(),
        "altura_bst": catalogo.bst.altura(),
        "avl_balanceada": catalogo.avl.esta_balanceada(),
        "avl": catalogo.avl.para_dict(),
        "bst": catalogo.bst.para_dict(),
        "produtos": [p.para_dict() for p in catalogo.avl.em_ordem()],
    }


def criar_handler(estado: dict[str, CatalogoArvores]):
    """Cria o handler HTTP vinculado ao estado compartilhado do catálogo."""

    class ArvoreIndexHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            return

        def _enviar_json(self, dados: dict[str, Any], status: int = HTTPStatus.OK) -> None:
            corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def _ler_json(self) -> dict[str, Any]:
            tamanho = int(self.headers.get("Content-Length", "0"))
            bruto = self.rfile.read(tamanho) if tamanho > 0 else b"{}"
            return json.loads(bruto.decode("utf-8"))

        def do_GET(self) -> None:
            parsed = urlparse(self.path)

            if parsed.path in ("/", "/index.html"):
                conteudo = (STATIC_DIR / "index.html").read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(conteudo)))
                self.end_headers()
                self.wfile.write(conteudo)
                return

            catalogo = estado["catalogo"]

            if parsed.path == "/api/estado":
                self._enviar_json(_estado_para_dict(catalogo))
                return

            if parsed.path == "/api/autocompletar":
                params = parse_qs(parsed.query)
                prefixo = params.get("q", [""])[0]
                itens = catalogo.trie.autocompletar(prefixo, limite=10)
                self._enviar_json(
                    {
                        "prefixo": prefixo,
                        "resultados": [p.para_dict() for p in itens],
                    }
                )
                return

            self._enviar_json({"erro": "Rota não encontrada."}, HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            catalogo = estado["catalogo"]
            try:
                payload = self._ler_json()

                if self.path == "/api/inserir":
                    codigo = int(payload["codigo"])
                    nome = str(payload["nome"]).strip()
                    categoria = str(payload.get("categoria", "Geral")).strip() or "Geral"
                    preco = float(payload.get("preco", 0.0))
                    if not nome:
                        raise ValueError("O nome do produto não pode ser vazio.")
                    info = catalogo.cadastrar(Produto(codigo, nome, categoria, preco))
                    self._enviar_json(
                        {
                            "ok": True,
                            "rotacoes_avl": info["rotacoes_avl"],
                            "estado": _estado_para_dict(catalogo),
                        }
                    )
                    return

                if self.path == "/api/remover":
                    codigo = int(payload["codigo"])
                    info = catalogo.remover(codigo)
                    self._enviar_json(
                        {
                            "ok": info["removido"],
                            "rotacoes_avl": info["rotacoes_avl"],
                            "estado": _estado_para_dict(catalogo),
                        }
                    )
                    return

                if self.path == "/api/buscar":
                    codigo = int(payload["codigo"])
                    comp = catalogo.buscar_codigo(codigo)
                    res_avl = comp["avl"]
                    res_bst = comp["bst"]
                    self._enviar_json(
                        {
                            "encontrado": res_avl.encontrado,
                            "produto": res_avl.produto.para_dict() if res_avl.produto else None,
                            "avl": {
                                "comparacoes": res_avl.comparacoes,
                                "caminho": res_avl.caminho,
                            },
                            "bst": {
                                "comparacoes": res_bst.comparacoes,
                                "caminho": res_bst.caminho,
                            },
                        }
                    )
                    return

                if self.path == "/api/intervalo":
                    minimo = int(payload["minimo"])
                    maximo = int(payload["maximo"])
                    itens = catalogo.avl.busca_intervalo(minimo, maximo)
                    self._enviar_json(
                        {
                            "resultados": [p.para_dict() for p in itens],
                            "codigos": [p.codigo for p in itens],
                        }
                    )
                    return

                if self.path == "/api/simular-sequencial":
                    quantidade = max(3, min(15, int(payload.get("quantidade", 10))))
                    novo_catalogo = CatalogoArvores(carregar_iniciais=False)
                    total_rotacoes = 0
                    for i in range(1, quantidade + 1):
                        info = novo_catalogo.cadastrar(
                            Produto(
                                codigo=100 + i,
                                nome=f"Produto Lote {100 + i}",
                                categoria="Lote Sequencial",
                                preco=5.0 * i,
                            )
                        )
                        total_rotacoes += len(info["rotacoes_avl"])
                    estado["catalogo"] = novo_catalogo
                    self._enviar_json(
                        {
                            "ok": True,
                            "quantidade": quantidade,
                            "total_rotacoes_avl": total_rotacoes,
                            "estado": _estado_para_dict(novo_catalogo),
                        }
                    )
                    return

                if self.path == "/api/resetar":
                    estado["catalogo"] = CatalogoArvores(carregar_iniciais=True)
                    self._enviar_json(
                        {
                            "ok": True,
                            "estado": _estado_para_dict(estado["catalogo"]),
                        }
                    )
                    return

                self._enviar_json({"erro": "Endpoint não encontrado."}, HTTPStatus.NOT_FOUND)
            except (KeyError, ValueError, TypeError, json.JSONDecodeError) as err:
                self._enviar_json({"erro": str(err)}, HTTPStatus.BAD_REQUEST)

    return ArvoreIndexHandler


def iniciar_servidor(
    catalogo: CatalogoArvores | None = None,
    host: str = "127.0.0.1",
    port: int = 8001,
    abrir_navegador: bool = True,
) -> None:
    """Inicia o servidor web local para visualização das árvores."""
    estado = {"catalogo": catalogo if catalogo is not None else CatalogoArvores()}
    servidor = ThreadingHTTPServer((host, port), criar_handler(estado))
    url = f"http://{host}:{port}"
    print(f"\nServidor web ArvoreIndex iniciado em {url}")
    print("Pressione Ctrl+C para encerrar.\n")
    if abrir_navegador:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor encerrado.")
    finally:
        servidor.server_close()
