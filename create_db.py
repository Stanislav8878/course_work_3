import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from config import DBConfig


def create_database_if_not_exists(cfg: DBConfig):
    """Создает базу данных, если она еще не существует."""
    conn = psycopg2.connect(
        host=cfg.host, port=cfg.port, user=cfg.user,
        password=cfg.password, dbname=cfg.admin_db
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()

    cur.execute(f"SELECT 1 FROM pg_database WHERE datname = '{cfg.dbname}';")
    exists = cur.fetchone()

    if not exists:
        cur.execute(f"CREATE DATABASE {cfg.dbname};")
        print(f"✅ База данных '{cfg.dbname}' создана.")
    else:
        print(f"ℹ️ База данных '{cfg.dbname}' уже существует.")

    cur.close()
    conn.close()


def ensure_column_exists(cur, table_name: str, column_name: str, column_def: str):
    """Добавляет колонку, если её нет."""
    cur.execute("""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = %s AND column_name = %s;
    """, (table_name, column_name))
    if not cur.fetchone():
        cur.execute(f'ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def};')
        print(f"🆕 Добавлен столбец {column_name} в таблицу {table_name}")


def get_existing_columns(cur, table_name: str):
    """Возвращает список всех колонок таблицы."""
    cur.execute("""
        SELECT column_name FROM information_schema.columns
        WHERE table_name = %s;
    """, (table_name,))
    return [r[0] for r in cur.fetchall()]


def recreate_table(cur, table_name: str, create_sql: str):
    """Пересоздаёт таблицу, если пользователь согласен."""
    print(f"\n⚠️ Таблица '{table_name}' содержит устаревшие поля.")
    answer = input(f"Удалить и пересоздать таблицу '{table_name}'? (y/N): ").lower()
    if answer == "y":
        cur.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE;")
        cur.execute(create_sql)
        print(f"✅ Таблица '{table_name}' пересоздана.")
    else:
        print(f"⏭ Таблица '{table_name}' не изменена.")


def create_tables(cfg: DBConfig):
    """Создает или обновляет таблицы."""
    conn = psycopg2.connect(
        host=cfg.host, port=cfg.port, user=cfg.user,
        password=cfg.password, dbname=cfg.dbname
    )
    cur = conn.cursor()

    # --- Компании ---
    create_companies_sql = """
        CREATE TABLE IF NOT EXISTS companies (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            hh_id INT UNIQUE
        );
    """
    cur.execute(create_companies_sql)

    expected_columns_companies = {"id", "name", "hh_id"}
    actual_columns = set(get_existing_columns(cur, "companies"))
    if not expected_columns_companies.issubset(actual_columns):
        for col in expected_columns_companies - actual_columns:
            ensure_column_exists(cur, "companies", col, "INT UNIQUE" if col == "hh_id" else "VARCHAR(255)")
    elif actual_columns - expected_columns_companies:
        recreate_table(cur, "companies", create_companies_sql)

    # --- Вакансии ---
    create_vacancies_sql = """
        CREATE TABLE IF NOT EXISTS vacancies (
            id SERIAL PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            company_id INT REFERENCES companies(id),
            salary_from INT,
            salary_to INT,
            url TEXT
        );
    """
    cur.execute(create_vacancies_sql)

    expected_columns_vacancies = {"id", "name", "company_id", "salary_from", "salary_to", "url"}
    actual_columns_v = set(get_existing_columns(cur, "vacancies"))
    if not expected_columns_vacancies.issubset(actual_columns_v):
        for col in expected_columns_vacancies - actual_columns_v:
            ensure_column_exists(cur, "vacancies", col, "TEXT")
    elif actual_columns_v - expected_columns_vacancies:
        recreate_table(cur, "vacancies", create_vacancies_sql)

    conn.commit()
    cur.close()
    conn.close()
    print("✅ Таблицы проверены и обновлены.")
