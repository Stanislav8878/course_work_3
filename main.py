# main.py
"""
Точка входа: создание БД/таблиц, загрузка данных и интерактивный интерфейс для запросов через DBManager.
"""
from config import DBConfig
from create_db import create_database_if_not_exists, create_tables
from load_data import load_companies_list_and_vacancies
from db_manager import DBManager

# Список работодателей: можно заполнить заранее ID (employer_id).
# Лучше заранее найти 10 employer_id через поиск (search_employers_by_name)
# Ниже пример: пользователь должен заменить на реальные ids.
EXAMPLE_EMPLOYER_IDS = [
    # Примеры (замени на реальные employer_id):
    12345, 23456, 34567, 45678, 56789, 67890, 78901, 89012, 90123, 10112
]


def run_cli():
    cfg = DBConfig()
    # Создать БД/таблицы
    create_database_if_not_exists(cfg)
    create_tables(cfg)

    # Загрузить данные (раскомментируй и поставь реальные employer IDs)
    print("Если хочешь загрузить вакансии с hh.ru — укажи список employer_id в main.py (EXAMPLE_EMPLOYER_IDS).")
    choice = input("Загрузить данные сейчас? (y/N): ").strip().lower()
    if choice == "y":
        load_companies_list_and_vacancies(cfg, EXAMPLE_EMPLOYER_IDS)

    mgr = DBManager(cfg)
    while True:
        print("\nВыбери действие:")
        print("1 — Показать компании и количество вакансий")
        print("2 — Показать все вакансии")
        print("3 — Показать среднюю зарплату")
        print("4 — Вакансии с зарплатой выше средней")
        print("5 — Поиск вакансий по ключевому слову")
        print("0 — Выход")
        cmd = input(">>> ").strip()
        if cmd == "1":
            for name, cnt in mgr.get_companies_and_vacancies_count():
                print(f"{name}: {cnt} вакансий")
        elif cmd == "2":
            for comp, vac, sfrom, sto, curr, url in mgr.get_all_vacancies():
                sal = "-"
                if sfrom or sto:
                    sal = f"{sfrom or ''} - {sto or ''} {curr or ''}"
                print(f"{comp} | {vac} | {sal} | {url}")
        elif cmd == "3":
            avg = mgr.get_avg_salary()
            print(f"Средняя зарплата по вакансиям: {avg:.2f}" if avg else "Средние данные отсутствуют.")
        elif cmd == "4":
            rows = mgr.get_vacancies_with_higher_salary()
            if not rows:
                print("Нет вакансий с зарплатой выше средней.")
            for comp, vac, sal in rows:
                print(f"{comp} | {vac} | {sal}")
        elif cmd == "5":
            kw = input("Введите ключевое слово (пример: python): ").strip()
            rows = mgr.get_vacancies_with_keyword(kw)
            for comp, vac, url in rows:
                print(f"{comp} | {vac} | {url}")
        elif cmd == "0":
            break
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    run_cli()
