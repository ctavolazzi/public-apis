from .crossref_adapter import fetch_crossref_works
from .arxiv_adapter import fetch_arxiv_feed
from .nasa_adapter import fetch_nasa_data
from .dog_adapter import fetch_dog_images, fetch_dog_breeds
from .crypto_adapter import fetch_crypto_prices, fetch_trending_coins
from .meal_adapter import fetch_meals

__all__ = [
    "fetch_crossref_works",
    "fetch_arxiv_feed",
    "fetch_nasa_data",
    "fetch_dog_images",
    "fetch_dog_breeds",
    "fetch_crypto_prices",
    "fetch_trending_coins",
    "fetch_meals",
]


