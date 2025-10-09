import psycopg2
from config import DBConfig
from api_hh import get_vacancies_by_employer


def insert_company(cur, name: str, hh_id: int):
    cur.execute("""
        INSERT INTO companies (name, hh_id)
        VALUES (%s, %s)
        ON CONFLICT (hh_id) DO NOTHING;
    """, (name, hh_id))


def insert_vacancy(cur, name: str, company_id: int, salary_from, salary_to, url: str):
    cur.execute("""
        INSERT INTO vacancies (name, company_id, salary_from, salary_to, url)
        VALUES (%s, %s, %s, %s, %s);
    """, (name, company_id, salary_from, salary_to, url))


def load_data(cfg: DBConfig, employers: dict):
    conn = psycopg2.connect(
        host=cfg.host, port=cfg.port, user=cfg.user,
        password=cfg.password, dbname=cfg.dbname
    )
    cur = conn.cursor()

    for name, emp_id in employers.items():
        print(f"📥 Загружаем вакансии для {name}...")
        insert_company(cur, name, emp_id)
        conn.commit()

        cur.execute("SELECT id FROM companies WHERE hh_id = %s;", (emp_id,))
        company_id = cur.fetchone()[0]

        vacancies = get_vacancies_by_employer(emp_id)
        for v in vacancies:
            salary = v.get("salary") or {}
            insert_vacancy(
                cur,
                v["name"],
                company_id,
                salary.get("from"),
                salary.get("to"),
                v["alternate_url"]
            )

        conn.commit()
        print(f"✅ Вакансии {name} добавлены ({len(vacancies)} шт.)")

    cur.close()
    conn.close()
