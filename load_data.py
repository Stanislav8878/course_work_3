# load_data.py
from typing import List
from api_hh import get_employer, get_vacancies_for_employer, search_employers_by_name
from config import DBConfig
import psycopg2
import datetime


def insert_company_and_vacancies(cfg: DBConfig, employer_id: int) -> None:
    """
    Получает работодателя и его вакансии из hh.ru и сохраняет в БД.
    Простейшая логика: вставляем компанию (если ещё нет), затем вакансии.
    """
    emp = get_employer(employer_id)
    vacancies = get_vacancies_for_employer(employer_id)

    conn = psycopg2.connect(
        host=cfg.host, port=cfg.port, user=cfg.user, password=cfg.password, dbname=cfg.database
    )
    cur = conn.cursor()

    # Вставляем или получаем company id
    cur.execute(
        "SELECT id FROM companies WHERE employer_id = %s;",
        (int(emp["id"]),)
    )
    row = cur.fetchone()
    if row:
        company_db_id = row[0]
    else:
        cur.execute(
            """
            INSERT INTO companies (employer_id, name, area_name, url, description)
            VALUES (%s, %s, %s, %s, %s) RETURNING id;
            """,
            (int(emp["id"]), emp.get("name"), emp.get("area", {}).get("name") if emp.get("area") else None,
             emp.get("url"), emp.get("description"))
        )
        company_db_id = cur.fetchone()[0]
    inserted_vacancies = 0
    for vac in vacancies:
        # Нам нужны id вакансии, name, salary (если есть)
        salary = vac.get("salary")
        salary_from = salary.get("from") if salary else None
        salary_to = salary.get("to") if salary else None
        salary_currency = salary.get("currency") if salary else None
        salary_gross = salary.get("gross") if salary else None
        published_at = None
        if vac.get("published_at"):
            try:
                published_at = datetime.datetime.fromisoformat(vac["published_at"].replace("Z", "+00:00"))
            except Exception:
                published_at = None
        try:
            cur.execute(
                """
                INSERT INTO vacancies (vacancy_id, company_id, name, salary_from, salary_to, salary_currency, salary_gross, url, published_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (vacancy_id) DO NOTHING;
                """,
                (int(vac["id"]), company_db_id, vac.get("name"), salary_from, salary_to, salary_currency, salary_gross, vac.get("alternate_url"), published_at)
            )
            if cur.rowcount:
                inserted_vacancies += 1
        except Exception as e:
            # не ломаем загрузку на одной поломанной записи
            print(f"Failed to insert vacancy {vac.get('id')}: {e}")
    conn.commit()
    cur.close()
    conn.close()
    print(f"Company {emp.get('name')} done, inserted {inserted_vacancies} new vacancies.")


def load_companies_list_and_vacancies(cfg: DBConfig, employer_ids: List[int]) -> None:
    for eid in employer_ids:
        try:
            insert_company_and_vacancies(cfg, eid)
        except Exception as e:
            print(f"Error with employer {eid}: {e}")
