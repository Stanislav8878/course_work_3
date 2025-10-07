# db_manager.py
from typing import List, Tuple, Optional
import psycopg2
from psycopg2.extras import RealDictCursor
from config import DBConfig


class DBManager:
    """
    Класс для работы с базой данных PostgreSQL.
    Поддерживает основные методы: получение списка компаний и вакансий, средняя зарплата и пр.
    """

    def __init__(self, cfg: DBConfig):
        """
        Инициализация подключением. Подключение создается при каждом методе
        для простоты (и чтобы не держать соединение открытым).
        """
        self.cfg = cfg

    def _get_conn(self):
        return psycopg2.connect(
            host=self.cfg.host,
            port=self.cfg.port,
            user=self.cfg.user,
            password=self.cfg.password,
            dbname=self.cfg.database,
        )

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """
        Возвращает список кортежей (company_name, vacancies_count).
        """
        sql = """
        SELECT c.name, COUNT(v.id) AS vacancies_count
        FROM companies c
        LEFT JOIN vacancies v ON v.company_id = c.id
        GROUP BY c.id, c.name
        ORDER BY vacancies_count DESC;
        """
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [(r[0], int(r[1])) for r in rows]

    def get_all_vacancies(self) -> List[Tuple[str, str, Optional[int], Optional[int], Optional[str], str]]:
        """
        Возвращает список вакансий:
        (company_name, vacancy_name, salary_from, salary_to, salary_currency, url)
        """
        sql = """
        SELECT c.name AS company_name, v.name AS vacancy_name,
               v.salary_from, v.salary_to, v.salary_currency, v.url
        FROM vacancies v
        JOIN companies c ON v.company_id = c.id
        ORDER BY c.name;
        """
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows]

    def get_avg_salary(self) -> Optional[float]:
        """
        Рассчитывает среднюю зарплату по вакансиям, где указана хотя бы salary_from или salary_to.
        Среднюю зарплату для вакансии считаем как среднее между salary_from и salary_to, или одно значение если другое NULL.
        """
        sql = """
        SELECT AVG(
            CASE
                WHEN salary_from IS NOT NULL AND salary_to IS NOT NULL THEN (salary_from + salary_to) / 2.0
                WHEN salary_from IS NOT NULL THEN salary_from
                WHEN salary_to IS NOT NULL THEN salary_to
                ELSE NULL
            END
        ) AS avg_salary
        FROM vacancies
        WHERE salary_from IS NOT NULL OR salary_to IS NOT NULL;
        """
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(sql)
        row = cur.fetchone()
        cur.close()
        conn.close()
        return float(row[0]) if row and row[0] is not None else None

    def get_vacancies_with_higher_salary(self) -> List[Tuple[str, str, Optional[float]]]:
        """
        Возвращает вакансии, чья средняя зарплата (salary_from/salary_to) выше средней по всем вакансиям.
        Каждый элемент: (company_name, vacancy_name, vacancy_avg_salary)
        """
        sql = """
        WITH vac_avg AS (
            SELECT id,
                   CASE
                     WHEN salary_from IS NOT NULL AND salary_to IS NOT NULL THEN (salary_from + salary_to) / 2.0
                     WHEN salary_from IS NOT NULL THEN salary_from
                     WHEN salary_to IS NOT NULL THEN salary_to
                     ELSE NULL
                   END AS avg_salary
            FROM vacancies
        ),
        global_avg AS (
            SELECT AVG(avg_salary) AS g_avg FROM vac_avg WHERE avg_salary IS NOT NULL
        )
        SELECT c.name, v.name, va.avg_salary
        FROM vac_avg va
        JOIN vacancies v ON v.id = va.id
        JOIN companies c ON v.company_id = c.id
        CROSS JOIN global_avg ga
        WHERE va.avg_salary IS NOT NULL AND va.avg_salary > ga.g_avg
        ORDER BY va.avg_salary DESC;
        """
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [(r[0], r[1], float(r[2]) if r[2] is not None else None) for r in rows]

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[str, str, str]]:
        """
        Возвращает вакансии, в названии которых содержится keyword (регистронезависимо).
        Возвращает: (company_name, vacancy_name, url)
        """
        sql = """
        SELECT c.name, v.name, v.url
        FROM vacancies v
        JOIN companies c ON v.company_id = c.id
        WHERE LOWER(v.name) LIKE %s
        ORDER BY c.name;
        """
        pattern = f"%{keyword.lower()}%"
        conn = self._get_conn()
        cur = conn.cursor()
        cur.execute(sql, (pattern,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [(r[0], r[1], r[2]) for r in rows]
