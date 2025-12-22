import textwrap
import unittest

import requests

from adapters import fetch_arxiv_feed, fetch_crossref_works, fetch_nasa_data


class FakeResponse:
    def __init__(self, *, json_data=None, text_data="", status_code=200):
        self._json_data = json_data
        self.text = text_data
        self.status_code = status_code

    def json(self):
        if self._json_data is None:
            raise ValueError("JSON data was not provided for this fake response")
        return self._json_data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} error", response=self)


class FakeSession:
    def __init__(self):
        self.calls = []
        self._responses = []

    def queue_response(self, response):
        self._responses.append(response)

    def get(self, url, params=None, timeout=None):
        self.calls.append({"url": url, "params": params, "timeout": timeout})
        if not self._responses:
            raise AssertionError("No responses queued for FakeSession")
        return self._responses.pop(0)


class CrossrefAdapterTests(unittest.TestCase):
    def setUp(self):
        self.session = FakeSession()

    def test_normalizes_crossref_payload(self):
        payload = {
            "message": {
                "items": [
                    {
                        "DOI": "10.123/example",
                        "title": ["Example Research"],
                        "issued": {"date-parts": [[2023, 1, 10]]},
                        "container-title": ["Journal of Testing"],
                        "author": [
                            {"given": "Ada", "family": "Lovelace"},
                            {"given": "Alan", "family": "Turing"},
                        ],
                        "URL": "https://doi.org/10.123/example",
                    }
                ]
            }
        }
        self.session.queue_response(FakeResponse(json_data=payload))

        filters = {"from-pub-date": "2020-01-01", "type": "journal-article"}
        select = ["title", "author", "container-title"]
        result = fetch_crossref_works(
            query="machine learning",
            filters=filters,
            rows=1,
            select=select,
            mailto="tester@example.com",
            session=self.session,
            timeout=25,
        )

        self.assertEqual(
            result["summary"],
            [
                {
                    "doi": "10.123/example",
                    "title": "Example Research",
                    "issued": [2023, 1, 10],
                    "container_title": "Journal of Testing",
                    "author_list": ["Ada Lovelace", "Alan Turing"],
                    "url": "https://doi.org/10.123/example",
                }
            ],
        )
        call = self.session.calls[0]
        self.assertEqual(call["url"], "https://api.crossref.org/works")
        self.assertEqual(call["timeout"], 25)
        self.assertEqual(
            call["params"],
            {
                "query": "machine learning",
                "filter": "from-pub-date:2020-01-01,type:journal-article",
                "rows": 1,
                "select": "title,author,container-title",
                "mailto": "tester@example.com",
            },
        )


class ArxivAdapterTests(unittest.TestCase):
    def setUp(self):
        self.session = FakeSession()
        self.feed = textwrap.dedent(
            """\
            <?xml version="1.0" encoding="UTF-8"?>
            <feed xmlns="http://www.w3.org/2005/Atom">
              <entry>
                <id>http://arxiv.org/abs/1234.5678v1</id>
                <title>  Sample Paper Title  </title>
                <summary>  Summary of the paper  </summary>
                <published>2023-04-30T00:00:00Z</published>
                <author><name>Jane Doe</name></author>
                <author><name>John Smith</name></author>
                <category term="cs.AI" />
                <category term="stat.ML" />
                <link rel="alternate" type="text/html" href="http://example.com/view" />
                <link rel="related" type="application/pdf" href="http://example.com/pdf" />
              </entry>
            </feed>
            """
        )

    def test_parses_atom_feed(self):
        self.session.queue_response(FakeResponse(text_data=self.feed))

        result = fetch_arxiv_feed(
            search_query="cat:cs.AI",
            start=5,
            max_results=3,
            sort_by="lastUpdatedDate",
            sort_order="ascending",
            session=self.session,
            timeout=12,
        )

        self.assertEqual(result["data"], self.feed)
        self.assertEqual(
            result["summary"],
            [
                {
                    "id": "http://arxiv.org/abs/1234.5678v1",
                    "title": "Sample Paper Title",
                    "published": "2023-04-30T00:00:00Z",
                    "summary": "Summary of the paper",
                    "authors": ["Jane Doe", "John Smith"],
                    "categories": ["cs.AI", "stat.ML"],
                    "pdf_url": "http://example.com/pdf",
                }
            ],
        )
        call = self.session.calls[0]
        self.assertEqual(call["url"], "http://export.arxiv.org/api/query")
        self.assertEqual(call["timeout"], 12)
        self.assertEqual(
            call["params"],
            {
                "search_query": "cat:cs.AI",
                "start": 5,
                "max_results": 3,
                "sortBy": "lastUpdatedDate",
                "sortOrder": "ascending",
            },
        )


