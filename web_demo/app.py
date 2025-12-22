from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Callable, Dict, Optional

import requests
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

from adapters import (
    fetch_arxiv_feed,
    fetch_crossref_works,
    fetch_crypto_prices,
    fetch_dog_images,
    fetch_meals,
    fetch_nasa_data,
)

app = Flask(__name__)
CORS(app)  # Enable CORS for SvelteKit frontend


@app.get("/")
def index() -> str:
    return render_template("index.html")


def _strip_or_none(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _safe_int(
    value: Optional[str],
    default: int,
    *,
    minimum: Optional[int] = None,
    maximum: Optional[int] = None,
) -> int:
    try:
        parsed = int(value) if value is not None else default
    except ValueError:
        parsed = default

    if minimum is not None:
        parsed = max(parsed, minimum)
    if maximum is not None:
        parsed = min(parsed, maximum)
    return parsed


def _parse_csv_pairs(raw_value: Optional[str]) -> Dict[str, str]:
    pairs: Dict[str, str] = {}
    if not raw_value:
        return pairs

    for token in raw_value.split(","):
        if ":" not in token:
            continue
        key, value = token.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key and value:
            pairs[key] = value
    return pairs


def _parse_csv_list(raw_value: Optional[str]) -> Optional[list[str]]:
    if not raw_value:
        return None
    values = [piece.strip() for piece in raw_value.split(",") if piece.strip()]
    return values or None


def _default_neo_range() -> Dict[str, str]:
    end = date.today()
    start = end - timedelta(days=2)
    return {"start_date": start.isoformat(), "end_date": end.isoformat()}


def _adapter_response(func: Callable[[], Dict[str, Any]]):
    try:
        result = func()
        return jsonify({"success": True, "summary": result["summary"], "data": result["data"]})
    except requests.HTTPError as exc:  # pragma: no cover - straight-through error reporting
        response = exc.response
        status = response.status_code if response is not None else 502
        error = f"Upstream API error ({status}): {exc}"
        return jsonify({"success": False, "error": error}), status
    except Exception as exc:  # pragma: no cover - demo safety net
        return jsonify({"success": False, "error": str(exc)}), 500


@app.post("/api/crossref")
def crossref_route():
    def _run():
        query = _strip_or_none(request.form.get("query"))
        rows = _safe_int(request.form.get("rows"), 5, minimum=1, maximum=100)
        filters = _parse_csv_pairs(request.form.get("filters"))
        select = _parse_csv_list(request.form.get("select"))
        mailto = _strip_or_none(request.form.get("mailto"))

        return fetch_crossref_works(
            query=query,
            filters=filters or None,
            rows=rows,
            select=select,
            mailto=mailto,
        )

    return _adapter_response(_run)


@app.post("/api/arxiv")
def arxiv_route():
    def _run():
        search_query = _strip_or_none(request.form.get("search_query")) or "all:electron"
        start = _safe_int(request.form.get("start"), 0, minimum=0)
        max_results = _safe_int(request.form.get("max_results"), 10, minimum=1, maximum=100)
        sort_by = _strip_or_none(request.form.get("sort_by")) or "submittedDate"
        sort_order = _strip_or_none(request.form.get("sort_order")) or "descending"

        return fetch_arxiv_feed(
            search_query=search_query,
            start=start,
            max_results=max_results,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    return _adapter_response(_run)


@app.post("/api/nasa/apod")
def nasa_apod_route():
    def _run():
        params: Dict[str, Any] = {}
        apod_date = _strip_or_none(request.form.get("date"))
        if apod_date:
            params["date"] = apod_date
        if request.form.get("hd"):
            params["hd"] = True
        api_key = _strip_or_none(request.form.get("api_key"))

        return fetch_nasa_data(endpoint="apod", params=params or None, api_key=api_key)

    return _adapter_response(_run)


@app.post("/api/nasa/neo")
def nasa_neo_route():
    def _run():
        params = _default_neo_range()
        start_date = _strip_or_none(request.form.get("start_date"))
        end_date = _strip_or_none(request.form.get("end_date"))
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        api_key = _strip_or_none(request.form.get("api_key"))

        return fetch_nasa_data(endpoint="neo_feed", params=params, api_key=api_key)

    return _adapter_response(_run)


@app.post("/api/dog")
def dog_route():
    def _run():
        breed = _strip_or_none(request.form.get("breed"))
        count = _safe_int(request.form.get("count"), 1, minimum=1, maximum=10)
        return fetch_dog_images(breed=breed, count=count)

    return _adapter_response(_run)


@app.post("/api/crypto")
def crypto_route():
    def _run():
        coins_str = _strip_or_none(request.form.get("coins")) or "bitcoin,ethereum"
        coin_ids = [c.strip().lower() for c in coins_str.split(",") if c.strip()]
        vs_currency = _strip_or_none(request.form.get("vs_currency")) or "usd"
        include_market_cap = bool(request.form.get("include_market_cap"))
        include_24h_change = bool(request.form.get("include_24h_change"))

        return fetch_crypto_prices(
            coin_ids=coin_ids,
            vs_currency=vs_currency,
            include_market_cap=include_market_cap,
            include_24h_change=include_24h_change,
        )

    return _adapter_response(_run)


@app.post("/api/meal")
def meal_route():
    def _run():
        query = _strip_or_none(request.form.get("query"))
        meal_id = _strip_or_none(request.form.get("meal_id"))
        random = bool(request.form.get("random"))
        api_key = _strip_or_none(request.form.get("api_key"))

        return fetch_meals(
            query=query,
            meal_id=meal_id,
            random=random,
            api_key=api_key,
        )

    return _adapter_response(_run)


if __name__ == "__main__":  # pragma: no cover
    app.run(debug=True, port=5050, use_reloader=True, extra_files=['templates/index.html'])
