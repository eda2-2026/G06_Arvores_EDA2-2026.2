# ArvoreIndex — Mini Projeto de Árvores (EDA2 2026.2)

Aplicação prática e simples usando **Árvores** para implementar o **índice e mecanismo de busca de um catálogo real de produtos**, desenvolvida para a disciplina **Estruturas de Dados 2 (EDA2)**.

Todo o projeto foi implementado do zero usando apenas a biblioteca padrão do Python 3 (sem dependências externas).

## Autor

| Nome | Matrícula |
| :--- | :--- |
| Danilo Sarmento Barros | 222008468 |

---

## Problema da Vida Real Modelado

Em supermercados, farmácias e e-commerces, o sistema precisa cadastrar produtos e responder rapidamente a consultas como:
1. **Buscar um produto pelo código (SKU)** com o menor número possível de comparações.
2. **Listar produtos ordenados por código** ou **filtrar uma faixa de códigos** (busca por intervalo com poda).
3. **Autocompletar o nome do produto** conforme o operador ou cliente digita o prefixo (`"caf"`, `"lei"`, etc.).
4. **Evitar degradação de desempenho quando códigos chegam em ordem crescente** (ex.: lotes sequenciais `101, 102, 103...`), comparando diretamente uma **BST comum** com uma **Árvore AVL auto-balanceada**.

---

## Estruturas e Algoritmos Implementados do Zero

| Estrutura | Uso no Sistema | Operações Principais | Complexidade (Busca / Inserção) |
| :--- | :--- | :--- | :--- |
| **BST** (`ArvoreBST`) | Referência sem balanceamento para comparação | Inserção, busca com contagem de comparações, remoção, percursos, busca por intervalo | $O(h)$ — até $O(N)$ no pior caso |
| **AVL** (`ArvoreAVL`) | Índice principal auto-balanceado | Rotações **LL, RR, LR, RL**, remoção balanceada, percursos, busca por intervalo | $O(\log N)$ garantido |
| **Trie** (`Trie`) | Autocompletar por prefixo de nome | Inserção normalizada (sem acento/maiúscula), remoção e autocompletar | $O(M)$, onde $M$ é o tamanho do prefixo |

---

## Estrutura do Repositório

```text
G06_Arvores_EDA2-2026.2/
├── main.py                # Ponto de entrada (CLI interativa, --demo e --web)
├── src/
│   ├── __init__.py
│   ├── modelos.py         # Modelo Produto (código, nome, categoria, preço)
│   ├── arvore_bst.py      # Árvore Binária de Busca (BST) e percursos clássicos
│   ├── arvore_avl.py      # Árvore AVL com rotações LL/RR/LR/RL e rebalanceamento
│   ├── trie.py            # Árvore de Prefixos (Trie) para autocompletar nomes
│   ├── dados.py           # Catálogo inicial de produtos e simulação sequencial
│   └── web.py             # Servidor HTTP nativo com API JSON
├── static/
│   └── index.html         # Visualizador SVG interativo para AVL, BST e Trie
└── tests/
    └── test_arvores.py    # Testes unitários com unittest
```

---

## Como Executar

Pré-requisito: **Python 3.10+** (nenhum `pip install` necessário).

### 1. Modo Demonstração Rápida (Terminal)
Mostra percurso Em-ordem, comparação BST vs AVL, busca por intervalo, autocompletar na Trie, rotação na AVL e simulação de 15 inserções sequenciais:
```bash
python main.py --demo
```

### 2. Menu Interativo no Terminal
```bash
python main.py
```

### 3. Visualizador Web Interativo
Abre o visualizador em `http://127.0.0.1:8001` para alternar entre **AVL** e **BST**, inserir/remover nós observando rotações, destacar caminhos de busca e testar o autocompletar com a **Trie**:
```bash
python main.py --web
```

### 4. Executar os Testes Unitários
```bash
python -m unittest discover -s tests -v
```
