from config import DBConfig
from create_db import create_database_if_not_exists, create_tables
from load_data import load_data
from db_manager import DBManager

EXAMPLE_EMPLOYERS = {
    "Яндекс": 1740,
    "Яндекс.Еда": 9694561,
    "Яндекс.Доставка": 10571093,
    "Яндекс Практикум": 5008932,
    "Т-Банк": 78638,
    "Ozon": 2180,
    "Wildberries": 87021,
    "Сбербанк": 3529,
    "SOKOLOV": 1038532,
    "Самокат": 2460946
}


def main():
    cfg = DBConfig()

    create_database_if_not_exists(cfg)
    create_tables(cfg)

    if input("Загрузить данные с hh.ru? (y/N): ").lower() == "y":
        load_data(cfg, EXAMPLE_EMPLOYERS)

    db = DBManager(cfg)

    while True:
        print("""
        1 — Компании и количество вакансий
        2 — Все вакансии
        3 — Средняя зарплата
        4 — Вакансии выше средней зарплаты
        5 — Поиск по ключевому слову
        0 — Выход
        """)
        choice = input("Выбери пункт: ")

        if choice == "1":
            for c in db.get_companies_and_vacancies_count():
                print(f"{c[0]} — {c[1]} вакансий")

        elif choice == "2":
            for v in db.get_all_vacancies():
                print(f"{v[0]} | {v[1]} | {v[2]}–{v[3]} | {v[4]}")

        elif choice == "3":
            print(f"Средняя зарплата: {round(db.get_avg_salary() or 0, 2)}")

        elif choice == "4":
            for v in db.get_vacancies_with_higher_salary():
                print(f"{v[0]} | {v[1]} | {round(v[2] or 0)} | {v[3]}")

        elif choice == "5":
            kw = input("Введите ключевое слово: ")
            for v in db.get_vacancies_with_keyword(kw):
                print(f"{v[0]} | {v[1]} | {v[2]}")

        elif choice == "0":
            break
        else:
            print("Неверный ввод, попробуйте снова.")


if __name__ == "__main__":
    main()
