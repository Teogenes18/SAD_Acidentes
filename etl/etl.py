import pandas as pd
import sqlite3

ARQUIVO_CSV = "data/acidentes.csv"
BANCO = "database/warehouse.db"

def extrair():

    dados = pd.read_csv(
        ARQUIVO_CSV,
        sep=";",
        encoding="latin1"
    )

    return dados

def transformar(dados):

    dados["data"] = pd.to_datetime(
        dados["data_inversa"],
        dayfirst=True
    )

    numeros = [
        "br",
        "pessoas",
        "mortos",
        "feridos",
        "feridos_leves",
        "feridos_graves",
        "ilesos",
        "ignorados",
        "veiculos"
    ]

    for coluna in numeros:
        dados[coluna] = pd.to_numeric(
            dados[coluna],
            errors="coerce"
        )

    dados["ano"] = dados["data"].dt.year
    dados["mes"] = dados["data"].dt.month

    dados["hora"] = dados["horario"].str[:2].astype(int)

    dados["periodo_dia"] = "Noite"

    dados.loc[
        dados["hora"] < 6,
        "periodo_dia"
    ] = "Madrugada"

    dados.loc[
        (dados["hora"] >= 6) &
        (dados["hora"] < 12),
        "periodo_dia"
    ] = "Manhã"

    dados.loc[
        (dados["hora"] >= 12) &
        (dados["hora"] < 18),
        "periodo_dia"
    ] = "Tarde"

    dados["classificacao_acidente"] = dados[
        "classificacao_acidente"
    ].fillna("Não informado")

    return dados

