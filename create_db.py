# create_db.py
"""
Скрипт для автоматического создания БД и таблиц.
Выполняет:
1) подключение к админ-базе (обычно 'postgres') и создание БД, если не существует;
2) подключение к целевой БД и создание таблиц companies и vacancies.
"""
from typing import Optional
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from config import DBConfig

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS companies (
    id SERIAL PRIMARY KEY,
    employer_id INTEGER UNIQUE NOT NULL,
    name TEXT NOT NULL,
    area_name TEXT,
    url TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS vacancies (
    id SERIAL PRIMARY KEY,
    vacancy_id INTEGER UNIQUE NOT NULL,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    salary_from INTEGER,
    salary_to INTEGER,
    salary_currency TEXT,
    salary_gross BOOLEAN,
    url TEXT,
    published_at TIMESTAMP
);
"""


def create_database_if_not_exists(cfg: DBConfig) -> None:
    conn = psycopg2.connect(
        host=cfg.host, port=cfg.port, user=cfg.user, password=cfg.password, dbname=cfg.admin_db
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (cfg.database,))
    exists = cur.fetchone()
    if not exists:
        cur.execute(f'CREATE DATABASE "{cfg.database}";')
        print(f"Database {cfg.database} created.")
    else:
        print(f"Database {cfg.database} already exists.")
    cur.close()
    conn.close()


def create_tables(cfg: DBConfig) -> None:
    conn = psycopg2.connect(
        host=cfg.host, port=cfg.port, user=cfg.user, password=cfg.password, dbname=cfg.database
    )
    cur = conn.cursor()
    cur.execute(SCHEMA_SQL)
    conn.commit()
    cur.close()
    conn.close()
    print("Tables created/verified.")


if __name__ == "__main__":
    cfg = DBConfig()
    create_database_if_not_exists(cfg)
    create_tables(cfg)
