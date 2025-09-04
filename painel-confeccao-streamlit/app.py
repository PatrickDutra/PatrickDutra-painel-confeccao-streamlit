
import os
import time
import pandas as pd
from sqlalchemy import create_engine, text
import streamlit as st

st.set_page_config(page_title="Confecção — Painel Interativo", layout="wide")
st.title("📊 Painel — Vendas, Produção e Estoque (Confecção)")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DB_URL_ENV = os.getenv("DB_URL", "")

# -------------------------------
# Utils
# -------------------------------
@st.cache_data(ttl=60)
def load_csv(name: str) -> pd.DataFrame:
    path = os.path.join(DATA_DIR, name)
    return pd.read_csv(path)

@st.cache_data(ttl=60)
def query_db(sql: str, db_url: str):
    eng = create_engine(db_url)
    with eng.connect() as con:
        df = pd.read_sql(text(sql), con)
    return df

def moeda(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X",".")

# -------------------------------
# Fonte de dados
# -------------------------------
st.sidebar.header("⚙️ Configuração")
fonte = st.sidebar.radio("Fonte de dados", ["Demo (CSV)", "Banco (DB_URL)"])
ttl = st.sidebar.slider("Atualização (cache TTL, s)", 15, 300, 60, step=15)
st.session_state["ttl"] = ttl  # só para exibir

if fonte == "Banco (DB_URL)":
    db_url = st.sidebar.text_input("DB_URL", DB_URL_ENV, type="password")
    if not db_url:
        st.warning("Informe a variável de ambiente DB_URL ou cole a string de conexão acima. Caindo para DEMO (CSV).")
        fonte = "Demo (CSV)"

# -------------------------------
# Filtros
# -------------------------------
colf1, colf2, colf3, colf4 = st.columns(4)
modelo_f = colf1.text_input("Modelo contém", "")
cor_f = colf2.text_input("Cor contém", "")
tam_f = colf3.text_input("Tamanho contém", "")
dias = colf4.slider("Período (dias)", 7, 120, 30)

# -------------------------------
# Carregar dados
# -------------------------------
if fonte == "Demo (CSV)":
    dim_produto = load_csv("dim_produto.csv")
    custos = load_csv("fato_custos.csv")
    vendas = load_csv("fato_vendas.csv")
    estoque_mov = load_csv("fato_estoque_mov.csv")
    pedidos = load_csv("fato_pedidos.csv")
else:
    # Espera-se que você tenha as views/tabelas no banco, ajuste os nomes conforme seu schema
    dim_produto = query_db("SELECT * FROM dim_produto", db_url)
    custos = query_db("SELECT * FROM fato_custos", db_url)
    vendas = query_db("SELECT * FROM fato_vendas", db_url)
    estoque_mov = query_db("SELECT * FROM fato_estoque_mov", db_url)
    pedidos = query_db("SELECT * FROM fato_pedidos", db_url)

# Tipos & filtros
vendas["data"] = pd.to_datetime(vendas["data"]).dt.date
estoque_mov["data"] = pd.to_datetime(estoque_mov["data"]).dt.date

data_min = pd.to_datetime("today").date() - pd.Timedelta(days=dias)
mask_prod = (
    dim_produto["modelo"].str.contains(modelo_f, case=False, na=False) &
    dim_produto["cor"].str.contains(cor_f, case=False, na=False) &
    dim_produto["tamanho"].str.contains(tam_f, case=False, na=False)
)
produtos_sel = dim_produto.loc[mask_prod, ["id_produto","modelo","cor","tamanho","sku"]]

vendas_sel = vendas.merge(produtos_sel, on="id_produto", how="inner")
vendas_sel = vendas_sel.loc[vendas_sel["data"] >= data_min]

# KPIs calculados
vendas_sel["receita_liquida"] = vendas_sel["qtd"] * (vendas_sel["preco_unit"] - vendas_sel["desconto"].fillna(0))
custos_merge = custos[["id_produto","custo_tecido","custo_aviamentos","custo_mao_obra","overhead_rate"]]
vendas_kpi = vendas_sel.merge(custos_merge, on="id_produto", how="left")
vendas_kpi["custo_total"] = (
    vendas_kpi["qtd"] *
    (vendas_kpi["custo_tecido"] + vendas_kpi["custo_aviamentos"] + vendas_kpi["custo_mao_obra"] + vendas_kpi["overhead_rate"].fillna(0))
)
vendas_kpi["margem_bruta"] = vendas_kpi["receita_liquida"] - vendas_kpi["custo_total"]

# Estoque atual por produto
mov = estoque_mov.merge(produtos_sel[["id_produto"]], on="id_produto", how="inner")
entradas = mov.query("tipo_mov == 'ENTRADA'").groupby("id_produto")["qtd"].sum()
saidas = mov.query("tipo_mov == 'SAIDA'").groupby("id_produto")["qtd"].sum()
estoque_atual = (entradas - saidas).fillna(0).reset_index()
estoque_atual.columns = ["id_produto","estoque_atual"]
estoque_df = estoque_atual.merge(produtos_sel, on="id_produto", how="left").sort_values("estoque_atual", ascending=False)

# Pedidos abertos
pedidos_sel = pedidos.merge(produtos_sel, on="id_produto", how="inner")
pedidos_abertos = pedidos_sel[~pedidos_sel["status"].isin(["FATURADO","CANCELADO"])]

# -------------------------------
# KPIs
# -------------------------------
receita = float(vendas_kpi["receita_liquida"].sum()) if not vendas_kpi.empty else 0.0
margem = float(vendas_kpi["margem_bruta"].sum()) if not vendas_kpi.empty else 0.0
qtd = int(vendas_kpi["qtd"].sum()) if not vendas_kpi.empty else 0

k1, k2, k3, k4 = st.columns(4)
k1.metric("Receita (período)", moeda(receita))
k2.metric("Margem Bruta", moeda(margem), f"{(margem/receita*100):.1f}%" if receita else None)
k3.metric("Qtd Vendida", f"{qtd:,}".replace(",", "."))
k4.metric("Pedidos em Aberto", f"{len(pedidos_abertos):,}".replace(",", "."))

# -------------------------------
# Gráficos e tabelas
# -------------------------------
st.subheader("Tendência de Vendas (Receita diária)")
serie = vendas_kpi.groupby("data", as_index=False)["receita_liquida"].sum().sort_values("data")
if serie.empty:
    st.info("Sem dados no período/filtragem atual.")
else:
    st.line_chart(serie.set_index("data"))

st.subheader("Top Itens por Receita (modelo/cor/tamanho)")
top = (vendas_kpi.groupby(["modelo","cor","tamanho"], as_index=False)
       .agg(qtd=("qtd","sum"), receita=("receita_liquida","sum"), margem=("margem_bruta","sum"))
       .sort_values("receita", ascending=False).head(25))
st.dataframe(top, use_container_width=True)

st.subheader("Estoque Atual (SKU)")
st.dataframe(estoque_df.head(50), use_container_width=True)

st.subheader("Pedidos em Aberto (Backlog)")
st.dataframe(pedidos_abertos.sort_values("data_prometida").head(50), use_container_width=True)

st.caption(f"Fonte: {fonte} • Cache TTL: {st.session_state['ttl']}s • Para produção use DB_URL e views otimizadas.")
