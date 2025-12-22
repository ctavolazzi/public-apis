from typing import Dict, List, Optional
from xml.etree import ElementTree

import requests


ARXIV_BASE_URL = "http://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


def _parse_entry(entry: ElementTree.Element) -> Dict[str, object]:
    title = entry.findtext("atom:title", default="", namespaces=ATOM_NS).strip()
    published = entry.findtext("atom:published", default="", namespaces=ATOM_NS)
    summary = entry.findtext("atom:summary", default="", namespaces=ATOM_NS).strip()

    authors = []
    for author in entry.findall("atom:author", ATOM_NS):
        name = author.findtext("atom:name", default="", namespaces=ATOM_NS).strip()
        if name:
            authors.append(name)

    categories = [
        category.get("term", "")
        for category in entry.findall("atom:category", ATOM_NS)
        if category.get("term")
    ]

    pdf_url = ""
    for link in entry.findall("atom:link", ATOM_NS):
        if link.get("type") == "application/pdf":
            pdf_url = link.get("href", "")
            break

    identifier = entry.findtext("atom:id", default="", namespaces=ATOM_NS)

    return {
        "id": identifier,
        "title": title,
        "published": published,
        "summary": summary,
        "authors": authors,
        "categories": categories,
        "pdf_url": pdf_url,
    }


def fetch_arxiv_feed(
    search_query: str,
    start: int = 0,
    max_results: int = 10,
    sort_by: str = "submittedDate",
    sort_order: str = "descending",
    session: Optional[requests.Session] = None,
    timeout: int = 15,
) -> Dict[str, object]:
    """
    Retrieve Atom feed results from the arXiv API.
    """
    params = {
        "search_query": search_query,
        "start": start,
        "max_results": max_results,
        "sortBy": sort_by,
        "sortOrder": sort_order,
    }

    if session is None:
        with requests.Session() as http:
            response = http.get(ARXIV_BASE_URL, params=params, timeout=timeout)
    else:
        response = session.get(ARXIV_BASE_URL, params=params, timeout=timeout)
    response.raise_for_status()

    feed_text = response.text
    root = ElementTree.fromstring(feed_text)
    entries = [_parse_entry(entry) for entry in root.findall("atom:entry", ATOM_NS)]

    return {"data": feed_text, "summary": entries}
