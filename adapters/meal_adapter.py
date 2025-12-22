import os
from typing import Dict, List, Optional

import requests


MEAL_BASE_URL = "https://www.themealdb.com/api/json/v1"


def _summarize_meal(meal: Dict[str, object]) -> Dict[str, object]:
    ingredients = []
    for i in range(1, 21):
        ingredient = meal.get(f"strIngredient{i}")
        measure = meal.get(f"strMeasure{i}")
        if ingredient and ingredient.strip():
            ingredients.append(f"{measure} {ingredient}".strip())

    return {
        "id": meal.get("idMeal"),
        "name": meal.get("strMeal"),
        "category": meal.get("strCategory"),
        "area": meal.get("strArea"),
        "image": meal.get("strMealThumb"),
        "instructions": meal.get("strInstructions"),
        "ingredients": ingredients,
        "youtube": meal.get("strYoutube"),
    }


def fetch_meals(
    query: Optional[str] = None,
    meal_id: Optional[str] = None,
    random: bool = False,
    api_key: Optional[str] = None,
    session: Optional[requests.Session] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    """
    Search for meals from TheMealDB.
    """
    if api_key is None:
        api_key = os.getenv("MEALDB_API_KEY", "1")

    base = f"{MEAL_BASE_URL}/{api_key}"

    if random:
        endpoint = f"{base}/random.php"
        params = {}
    elif meal_id:
        endpoint = f"{base}/lookup.php"
        params = {"i": meal_id}
    elif query:
        endpoint = f"{base}/search.php"
        params = {"s": query}
    else:
        raise ValueError("Must provide query, meal_id, or set random=True")

    if session is None:
        with requests.Session() as http:
            response = http.get(endpoint, params=params, timeout=timeout)
    else:
        response = session.get(endpoint, params=params, timeout=timeout)

    response.raise_for_status()
    payload = response.json()

    meals = payload.get("meals")
    if not meals:
        return {"data": payload, "summary": {"meals": []}}

    summary_meals = [_summarize_meal(m) for m in meals[:5]]

    return {"data": payload, "summary": {"meals": summary_meals}}

