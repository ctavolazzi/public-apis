# Web Demo - Scholarly API Explorer

The browser demo now ships with a wiki-style layout inspired by research portals:

- Persistent sidebar for tool navigation and a live “recent queries” ledger
- A main canvas where each submission becomes a timestamped wiki block
- Card-based summaries tailored per adapter (Crossref author chips, arXiv category tags, APOD media, NEO hazard flags)
- Collapsible `<details>` sections with syntax-highlighted JSON for normalized summaries and raw payloads

## Setup

1. (Optional) create/activate a virtual environment.
2. Install dependencies:

   ```bash
   python3 -m pip install --upgrade pip
   python3 -m pip install flask requests
   ```

   _Tip: `pip install -r scripts/requirements.txt flask` also works if you want to reuse the repository’s pinned requests version._

3. Export any credentials you want the server to reuse (all optional but recommended):

   ```bash
   export CROSSREF_MAILTO="you@example.com"
   export NASA_API_KEY="YOUR_NASA_KEY"   # falls back to DEMO_KEY automatically
   export FLASK_SECRET_KEY="something-random"
   ```

## Run the demo

From the repository root:

```bash
FLASK_APP=web_demo.app flask run --reload --port 5050
```

Open <http://127.0.0.1:5050> and try each adapter. Requests now append to their respective wiki stacks, so you can compare multiple runs at once.

> **Tip:** The NASA NEO form still auto-fills a two-day window ending today (the safest default for the feed’s seven-day cap), but the sidebar button lets you reset that range anytime.

## Testing ideas

- Start with default values to verify the adapters respond as expected
- Tweak Crossref filters (`from-pub-date:2023-01-01,type:journal-article`) or arXiv queries (`ti:"graph neural networks"`) and confirm the cards update accordingly
- Flip the APOD image-quality select to “Request HD” and inspect the normalized `url` value
- Try empty/invalid inputs to see the inline error blocks in action and capture fixtures for automated tests later
