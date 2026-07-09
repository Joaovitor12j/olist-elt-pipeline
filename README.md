# olist-elt-pipeline

Pipeline ELT do dataset Olist E-Commerce: ingestão em Postgres, transformação com dbt, orquestração via Airflow, deploy em BigQuery.

## Stack

- **Ingestão**: dados brutos carregados em Postgres
- **Transformação**: modelos dbt transformam os dados dentro do warehouse
- **Orquestração**: Airflow agenda e coordena as etapas do pipeline
- **Deploy**: dados transformados vão para o BigQuery

## Como rodar

Pré-requisito: Docker e Docker Compose. Não é necessário Python instalado no host.

### 1. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Preencha `KAGGLE_API_TOKEN` em `.env` (gere em
https://www.kaggle.com/settings → API → "Create New Token").

### 2. Subir o Postgres

```bash
docker-compose up -d postgres
```

Isso cria o container Postgres e aplica o schema inicial em `sql/init/`.

### 3. Baixar o dataset

```bash
docker-compose run --rm ingestion bash scripts/download_data.sh
```

Baixa o dataset `olistbr/brazilian-ecommerce` do Kaggle para `data/raw/`.

### 4. Carregar dados brutos

```bash
docker-compose run --rm ingestion python scripts/load_raw.py
```

Lê cada CSV de `data/raw/`, cria (se não existir) a tabela correspondente em
`raw.*` com todas as colunas `TEXT` e carrega os dados via `COPY`. Ao final,
loga a quantidade de linhas carregadas por tabela.

## Estrutura do repositório

```
scripts/    scripts de ingestão (download, load)
sql/init/   schema inicial do Postgres (executado no primeiro boot do container)
```
