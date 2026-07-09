"""Carrega os CSVs de data/raw/ para tabelas em raw.* no Postgres.

Cada CSV vira uma tabela raw.<nome_do_arquivo>, com todas as colunas TEXT
(sem cast de tipo -- essa é a landing zone fiel do source; conversão de
tipo é responsabilidade dos models staging/ do dbt).
"""

import csv
import glob
import logging
import os

import psycopg2
from psycopg2 import sql

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

RAW_DATA_DIR = "data/raw"
RAW_SCHEMA = "raw"


def get_connection():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "postgres"),
        port=os.environ["POSTGRES_PORT"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def read_header(csv_path):
    with open(csv_path, newline="", encoding="utf-8") as f:
        return next(csv.reader(f))


def create_table(cur, table_name, columns):
    column_defs = sql.SQL(", ").join(
        sql.SQL("{} TEXT").format(sql.Identifier(col)) for col in columns
    )
    cur.execute(
        sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(RAW_SCHEMA))
    )
    cur.execute(
        sql.SQL("CREATE TABLE IF NOT EXISTS {}.{} ({})").format(
            sql.Identifier(RAW_SCHEMA), sql.Identifier(table_name), column_defs
        )
    )


def load_csv(conn, csv_path, table_name):
    columns = read_header(csv_path)

    with conn.cursor() as cur:
        create_table(cur, table_name, columns)

        # TRUNCATE torna o script idempotente: rodar de novo não duplica linhas.
        cur.execute(
            sql.SQL("TRUNCATE TABLE {}.{}").format(
                sql.Identifier(RAW_SCHEMA), sql.Identifier(table_name)
            )
        )

        copy_query = sql.SQL(
            "COPY {}.{} FROM STDIN WITH (FORMAT csv, HEADER true, NULL '')"
        ).format(sql.Identifier(RAW_SCHEMA), sql.Identifier(table_name))

        with open(csv_path, newline="", encoding="utf-8") as f:
            cur.copy_expert(copy_query.as_string(conn), f)

        row_count = cur.rowcount

    conn.commit()
    return row_count


def main():
    csv_paths = sorted(glob.glob(os.path.join(RAW_DATA_DIR, "*.csv")))
    if not csv_paths:
        logger.warning("Nenhum CSV encontrado em %s", RAW_DATA_DIR)
        return

    conn = get_connection()
    try:
        results = []
        for csv_path in csv_paths:
            table_name = os.path.splitext(os.path.basename(csv_path))[0]
            row_count = load_csv(conn, csv_path, table_name)
            results.append((table_name, row_count))
    finally:
        conn.close()

    logger.info("Carga concluida:")
    for table_name, row_count in results:
        logger.info("  raw.%s: %d linhas", table_name, row_count)


if __name__ == "__main__":
    main()
