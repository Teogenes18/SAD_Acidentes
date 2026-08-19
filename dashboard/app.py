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

def filtro_ou_tudo(coluna, selecionados, todas_opcoes):
    if not selecionados:
        return pd.Series(True, index=dados.index)  # não restringe
    return coluna.isin(selecionados)

dados_filtrados = dados[
    filtro_ou_tudo(dados["ano"], ano, anos) &
    filtro_ou_tudo(dados["uf"], uf, ufs) &
    filtro_ou_tudo(dados["periodo_dia"], periodo, periodos) &
    filtro_ou_tudo(dados["br"], br, brs)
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
    .groupby(["br", "uf"])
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

por_rodovia["br_uf"] = (
    "BR "
    + por_rodovia["br"].astype("Int64").astype(str)
    + "/"
    + por_rodovia["uf"]
)

grafico_rodovia = px.bar(
    por_rodovia,
    x="br_uf",
    y="acidentes",
    title="Top 10 rodovias",
    labels={
        "br_uf": "Rodovia/UF",
        "acidentes": "Acidentes"
    },
    text_auto=True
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

st.subheader(
    "Índice de Prioridade por Rodovia"
)

st.caption(
    "O índice combina, para cada rodovia, valores "
    "normalizados (0 a 1) de acidentes, mortos e "
    "feridos, ponderados pelos pesos escolhidos "
    "abaixo. Ele é relativo ao recorte filtrado "
    "e serve como ferramenta de apoio à decisão, "
    "não como medida absoluta de risco."
)

peso_col1, peso_col2, peso_col3 = st.columns(3)

peso_acidentes = peso_col1.slider(
    "Peso: Acidentes",
    min_value=0.0,
    max_value=5.0,
    value=1.0,
    step=0.1
)

peso_mortos = peso_col2.slider(
    "Peso: Mortos",
    min_value=0.0,
    max_value=5.0,
    value=1.0,
    step=0.1
)

peso_feridos = peso_col3.slider(
    "Peso: Feridos",
    min_value=0.0,
    max_value=5.0,
    value=1.0,
    step=0.1
)

indice_rodovia = (
    dados_filtrados
    .groupby(["br", "uf"])
    .agg(
        acidentes=("id", "count"),
        mortos=("mortos", "sum"),
        feridos=("feridos", "sum")
    )
    .reset_index()
)

indice_rodovia["br_uf"] = (
    "BR "
    + indice_rodovia["br"].astype("Int64").astype(str)
    + "/"
    + indice_rodovia["uf"]
)

def normalizar(serie):
    """
    Normaliza uma série para o intervalo 0-1
    (min-max). Se todos os valores forem iguais
    (amplitude zero), retorna 0 para evitar
    divisão por zero.
    """
    amplitude = serie.max() - serie.min()

    if amplitude == 0:
        return serie * 0

    return (serie - serie.min()) / amplitude

if len(indice_rodovia) > 0:

    indice_rodovia["acidentes_norm"] = normalizar(
        indice_rodovia["acidentes"]
    )

    indice_rodovia["mortos_norm"] = normalizar(
        indice_rodovia["mortos"]
    )

    indice_rodovia["feridos_norm"] = normalizar(
        indice_rodovia["feridos"]
    )

    soma_pesos = (
        peso_acidentes + peso_mortos + peso_feridos
    )

    if soma_pesos == 0:
        indice_rodovia["indice_prioridade"] = 0.0
    else:
        indice_rodovia["indice_prioridade"] = (
            (
                indice_rodovia["acidentes_norm"] * peso_acidentes
                + indice_rodovia["mortos_norm"] * peso_mortos
                + indice_rodovia["feridos_norm"] * peso_feridos
            )
            / soma_pesos
        )

    indice_rodovia = indice_rodovia.sort_values(
        "indice_prioridade",
        ascending=False
    )

    top_indice = indice_rodovia.head(10)

    grafico_indice = px.bar(
        top_indice,
        x="br_uf",
        y="indice_prioridade",
        title="Top 10 rodovias por índice de prioridade",
        labels={
            "br_uf": "Rodovia/UF",
            "indice_prioridade": "Índice de prioridade"
        },
        hover_data=["acidentes", "mortos", "feridos"]
    )

    st.plotly_chart(
        grafico_indice,
        use_container_width=True
    )

    st.dataframe(
        top_indice[
            [
                "br_uf",
                "acidentes",
                "mortos",
                "feridos",
                "indice_prioridade"
            ]
        ].rename(
            columns={
                "br_uf": "Rodovia/UF",
                "acidentes": "Acidentes",
                "mortos": "Mortos",
                "feridos": "Feridos",
                "indice_prioridade": "Índice de Prioridade"
            }
        ),
        use_container_width=True,
        hide_index=True
    )

    rodovia_prioritaria = (
        indice_rodovia.iloc[0]["br_uf"]
    )

    indice_valor = (
        indice_rodovia.iloc[0]["indice_prioridade"]
    )

    st.info(
        "Considerando os pesos escolhidos, a "
        + rodovia_prioritaria
        + " é a rodovia mais prioritária no recorte "
        + "atual, com índice de prioridade de "
        + f"{indice_valor:.2f}"
        + " (escala de 0 a 1)."
    )

st.caption(
    "Os resultados mostram concentrações "
    "observadas nos dados. Eles não "
    "comprovam causalidade."
)