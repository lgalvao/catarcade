# CatArcade

Apple Arcade Game Catalog project.

## Estrutura do Projeto

- `src/`: Código fonte da aplicação Vue 3.
- `scripts/`: Scripts Python para processamento de dados.
- `data/`: Arquivos de dados (JSON, HTML).
- `public/`: Ativos estáticos para o frontend.

## Como Rodar

### 1. Web Application (Interface)

Instale as dependências e inicie o servidor de desenvolvimento:

```bash
npm install
npm run dev
```

### 2. Processamento de Dados (Scripts Python)

Para atualizar os dados do catálogo, execute os scripts a partir da raiz:

1.  **Parse Wiki**: `python scripts/wiki_parser.py`
2.  **Fetch iTunes**: `python scripts/fetch_itunes.py`
3.  **Merge Catalogs**: `python scripts/merge_catalogs.py`
4.  **Enrich Catalog**: `python scripts/enrich_catalog.py` (atualiza `src/catalog.json`)
5.  **Merge Mackenzie**: `python scripts/merge_mackenzie.py` (atualiza links de jogos)
