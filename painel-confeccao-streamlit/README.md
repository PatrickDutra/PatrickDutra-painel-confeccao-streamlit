
# Painel de Confecção — Streamlit (Demo + DB-ready)

Este projeto entrega um painel interativo (Streamlit) para **Vendas, Produção e Estoque**.
Você pode rodar em **modo Demo (CSV)** ou apontar para um banco **DB_URL** (PostgreSQL/MySQL compatível via SQLAlchemy).

## 1) Rodar localmente (Demo)
```bash
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Acesse http://localhost:8501 e escolha **Demo (CSV)** no menu lateral.

## 2) Rodar com banco (DB_URL)
- Crie no banco as tabelas/views equivalentes a:
  - `dim_produto`, `fato_custos`, `fato_vendas`, `fato_estoque_mov`, `fato_pedidos`
- Exporte a variável `DB_URL` (exemplos):
  - PostgreSQL: `export DB_URL=postgresql+psycopg2://user:pass@host:5432/fashion`
  - MySQL: `export DB_URL=mysql+pymysql://user:pass@host:3306/fashion`
- Rode o app e selecione **Banco (DB_URL)** no menu lateral.

> **Dica**: crie views agregadas (e.g., `v_estoque_atual`, `v_vendas_resumo`) para performance.

## 3) Docker
```bash
docker build -t painel-confeccao .
docker run --rm -p 8501:8501 -e DB_URL=$DB_URL painel-confeccao
```

## 4) Estrutura
- `app.py` — app Streamlit com filtros, KPIs e tabelas/gráficos.
- `data/` — CSVs de demonstração (carregados no modo Demo).
- `.env.example` — exemplo de variável `DB_URL`.

## 5) Requisitos
- Python 3.10+
- Streamlit, Pandas, SQLAlchemy, (psycopg2-binary para Postgres, PyMySQL para MySQL)

## 6) Próximos passos
- Adicionar página “Produção” detalhada (etapas/lead time/OTIF).
- Configurar **materialized views** + refresh agendado.
- Criar alertas (estoque baixo, margem negativa) via email/WhatsApp.
