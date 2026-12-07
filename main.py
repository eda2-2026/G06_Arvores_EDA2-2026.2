"""Ponto de entrada do mini projeto ArvoreIndex (EDA2 - Árvores)."""

from __future__ import annotations

import argparse

from src.dados import CatalogoArvores, simular_insercao_sequencial
from src.modelos import Produto


def _imprimir_produtos(titulo: str, produtos: list[Produto]) -> None:
    print(f"\n--- {titulo} ({len(produtos)} itens) ---")
    if not produtos:
        print("Nenhum produto encontrado.")
        return
    for p in produtos:
        print(f"  [{p.codigo}] {p.nome:<28} | {p.categoria:<12} | R$ {p.preco:6.2f}")


def executar_demo() -> None:
    """Executa uma demonstração completa de BST, AVL e Trie no terminal."""
    catalogo = CatalogoArvores()
    print("============================================================")
    print("  ArvoreIndex — Mini Projeto de Árvores (EDA2 2026.2)")
    print("  Cenário: Catálogo e Busca Rápida de Produtos")
    print("============================================================")
    print(
        f"Total de produtos: {len(catalogo.avl)} | "
        f"Altura BST: {catalogo.bst.altura()} | Altura AVL: {catalogo.avl.altura()}"
    )

    _imprimir_produtos("Listagem ordenada (Percurso Em-ordem na AVL)", catalogo.avl.em_ordem())

    print("\n--- Busca por Código: 125 (Comparando BST vs AVL) ---")
    comparacao = catalogo.buscar_codigo(125)
    res_bst = comparacao["bst"]
    res_avl = comparacao["avl"]
    print(
        f"  BST -> Encontrado: {res_bst.produto.nome if res_bst.produto else 'Não'} | "
        f"Comparações: {res_bst.comparacoes} | Caminho: {res_bst.caminho}"
    )
    print(
        f"  AVL -> Encontrado: {res_avl.produto.nome if res_avl.produto else 'Não'} | "
        f"Comparações: {res_avl.comparacoes} | Caminho: {res_avl.caminho}"
    )

    print("\n--- Busca por Intervalo de Códigos [105..118] (Poda na AVL) ---")
    faixa = catalogo.avl.busca_intervalo(105, 118)
    for p in faixa:
        print(f"  [{p.codigo}] {p.nome} (R$ {p.preco:.2f})")

    print("\n--- Autocompletar por Prefixo na Trie ('caf') ---")
    sugestoes = catalogo.trie.autocompletar("caf")
    for p in sugestoes:
        print(f"  -> [{p.codigo}] {p.nome}")

    print("\n--- Inserindo Produto 130 e observando Rotação na AVL ---")
    info = catalogo.cadastrar(Produto(130, "Detergente Neutro 500ml", "Limpeza", 2.90))
    rotacoes = info["rotacoes_avl"] or ["Nenhuma rotação necessária"]
    print(f"  Rotações AVL: {', '.join(rotacoes)}")
    print(f"  Altura BST: {info['altura_bst']} | Altura AVL: {info['altura_avl']}")

    print("\n--- Simulação na Vida Real: 15 Códigos Inseridos em Ordem Crescente ---")
    sim = simular_insercao_sequencial(15)
    print(
        f"  BST degenerada -> Altura: {sim['altura_bst']} | "
        f"Comparações até o último item: {sim['comparacoes_bst']}"
    )
    print(
        f"  AVL balanceada -> Altura: {sim['altura_avl']} | "
        f"Comparações até o último item: {sim['comparacoes_avl']} | "
        f"Rotações executadas: {sim['total_rotacoes_avl']}"
    )


