#!/usr/bin/env bash
# Baixa o dataset Olist E-Commerce do Kaggle para data/raw.
# Rodar dentro do container de ingestão:
#   docker-compose run --rm ingestion bash scripts/download_data.sh
# Pré-requisito: KAGGLE_API_TOKEN configurado em .env
#   (gerar em https://www.kaggle.com/settings -> API -> Create New Token)
set -euo pipefail

if ! command -v kaggle >/dev/null 2>&1; then
  echo "Erro: comando 'kaggle' não encontrado." >&2
  echo "Rode este script via: docker-compose run --rm ingestion bash scripts/download_data.sh" >&2
  exit 1
fi

mkdir -p data/raw

kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip

echo "Dataset baixado em data/raw/"
