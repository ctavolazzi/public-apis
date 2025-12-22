from typing import Dict, Optional

import requests


DOG_BASE_URL = "https://dog.ceo/api"


def _summarize_dog_data(payload: Dict[str, object]) -> Dict[str, object]:
    message = payload.get("message", "")
    if isinstance(message, str):
        return {"image_url": message}
    elif isinstance(message, list):
        return {"image_urls": message[:5]}
    return {"image_url": None}


def fetch_dog_images(
    breed: Optional[str] = None,
    count: int = 1,
    session: Optional[requests.Session] = None,
    timeout: int = 10,
) -> Dict[str, object]:
    """
    Fetch random dog images from Dog CEO API.
    """
    if breed:
        endpoint = f"{DOG_BASE_URL}/breed/{breed}/images/random"
        if count > 1:
            endpoint += f"/{count}"
    else:
        endpoint = f"{DOG_BASE_URL}/breeds/image/random"
        if count > 1:
            endpoint += f"/{count}"

    if session is None:
        with requests.Session() as http:
            response = http.get(endpoint, timeout=timeout)
    else:
        response = session.get(endpoint, timeout=timeout)

    response.raise_for_status()
    payload = response.json()

    if payload.get("status") != "success":
        raise ValueError(f"Dog API error: {payload}")

    summary = _summarize_dog_data(payload)

    return {"data": payload, "summary": summary}


def fetch_dog_breeds(
    session: Optional[requests.Session] = None,
    timeout: int = 10,
) -> Dict[str, object]:
    """
    Fetch all available dog breeds.
    """
    endpoint = f"{DOG_BASE_URL}/breeds/list/all"

    if session is None:
        with requests.Session() as http:
            response = http.get(endpoint, timeout=timeout)
    else:
        response = session.get(endpoint, timeout=timeout)

    response.raise_for_status()
    payload = response.json()

    if payload.get("status") != "success":
        raise ValueError(f"Dog API error: {payload}")

    breeds = list(payload.get("message", {}).keys())

    return {"data": payload, "summary": {"breeds": breeds, "count": len(breeds)}}

