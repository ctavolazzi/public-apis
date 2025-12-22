import os
from typing import Dict, Optional

import requests


NASA_BASE_URL = "https://api.nasa.gov"
ENDPOINTS = {
    "apod": "/planetary/apod",
    "neo_feed": "/neo/rest/v1/feed",
}


def _summarize_apod(payload: Dict[str, object]) -> Dict[str, object]:
    return {
        "date": payload.get("date"),
        "title": payload.get("title"),
        "media_type": payload.get("media_type"),
        "url": payload.get("hdurl") or payload.get("url"),
        "explanation": payload.get("explanation"),
    }


def _summarize_neo_feed(payload: Dict[str, object]) -> Dict[str, object]:
    neos = payload.get("near_earth_objects", {})
    notable = []
    for date_key, objects in sorted(neos.items()):
        for neo in objects:
            notable.append(
                {
                    "id": neo.get("id"),
                    "name": neo.get("name"),
                    "approach_date": date_key,
                    "hazardous": neo.get("is_potentially_hazardous_asteroid"),
                    "estimated_diameter_meters": neo.get("estimated_diameter", {})
                    .get("meters", {})
                    .get("estimated_diameter_max"),
                }
            )
            if len(notable) >= 5:
                break
        if len(notable) >= 5:
            break

    return {
        "element_count": payload.get("element_count"),
        "notable_objects": notable[:5],
    }


def fetch_nasa_data(
    endpoint: str = "apod",
    params: Optional[Dict[str, object]] = None,
    api_key: Optional[str] = None,
    session: Optional[requests.Session] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    """
    Retrieve data from NASA APIs.
    """
    if endpoint not in ENDPOINTS:
        raise ValueError(f"Unsupported NASA endpoint '{endpoint}'")

    query = dict(params or {})
    if api_key is None:
        api_key = os.getenv("NASA_API_KEY", "DEMO_KEY")
    query["api_key"] = api_key

    if session is None:
        with requests.Session() as http:
            response = http.get(
                f"{NASA_BASE_URL}{ENDPOINTS[endpoint]}", params=query, timeout=timeout
            )
    else:
        response = session.get(
            f"{NASA_BASE_URL}{ENDPOINTS[endpoint]}", params=query, timeout=timeout
        )
    response.raise_for_status()

    payload = response.json()

    if endpoint == "apod":
        summary = _summarize_apod(payload)
    else:
        summary = _summarize_neo_feed(payload)

    return {"data": payload, "summary": summary}
