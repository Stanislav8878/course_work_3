import psycopg2
from config import DBConfig


class DBManager:
    def __init__(self, cfg: DBConfig):
        self.cfg = cfg

    def _connect(self):
        return psycopg2.connect(
            host=self.cfg.host, port=self.cfg.port, user=self.cfg.user,
            password=self.cfg.password, dbname=self.cfg.dbname
        )

    def get_companies_and_vacancies_count(self):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, COUNT(v.id)
                FROM companies c
                LEFT JOIN vacancies v ON c.id = v.company_id
                GROUP BY c.name;
            """)
            return cur.fetchall()

    def get_all_vacancies(self):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, v.name, v.salary_from, v.salary_to, v.url
                FROM vacancies v
                JOIN companies c ON v.company_id = c.id;
            """)
            return cur.fetchall()

    def get_avg_salary(self):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT AVG((salary_from + salary_to)/2) FROM vacancies WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL;")
            return cur.fetchone()[0]

    def get_vacancies_with_higher_salary(self):
        avg_salary = self.get_avg_salary()
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, v.name, (v.salary_from + v.salary_to)/2 AS salary, v.url
                FROM vacancies v
                JOIN companies c ON v.company_id = c.id
                WHERE (v.salary_from + v.salary_to)/2 > %s;
            """, (avg_salary,))
            return cur.fetchall()

    def get_vacancies_with_keyword(self, keyword: str):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT c.name, v.name, v.url
                FROM vacancies v
                JOIN companies c ON v.company_id = c.id
                WHERE LOWER(v.name) LIKE %s;
            """, (f"%{keyword.lower()}%",))
            return cur.fetchall()
