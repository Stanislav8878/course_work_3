# api_hh.py
"""
Минимальный модуль для взаимодействия с публичным API hh.ru.
Документация API: https://github.com/hhru/api
(В этой реализации используем endpoints:
 - /employers/<id>
 - /vacancies?employer_id=<id>&per_page=100
 - /employers?text=...  (поиск)
)
"""

from typing import Dict, List, Optional
import requests
import time


BASE = "https://api.hh.ru"


def search_employers_by_name(query: str, per_page: int = 20) -> List[Dict]:
    """Поиск работодателей по имени (возвращает список работодателей)."""
    url = f"{BASE}/employers"
    params = {"text": query, "per_page": per_page}
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data.get("items", [])


def get_employer(employer_id: int) -> Dict:
    """Получить данные о работодателе по его id."""
    url = f"{BASE}/employers/{employer_id}"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_vacancies_for_employer(employer_id: int, per_page: int = 100) -> List[Dict]:
    """
    Получает все вакансии работодателя (пагинация).
    Возвращает список вакансий (как dicts).
    """
    url = f"{BASE}/vacancies"
    page = 0
    vacancies = []
    while True:
        params = {"employer_id": employer_id, "page": page, "per_page": per_page}
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        items = data.get("items", [])
        vacancies.extend(items)
        pages = data.get("pages", 1)
        page += 1
        if page >= pages:
            break
        # чтобы не ударить по API слишком быстро
        time.sleep(0.1)
    return vacancies