def menu_interativo() -> None:
    """Inicia a interface interativa no terminal."""
    catalogo = CatalogoArvores()

    while True:
        print("\n============================================")
        print("  ArvoreIndex (EDA2) — Menu Interativo")
        print("============================================")
        print(f"Produtos: {len(catalogo.avl)} | Altura BST: {catalogo.bst.altura()} | Altura AVL: {catalogo.avl.altura()}")
        print("1. Listar produtos ordenados (Em-ordem AVL)")
        print("2. Buscar produto por código (BST vs AVL)")
        print("3. Autocompletar por nome (Trie)")
        print("4. Busca por intervalo de códigos")
        print("5. Cadastrar novo produto")
        print("6. Remover produto por código")
        print("7. Ver percursos (Pré-ordem, Pós-ordem, Por Nível)")
        print("8. Simular inserção sequencial (BST vs AVL)")
        print("9. Abrir visualizador web interativo")
        print("0. Sair")

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "0":
            print("Encerrando ArvoreIndex. Até mais!")
            break
        elif opcao == "1":
            _imprimir_produtos("Produtos (Em-ordem AVL)", catalogo.avl.em_ordem())
        elif opcao == "2":
            try:
                codigo = int(input("Código do produto: ").strip())
            except ValueError:
                print("Digite um número inteiro válido.")
                continue
            comp = catalogo.buscar_codigo(codigo)
            for nome_idx, res in (("BST", comp["bst"]), ("AVL", comp["avl"])):
                if res.encontrado and res.produto:
                    print(
                        f"  {nome_idx}: [{res.produto.codigo}] {res.produto.nome} "
                        f"(R$ {res.produto.preco:.2f}) | {res.comparacoes} comparações | caminho {res.caminho}"
                    )
                else:
                    print(f"  {nome_idx}: não encontrado ({res.comparacoes} comparações | caminho {res.caminho})")
        elif opcao == "3":
            prefixo = input("Digite o início do nome do produto: ").strip()
            _imprimir_produtos(f"Trie autocompletar '{prefixo}'", catalogo.trie.autocompletar(prefixo))
        elif opcao == "4":
            try:
                inicio = int(input("Código inicial: ").strip())
                fim = int(input("Código final: ").strip())
            except ValueError:
                print("Digite códigos numéricos inteiros.")
                continue
            _imprimir_produtos(
                f"Intervalo [{min(inicio, fim)}..{max(inicio, fim)}]",
                catalogo.avl.busca_intervalo(inicio, fim),
            )
        elif opcao == "5":
            try:
                codigo = int(input("Código (inteiro): ").strip())
                nome = input("Nome do produto: ").strip()
                categoria = input("Categoria: ").strip() or "Geral"
                preco = float(input("Preço (R$): ").strip())
                if not nome:
                    raise ValueError("O nome não pode ser vazio.")
            except ValueError as err:
                print(f"Dados inválidos: {err}")
                continue
            res = catalogo.cadastrar(Produto(codigo, nome, categoria, preco))
            print(f"Produto [{codigo}] {nome} salvo!")
            if res["rotacoes_avl"]:
                print(f"Rotações AVL executadas: {', '.join(res['rotacoes_avl'])}")
        elif opcao == "6":
            try:
                codigo = int(input("Código para remover: ").strip())
            except ValueError:
                print("Digite um código inteiro.")
                continue
            res = catalogo.remover(codigo)
            if res["removido"]:
                print(f"Produto [{codigo}] removido!")
                if res["rotacoes_avl"]:
                    print(f"Rotações AVL: {', '.join(res['rotacoes_avl'])}")
            else:
                print("Código não encontrado.")
        elif opcao == "7":
            print("\nPré-ordem AVL:", [p.codigo for p in catalogo.avl.pre_ordem()])
            print("Pós-ordem AVL:", [p.codigo for p in catalogo.avl.pos_ordem()])
            print("Por nível AVL:", [p.codigo for p in catalogo.avl.por_nivel()])
        elif opcao == "8":
            try:
                qtd = int(input("Quantidade de códigos sequenciais (ex: 15): ").strip() or "15")
            except ValueError:
                qtd = 15
            sim = simular_insercao_sequencial(max(1, qtd))
            print(
                f"\nCom {sim['quantidade']} inserções crescentes:\n"
                f"  BST -> Altura: {sim['altura_bst']} | Comparações pior caso: {sim['comparacoes_bst']}\n"
                f"  AVL -> Altura: {sim['altura_avl']} | Comparações pior caso: {sim['comparacoes_avl']} "
                f"| Rotações: {sim['total_rotacoes_avl']}"
            )
        elif opcao == "9":
            from src.web import iniciar_servidor

            iniciar_servidor(catalogo=catalogo, abrir_navegador=True)
        else:
            print("Opção inválida.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ArvoreIndex — Mini projeto simples de Árvores para EDA2."
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Executa uma demonstração automática de BST, AVL e Trie no terminal.",
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Inicia a interface visual web no navegador.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8001,
        help="Porta do servidor web (padrão: 8001).",
    )
    args = parser.parse_args()

    if args.demo:
        executar_demo()
    elif args.web:
        from src.web import iniciar_servidor

        iniciar_servidor(port=args.port, abrir_navegador=True)
    else:
        menu_interativo()


if __name__ == "__main__":
    main()
