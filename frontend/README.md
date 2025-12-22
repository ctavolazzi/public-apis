# Scholarly API Research Portal

A SvelteKit-based web application for querying academic databases and space science APIs. This application provides a unified interface for searching through Crossref, arXiv, and NASA's APOD and NEO feeds.

## Architecture

This is a **full-stack SvelteKit application** with:

- **Frontend**: Svelte 5 components with TypeScript
- **Backend**: SvelteKit API routes (`+server.ts` files)
- **Adapters**: TypeScript modules that communicate with external APIs

### Project Structure

```
frontend/
├── src/
│   ├── lib/
│   │   └── adapters/          # API client adapters
│   │       ├── types.ts        # Shared TypeScript types
│   │       ├── crossref.ts     # Crossref API client
│   │       ├── arxiv.ts        # arXiv API client
│   │       └── nasa.ts         # NASA API client (APOD & NEO)
│   └── routes/
│       ├── +page.svelte        # Main UI
│       ├── +layout.svelte      # Layout wrapper
│       └── api/                # SvelteKit API routes
│           ├── crossref/
│           │   └── +server.ts  # Crossref endpoint
│           ├── arxiv/
│           │   └── +server.ts  # arXiv endpoint
│           └── nasa/
│               ├── apod/
│               │   └── +server.ts  # NASA APOD endpoint
│               └── neo/
│                   └── +server.ts  # NASA NEO endpoint
├── .env.example                # Environment variable template
├── package.json
└── svelte.config.js
```

## Features

### Supported APIs

1. **Crossref** - Scholarly metadata and DOI lookup
2. **arXiv** - Preprint archive search
3. **NASA APOD** - Astronomy Picture of the Day
4. **NASA NEO** - Near Earth Object tracking

### UI Features

- Wiki-style accumulating results
- Collapsible sections with timestamps
- JSON viewers for raw and normalized data
- Responsive design with sidebar navigation
- Recent query tracking

## Getting Started

### Prerequisites

- Node.js 18+ and npm
- (Optional) NASA API key for higher rate limits

### Installation

```bash
cd frontend
npm install
```

### Environment Variables

Copy `.env.example` to `.env` and optionally set:

```bash
# NASA API Key (optional - defaults to DEMO_KEY)
NASA_API_KEY=your_key_here

# Crossref Mailto (optional - improves rate limits)
CROSSREF_MAILTO=your_email@example.com
```

Get a NASA API key at: https://api.nasa.gov/

### Development

```bash
npm run dev
```

Visit `http://localhost:5173`

### Building for Production

```bash
npm run build
npm run preview
```

## API Routes

All API routes accept `POST` requests with form data and return JSON responses.

### Common Response Format

```typescript
{
  "success": boolean,
  "summary": any,      // Normalized, UI-friendly data
  "data": any          // Raw API response
}
```

### Error Response Format

```typescript
{
  "message": string    // Error description
}
```

### Crossref API

**Endpoint:** `POST /api/crossref`

**Form Parameters:**
- `query` (optional): Search query string
- `rows` (optional): Number of results (1-100, default: 5)
- `filters` (optional): Comma-separated key:value pairs (e.g., `from-pub-date:2023-01-01,type:journal-article`)
- `select` (optional): Comma-separated list of fields to return
- `mailto` (optional): Email for polite pool access

**Summary Format:**
```typescript
{
  doi: string,
  title: string,
  issued: number[],
  container_title: string,
  author_list: string[],
  url: string
}[]
```

### arXiv API

**Endpoint:** `POST /api/arxiv`

**Form Parameters:**
- `search_query` (required): arXiv query syntax (e.g., `all:electron`)
- `start` (optional): Start index (default: 0)
- `max_results` (optional): Max results (1-100, default: 10)
- `sort_by` (optional): Sort field (default: `submittedDate`)
- `sort_order` (optional): Sort order (default: `descending`)

**Summary Format:**
```typescript
{
  id: string,
  title: string,
  published: string,
  summary: string,
  authors: string[],
  categories: string[],
  pdf_url: string
}[]
```

### NASA APOD API

**Endpoint:** `POST /api/nasa/apod`

**Form Parameters:**
- `date` (optional): Date in YYYY-MM-DD format
- `hd` (optional): Set to `true` for HD image
- `api_key` (optional): NASA API key (overrides env var)

**Summary Format:**
```typescript
{
  date: string,
  title: string,
  media_type: string,
  url: string,
  explanation: string
}
```

### NASA NEO API

**Endpoint:** `POST /api/nasa/neo`

**Form Parameters:**
- `start_date` (optional): Start date in YYYY-MM-DD format (default: 2 days ago)
- `end_date` (optional): End date in YYYY-MM-DD format (default: today)
- `api_key` (optional): NASA API key (overrides env var)

**Summary Format:**
```typescript
{
  element_count: number,
  notable_objects: [{
    id: string,
    name: string,
    approach_date: string,
    hazardous: boolean,
    estimated_diameter_meters: number
  }]
}
```

## Development Notes

### TypeScript Adapters

All API adapters are implemented in TypeScript with proper error handling and timeouts. They use the native `fetch()` API for HTTP requests.

### Server-Side Rendering

The API routes run server-side in Node.js. Some browser APIs (like `DOMParser`) are not available, so we use alternative approaches (regex-based XML parsing for arXiv).

### Rate Limiting

- **Crossref**: No API key required. Use `mailto` parameter for polite pool access.
- **arXiv**: No API key required. Rate limits apply per IP.
- **NASA**: DEMO_KEY has strict rate limits. Register for a free API key for production use.

## Testing

```bash
# Build the application
npm run build

# Start dev server for testing
npm run dev

# Test API endpoints
curl -X POST http://localhost:5173/api/crossref -d "query=machine+learning&rows=2"
curl -X POST http://localhost:5173/api/arxiv -d "search_query=all:electron&max_results=2"
curl -X POST http://localhost:5173/api/nasa/apod
curl -X POST http://localhost:5173/api/nasa/neo -d "start_date=2024-11-01&end_date=2024-11-02"
```

## Migration from Flask

This application was migrated from a Python Flask backend to a full TypeScript/SvelteKit stack. The migration included:

1. Rewriting Python adapters to TypeScript
2. Creating SvelteKit API routes (`+server.ts`)
3. Updating frontend to use relative API paths
4. Adding environment variable support
5. Implementing proper error handling and type safety

## License

See LICENSE file in the repository root.