def carregar(dados):
    conexao = sqlite3.connect(BANCO)
    cursor = conexao.cursor()

    cursor.execute(
        "DROP TABLE IF EXISTS fato_acidentes"
    )

    cursor.execute(
        "DROP TABLE IF EXISTS dim_tempo"
    )

    cursor.execute(
        "DROP TABLE IF EXISTS dim_localizacao"
    )

    cursor.execute(
        "DROP TABLE IF EXISTS dim_rodovia"
    )

    cursor.execute(
        "DROP TABLE IF EXISTS dim_causa"
    )

    cursor.execute(
        "DROP TABLE IF EXISTS dim_clima"
    )

    cursor.execute("""
        CREATE TABLE dim_tempo (
            id_tempo INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT,
            ano INTEGER,
            mes INTEGER,
            hora INTEGER,
            periodo_dia TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE dim_localizacao (
            id_localizacao INTEGER PRIMARY KEY AUTOINCREMENT,
            uf TEXT,
            municipio TEXT,
            latitude TEXT,
            longitude TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE dim_rodovia (
            id_rodovia INTEGER PRIMARY KEY AUTOINCREMENT,
            br INTEGER,
            km TEXT,
            sentido_via TEXT,
            tipo_pista TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE dim_causa (
            id_causa INTEGER PRIMARY KEY AUTOINCREMENT,
            causa_acidente TEXT,
            tipo_acidente TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE dim_clima (
            id_clima INTEGER PRIMARY KEY AUTOINCREMENT,
            condicao_metereologica TEXT,
            fase_dia TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE fato_acidentes (
            id INTEGER PRIMARY KEY,
            id_tempo INTEGER,
            id_localizacao INTEGER,
            id_rodovia INTEGER,
            id_causa INTEGER,
            id_clima INTEGER,
            pessoas INTEGER,
            mortos INTEGER,
            feridos INTEGER,
            ilesos INTEGER,
            veiculos INTEGER
        )
    """)

    tempos = dados[
        [
            "data",
            "ano",
            "mes",
            "hora",
            "periodo_dia"
        ]
    ].drop_duplicates()

    locais = dados[
        [
            "uf",
            "municipio",
            "latitude",
            "longitude"
        ]
    ].drop_duplicates()

    rodovias = dados[
        [
            "br",
            "km",
            "sentido_via",
            "tipo_pista"
        ]
    ].drop_duplicates()

    causas = dados[
        [
            "causa_acidente",
            "tipo_acidente"
        ]
    ].drop_duplicates()

    climas = dados[
        [
            "condicao_metereologica",
            "fase_dia"
        ]
    ].drop_duplicates()

    for _, linha in tempos.iterrows():

        cursor.execute(
            """
            INSERT INTO dim_tempo
            (data, ano, mes, hora, periodo_dia)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                str(linha["data"].date()),
                int(linha["ano"]),
                int(linha["mes"]),
                int(linha["hora"]),
                linha["periodo_dia"]
            )
        )

    for _, linha in locais.iterrows():

        cursor.execute(
            """
            INSERT INTO dim_localizacao
            (uf, municipio, latitude, longitude)
            VALUES (?, ?, ?, ?)
            """,
            (
                linha["uf"],
                linha["municipio"],
                linha["latitude"],
                linha["longitude"]
            )
        )

    for _, linha in rodovias.iterrows():

        cursor.execute(
            """
            INSERT INTO dim_rodovia
            (br, km, sentido_via, tipo_pista)
            VALUES (?, ?, ?, ?)
            """,
            (
                linha["br"],
                linha["km"],
                linha["sentido_via"],
                linha["tipo_pista"]
            )
        )

    for _, linha in causas.iterrows():

        cursor.execute(
            """
            INSERT INTO dim_causa
            (causa_acidente, tipo_acidente)
            VALUES (?, ?)
            """,
            (
                linha["causa_acidente"],
                linha["tipo_acidente"]
            )
        )

    for _, linha in climas.iterrows():

        cursor.execute(
            """
            INSERT INTO dim_clima
            (condicao_metereologica, fase_dia)
            VALUES (?, ?)
            """,
            (
                linha["condicao_metereologica"],
                linha["fase_dia"]
            )
        )

    for _, linha in dados.iterrows():

        resultado = cursor.execute(
            """
            SELECT id_tempo
            FROM dim_tempo
            WHERE data = ?
            AND ano = ?
            AND mes = ?
            AND hora = ?
            AND periodo_dia = ?
            """,
            (
                str(linha["data"].date()),
                linha["ano"],
                linha["mes"],
                linha["hora"],
                linha["periodo_dia"]
            )
        ).fetchone()

        id_tempo = resultado[0]

        resultado = cursor.execute(
            """
            SELECT id_localizacao
            FROM dim_localizacao
            WHERE uf = ?
            AND municipio = ?
            AND latitude = ?
            AND longitude = ?
            """,
            (
                linha["uf"],
                linha["municipio"],
                linha["latitude"],
                linha["longitude"]
            )
        ).fetchone()

        id_localizacao = resultado[0]

        resultado = cursor.execute(
            """
            SELECT id_rodovia
            FROM dim_rodovia
            WHERE br = ?
            AND km = ?
            AND sentido_via = ?
            AND tipo_pista = ?
            """,
            (
                linha["br"],
                linha["km"],
                linha["sentido_via"],
                linha["tipo_pista"]
            )
        ).fetchone()

        id_rodovia = resultado[0]

        resultado = cursor.execute(
            """
            SELECT id_causa
            FROM dim_causa
            WHERE causa_acidente = ?
            AND tipo_acidente = ?
            """,
            (
                linha["causa_acidente"],
                linha["tipo_acidente"]
            )
        ).fetchone()

        id_causa = resultado[0]

        resultado = cursor.execute(
            """
            SELECT id_clima
            FROM dim_clima
            WHERE condicao_metereologica = ?
            AND fase_dia = ?
            """,
            (
                linha["condicao_metereologica"],
                linha["fase_dia"]
            )
        ).fetchone()

        id_clima = resultado[0]

        cursor.execute(
            """
            INSERT INTO fato_acidentes
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(linha["id"]),
                id_tempo,
                id_localizacao,
                id_rodovia,
                id_causa,
                id_clima,
                int(linha["pessoas"]),
                int(linha["mortos"]),
                int(linha["feridos"]),
                int(linha["ilesos"]),
                int(linha["veiculos"])
            )
        )

    conexao.commit()
    conexao.close()

if __name__ == "__main__":

    dados = extrair()
    print("Registros encontrados:", len(dados))
    print("Colunas encontradas:", len(dados.columns))
    dados = transformar(dados)
    carregar(dados)
    print("ETL concluído!")

    print(
        "Data Warehouse criado em:",
        BANCO
    )