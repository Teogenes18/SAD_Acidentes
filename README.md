# SAD_Acidentes

Sistema de Apoio à Decisão (SAD) baseado em dados reais de acidentes de trânsito.

## 1. Problema

O projeto transforma registros de acidentes de trânsito em indicadores, análises e uma camada simples de priorização para apoiar decisões relacionadas a fiscalização, prevenção e segurança viária.

## 2. Dataset

O arquivo utilizado é `data/acidentes.csv`, derivado do `datatran2026.csv` fornecido para o projeto.

Diagnóstico realizado no arquivo:
- 29.774 registros;
- 30 colunas;
- período observado: 01/01/2026 a 31/05/2026;
- 27 UFs;
- 110 valores distintos de BR;
- 68 causas de acidentes;
- 17 tipos de acidente;
- 9 condições meteorológicas;
- nenhuma duplicidade completa;
- 1 valor nulo em `classificacao_acidente`;
- as colunas `feridos`, `feridos_leves` e `feridos_graves` são consistentes no arquivo analisado (`feridos = feridos_leves + feridos_graves` em todos os registros).

Importante: `pessoas` não fecha, em todos os registros, com a soma `mortos + feridos + ilesos + ignorados`. Por isso, o SAD utiliza `pessoas` como a medida original do dataset para a média de pessoas por acidente, sem tentar substituir ou corrigir esse campo por uma fórmula inventada.

## 3. Tecnologias

- Python
- Pandas
- SQLite
- SQL
- Streamlit
- Plotly

## 4. Arquitetura

```text
Dataset CSV
    ↓
Extract
    ↓
Transform
    ↓
Data Warehouse SQLite
    ↓
Consultas SQL
    ↓
SAD / Dashboard
    ↓
Indicadores + Análises + Apoio à Decisão
```

## 5. Data Warehouse

Foi adotado um Star Schema.

### Tabela fato

`fato_acidentes`

**Granularidade:**

> Cada registro da tabela fato representa um acidente individual registrado no dataset original.

Medidas:
- pessoas
- mortos
- feridos_leves
- feridos_graves
- feridos
- ilesos
- ignorados
- veiculos

### Dimensões

- `dim_tempo`: data, ano, mês, trimestre, dia da semana, hora e período do dia.
- `dim_localizacao`: UF, município, coordenadas e estruturas operacionais.
- `dim_rodovia`: BR, km, sentido, tipo de pista e traçado.
- `dim_causa`: causa e tipo de acidente.
- `dim_clima`: condição meteorológica, fase do dia e uso do solo.

As dimensões foram construídas somente a partir de atributos existentes no dataset.

## 6. ETL

O processo está em `etl/etl.py`.

### Extract

Lê `data/acidentes.csv` com:
- separador `;`;
- codificação `latin1`.

### Transform

- valida colunas obrigatórias;
- converte datas;
- converte medidas numéricas;
- converte latitude/longitude;
- cria ano, mês, trimestre e hora;
- cria `periodo_dia`;
- preserva a classificação de gravidade original;
- padroniza textos;
- verifica valores negativos impossíveis.

### Load

Cria `database/warehouse.db` e carrega o Star Schema.

## 7. KPIs

### Total de acidentes

Quantidade de registros da fato.

### Total de vítimas fatais

Soma de `mortos`.

### Total de feridos

Soma de `feridos`.

### Taxa de acidentes fatais

```text
(acidentes classificados como "Com Vítimas Fatais" / total de acidentes) × 100
```

Essa métrica é diferente de percentual de vítimas fatais.

### Média de pessoas por acidente

```text
soma de pessoas / quantidade de acidentes
```

A medida usa o campo `pessoas` original, pois ele é um atributo existente no dataset.

## 8. Perguntas de negócio

O dashboard permite analisar:
- estados com maior concentração de acidentes;
- rodovias com maior número de ocorrências;
- principais causas registradas;
- períodos do dia com mais acidentes;
- condições meteorológicas com mais ocorrências;
- distribuição da classificação dos acidentes;
- evolução diária;
- rodovias prioritárias segundo um índice configurável.

## 9. Apoio à decisão

O índice de prioridade combina valores normalizados de:
- acidentes;
- mortos;
- feridos.

Os pesos podem ser ajustados no dashboard.

O índice é relativo ao recorte selecionado e deve ser entendido como ferramenta de apoio à decisão, não como uma medida absoluta de risco.

## 10. Como executar

Na raiz do projeto:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute o ETL:

```bash
python etl/etl.py
```

Isso criará:

```text
database/warehouse.db
```

Depois execute o dashboard:

```bash
streamlit run dashboard/app.py
```

## 11. Estrutura

```text
SAD_Acidentes/
├── data/
│   └── acidentes.csv
├── database/
│   └── warehouse.db
├── etl/
│   └── etl.py
├── dashboard/
│   └── app.py
├── requirements.txt
└── README.md
```

## 12. Limitações importantes

- O arquivo analisado contém dados de janeiro a maio de 2026, portanto o dashboard não deve ser interpretado como representativo de todo o ano de 2026.
- Não há informação de custo financeiro dos acidentes; portanto não é possível calcular retorno financeiro ou custo social.
- Não há exposição ao tráfego (por exemplo, volume de veículos por rodovia); portanto não se deve interpretar simplesmente "mais acidentes" como "maior risco por veículo".
- Não se deve inferir causalidade entre clima, causas e acidentes apenas por concentração ou associação.
- Existe um registro sem `classificacao_acidente`; ele é preservado como "Não informado".
- O índice de prioridade é uma ferramenta analítica configurável, não uma verdade estatística absoluta.

## 13. Validação

Após o ETL, deve-se verificar:
- quantidade de fatos igual à quantidade de acidentes do CSV;
- IDs únicos;
- totais de mortos e feridos;
- integridade das chaves estrangeiras;
- coerência dos filtros;
- coerência das consultas do dashboard.
