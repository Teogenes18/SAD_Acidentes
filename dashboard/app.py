import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

BANCO = "database/warehouse.db"

def carregar_dados():

    conexao = sqlite3.connect(BANCO)

    consulta = """
        SELECT
            f.id,
            t.data,
            t.ano,
            t.mes,
            t.hora,
            t.periodo_dia,

            l.uf,
            l.municipio,

            r.br,

            c.causa_acidente,
            c.tipo_acidente,

            cl.condicao_metereologica,

            f.pessoas,
            f.mortos,
            f.feridos,
            f.ilesos,
            f.veiculos

        FROM fato_acidentes f

        JOIN dim_tempo t
            ON f.id_tempo = t.id_tempo

        JOIN dim_localizacao l
            ON f.id_localizacao = l.id_localizacao

        JOIN dim_rodovia r
            ON f.id_rodovia = r.id_rodovia

        JOIN dim_causa c
            ON f.id_causa = c.id_causa

        JOIN dim_clima cl
            ON f.id_clima = cl.id_clima
    """

    dados = pd.read_sql_query(
        consulta,
        conexao
    )

    conexao.close()

    dados["data"] = pd.to_datetime(
        dados["data"]
    )

    return dados

st.set_page_config(
    page_title="SAD - Acidentes",
    layout="wide"
)

st.title(
    "Sistema de Apoio à Decisão"
)

st.subheader(
    "Acidentes de Trânsito - 2026"
)

dados = carregar_dados()

st.sidebar.title("Filtros")

anos = sorted(
    dados["ano"].unique()
)

ano = st.sidebar.multiselect(
    "Ano",
    anos,
    default=anos
)

ufs = sorted(
    dados["uf"].unique()
)

uf = st.sidebar.multiselect(
    "Estado",
    ufs,
    default=ufs
)

periodos = sorted(
    dados["periodo_dia"].unique()
)

periodo = st.sidebar.multiselect(
    "Período do dia",
    periodos,
    default=periodos
)

brs = sorted(
    dados["br"].dropna().unique()
)

br = st.sidebar.multiselect(
    "Rodovia",
    brs,
    default=brs
)

dados_filtrados = dados[
    (dados["ano"].isin(ano)) &
    (dados["uf"].isin(uf)) &
    (dados["periodo_dia"].isin(periodo)) &
    (dados["br"].isin(br))
]

st.header("Indicadores")

total_acidentes = len(
    dados_filtrados
)

total_mortos = dados_filtrados[
    "mortos"
].sum()

total_feridos = dados_filtrados[
    "feridos"
].sum()

media_pessoas = dados_filtrados[
    "pessoas"
].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Acidentes",
    f"{total_acidentes:,}".replace(
        ",", "."
    )
)

col2.metric(
    "Mortos",
    f"{total_mortos:,}".replace(
        ",", "."
    )
)

col3.metric(
    "Feridos",
    f"{total_feridos:,}".replace(
        ",", "."
    )
)

col4.metric(
    "Média de pessoas",
    f"{media_pessoas:.2f}"
)

st.header(
    "Acidentes por Estado"
)

por_estado = (
    dados_filtrados
    .groupby("uf")
    .size()
    .reset_index(
        name="acidentes"
    )
    .sort_values(
        "acidentes",
        ascending=False
    )
)

grafico_estado = px.bar(
    por_estado,
    x="uf",
    y="acidentes",
    title="Quantidade de acidentes por estado"
)

st.plotly_chart(
    grafico_estado,
    use_container_width=True
)

st.header(
    "Acidentes por Rodovia"
)

por_rodovia = (
    dados_filtrados
    .groupby("br")
    .size()
    .reset_index(
        name="acidentes"
    )
    .sort_values(
        "acidentes",
        ascending=False
    )
    .head(10)
)

grafico_rodovia = px.bar(
    por_rodovia,
    x="br",
    y="acidentes",
    title="Top 10 rodovias"
)

st.plotly_chart(
    grafico_rodovia,
    use_container_width=True
)

st.header(
    "Principais Causas"
)

por_causa = (
    dados_filtrados
    .groupby("causa_acidente")
    .size()
    .reset_index(
        name="acidentes"
    )
    .sort_values(
        "acidentes",
        ascending=False
    )
    .head(10)
)

grafico_causa = px.bar(
    por_causa,
    x="acidentes",
    y="causa_acidente",
    orientation="h",
    title="Top 10 causas"
)

st.plotly_chart(
    grafico_causa,
    use_container_width=True
)

st.header(
    "Acidentes por Período do Dia"
)

por_periodo = (
    dados_filtrados
    .groupby("periodo_dia")
    .size()
    .reset_index(
        name="acidentes"
    )
)

grafico_periodo = px.bar(
    por_periodo,
    x="periodo_dia",
    y="acidentes",
    title="Acidentes por período"
)

st.plotly_chart(
    grafico_periodo,
    use_container_width=True
)

st.header(
    "Condições Meteorológicas"
)

por_clima = (
    dados_filtrados
    .groupby(
        "condicao_metereologica"
    )
    .size()
    .reset_index(
        name="acidentes"
    )
    .sort_values(
        "acidentes",
        ascending=False
    )
    .head(10)
)

grafico_clima = px.bar(
    por_clima,
    x="acidentes",
    y="condicao_metereologica",
    orientation="h",
    title="Acidentes por condição meteorológica"
)

st.plotly_chart(
    grafico_clima,
    use_container_width=True
)

st.header(
    "Apoio à Decisão"
)

if len(por_rodovia) > 0:

    rodovia_principal = (
        por_rodovia.iloc[0]["br"]
    )

    quantidade = (
        por_rodovia.iloc[0]["acidentes"]
    )

    st.info(
        "A BR-"
        + str(int(rodovia_principal))
        + " possui a maior quantidade "
        + "de acidentes entre as "
        + "rodovias apresentadas, "
        + "com "
        + str(quantidade)
        + " ocorrências."
    )

st.caption(
    "Os resultados mostram concentrações "
    "observadas nos dados. Eles não "
    "comprovam causalidade."
)