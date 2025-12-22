from typing import Dict, List, Optional

import requests


COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"


def _summarize_price_data(
    payload: Dict[str, object], coin_ids: List[str], vs_currency: str
) -> Dict[str, object]:
    summary = []
    for coin_id in coin_ids:
        if coin_id in payload:
            coin_data = payload[coin_id]
            summary.append(
                {
                    "coin_id": coin_id,
                    "price": coin_data.get(vs_currency),
                    "currency": vs_currency.upper(),
                }
            )
    return {"prices": summary}


def fetch_crypto_prices(
    coin_ids: List[str],
    vs_currency: str = "usd",
    include_market_cap: bool = False,
    include_24h_change: bool = False,
    session: Optional[requests.Session] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    """
    Fetch cryptocurrency prices from CoinGecko.
    """
    endpoint = f"{COINGECKO_BASE_URL}/simple/price"

    params = {
        "ids": ",".join(coin_ids),
        "vs_currencies": vs_currency,
    }

    if include_market_cap:
        params["include_market_cap"] = "true"
    if include_24h_change:
        params["include_24hr_change"] = "true"

    if session is None:
        with requests.Session() as http:
            response = http.get(endpoint, params=params, timeout=timeout)
    else:
        response = session.get(endpoint, params=params, timeout=timeout)

    response.raise_for_status()
    payload = response.json()

    summary = _summarize_price_data(payload, coin_ids, vs_currency)

    return {"data": payload, "summary": summary}


def fetch_trending_coins(
    session: Optional[requests.Session] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    """
    Fetch trending cryptocurrencies from CoinGecko.
    """
    endpoint = f"{COINGECKO_BASE_URL}/search/trending"

    if session is None:
        with requests.Session() as http:
            response = http.get(endpoint, timeout=timeout)
    else:
        response = session.get(endpoint, timeout=timeout)

    response.raise_for_status()
    payload = response.json()

    coins = []
    for item in payload.get("coins", [])[:5]:
        coin = item.get("item", {})
        coins.append(
            {
                "id": coin.get("id"),
                "name": coin.get("name"),
                "symbol": coin.get("symbol"),
                "market_cap_rank": coin.get("market_cap_rank"),
            }
        )

    return {"data": payload, "summary": {"trending": coins}}

