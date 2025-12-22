import os
from typing import Dict, List, Optional

import requests


CROSSREF_BASE_URL = "https://api.crossref.org/works"


def _build_filter_string(filters: Dict[str, str]) -> str:
    return ",".join(f"{key}:{value}" for key, value in filters.items())


def fetch_crossref_works(
    query: Optional[str] = None,
    filters: Optional[Dict[str, str]] = None,
    rows: int = 5,
    select: Optional[List[str]] = None,
    mailto: Optional[str] = None,
    session: Optional[requests.Session] = None,
    timeout: int = 10,
) -> Dict[str, object]:
    """
    Retrieve bibliographic metadata from the Crossref REST API.

    Returns both the raw JSON payload and a normalized summary list.
    """
    params: Dict[str, object] = {"rows": rows}
    if query:
        params["query"] = query
    if filters:
        params["filter"] = _build_filter_string(filters)
    if select:
        params["select"] = ",".join(select)

    if mailto is None:
        mailto = os.getenv("CROSSREF_MAILTO")
    if mailto:
        params["mailto"] = mailto

    if session is None:
        with requests.Session() as http:
            response = http.get(CROSSREF_BASE_URL, params=params, timeout=timeout)
    else:
        response = session.get(CROSSREF_BASE_URL, params=params, timeout=timeout)
    response.raise_for_status()

    payload = response.json()
    items = payload.get("message", {}).get("items", [])

    summary = []
    for item in items:
        authors = item.get("author", []) or []
        author_names = [
            " ".join(part for part in [author.get("given"), author.get("family")] if part)
            for author in authors
        ]
        summary.append(
            {
                "doi": item.get("DOI"),
                "title": (item.get("title") or [""])[0],
                "issued": item.get("issued", {}).get("date-parts", [[]])[0],
                "container_title": (item.get("container-title") or [""])[0],
                "author_list": [name for name in author_names if name],
                "url": item.get("URL"),
            }
        )

    return {"data": payload, "summary": summary}

