import requests
from typing import List, Dict

HH_API_URL = "https://api.hh.ru/vacancies"


def get_vacancies_by_employer(employer_id: int, per_page: int = 50) -> List[Dict]:
    """Получает вакансии компании по ID работодателя."""
    params = {"employer_id": employer_id, "per_page": per_page}
    response = requests.get(HH_API_URL, params=params)
    response.raise_for_status()
    return response.json().get("items", [])