class NasaAdapterTests(unittest.TestCase):
    def setUp(self):
        self.session = FakeSession()

    def test_apod_summary(self):
        payload = {
            "date": "2024-01-15",
            "title": "A Beautiful Nebula",
            "media_type": "image",
            "url": "http://example.com/lowres.jpg",
            "hdurl": "http://example.com/highres.jpg",
            "explanation": "Stunning nebula",
        }
        self.session.queue_response(FakeResponse(json_data=payload))

        result = fetch_nasa_data(
            endpoint="apod",
            params={"date": "2024-01-15"},
            api_key="REAL_KEY",
            session=self.session,
            timeout=20,
        )

        self.assertEqual(result["data"], payload)
        self.assertEqual(
            result["summary"],
            {
                "date": "2024-01-15",
                "title": "A Beautiful Nebula",
                "media_type": "image",
                "url": "http://example.com/highres.jpg",
                "explanation": "Stunning nebula",
            },
        )
        call = self.session.calls[0]
        self.assertEqual(
            call["url"], "https://api.nasa.gov/planetary/apod"
        )
        self.assertEqual(call["timeout"], 20)
        self.assertEqual(
            call["params"], {"date": "2024-01-15", "api_key": "REAL_KEY"}
        )

    def test_neo_summary_is_limited(self):
        payload = {
            "element_count": 6,
            "near_earth_objects": {
                "2024-02-01": [
                    {"id": "1", "name": "Ast 1", "is_potentially_hazardous_asteroid": False, "estimated_diameter": {"meters": {"estimated_diameter_max": 10}}},
                    {"id": "2", "name": "Ast 2", "is_potentially_hazardous_asteroid": True, "estimated_diameter": {"meters": {"estimated_diameter_max": 20}}},
                    {"id": "3", "name": "Ast 3", "is_potentially_hazardous_asteroid": False, "estimated_diameter": {"meters": {"estimated_diameter_max": 30}}},
                ],
                "2024-02-02": [
                    {"id": "4", "name": "Ast 4", "is_potentially_hazardous_asteroid": False, "estimated_diameter": {"meters": {"estimated_diameter_max": 40}}},
                    {"id": "5", "name": "Ast 5", "is_potentially_hazardous_asteroid": False, "estimated_diameter": {"meters": {"estimated_diameter_max": 50}}},
                    {"id": "6", "name": "Ast 6", "is_potentially_hazardous_asteroid": True, "estimated_diameter": {"meters": {"estimated_diameter_max": 60}}},
                ],
            },
        }
        self.session.queue_response(FakeResponse(json_data=payload))

        result = fetch_nasa_data(
            endpoint="neo_feed",
            params={"start_date": "2024-02-01", "end_date": "2024-02-02"},
            api_key="DEMO",
            session=self.session,
        )

        summary = result["summary"]
        self.assertEqual(summary["element_count"], 6)
        notable = summary["notable_objects"]
        self.assertEqual(len(notable), 5)
        self.assertEqual(
            notable[0],
            {
                "id": "1",
                "name": "Ast 1",
                "approach_date": "2024-02-01",
                "hazardous": False,
                "estimated_diameter_meters": 10,
            },
        )
        self.assertEqual(notable[-1]["id"], "5")
        call = self.session.calls[0]
        self.assertEqual(
            call["url"], "https://api.nasa.gov/neo/rest/v1/feed"
        )
        self.assertEqual(
            call["params"],
            {"start_date": "2024-02-01", "end_date": "2024-02-02", "api_key": "DEMO"},
        )


if __name__ == "__main__":
    unittest.main()
