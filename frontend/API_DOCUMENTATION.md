# API Documentation

This document provides detailed information about the API routes available in the Scholarly API Research Portal.

## Overview

All API routes are implemented as SvelteKit server routes and follow RESTful principles. They accept `POST` requests with form-encoded data and return JSON responses.

## Authentication

- **Crossref**: No authentication required. Optional `mailto` parameter improves rate limits.
- **arXiv**: No authentication required.
- **NASA**: Optional API key. Defaults to `DEMO_KEY` which has strict rate limits.

## Base URL

When running locally:
```
http://localhost:5173/api/
```

In production, relative paths are used: `/api/`

## Response Formats

### Success Response

```typescript
{
  success: true,
  summary: any,      // Normalized data optimized for UI display
  data: any          // Raw API response for debugging
}
```

### Error Response

```typescript
{
  message: string    // Human-readable error message
}
```

HTTP status codes:
- `200` - Success
- `500` - Internal server error
- `502` - Upstream API error
- `504` - Request timeout

## Endpoints

### 1. Crossref Works

Search for scholarly publications via the Crossref REST API.

**Endpoint:** `POST /api/crossref`

**Content-Type:** `application/x-www-form-urlencoded`

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `query` | string | No | - | Free-text search query |
| `rows` | number | No | 5 | Number of results (1-100) |
| `filters` | string | No | - | Comma-separated key:value pairs (e.g., `from-pub-date:2023-01-01,type:journal-article`) |
| `select` | string | No | - | Comma-separated list of fields to return |
| `mailto` | string | No | - | Email address for polite pool access |

**Common Filters:**
- `from-pub-date:YYYY-MM-DD` - Published after date
- `until-pub-date:YYYY-MM-DD` - Published before date
- `type:TYPE` - Work type (e.g., `journal-article`, `book-chapter`)
- `issn:ISSN` - Journal ISSN
- `has-orcid:true` - Authors with ORCID IDs

**Example Request:**

```bash
curl -X POST http://localhost:5173/api/crossref \
  -d "query=machine+learning" \
  -d "rows=5" \
  -d "filters=from-pub-date:2023-01-01,type:journal-article"
```

**Summary Response Schema:**

```typescript
{
  doi: string,              // Digital Object Identifier
  title: string,            // Publication title
  issued: number[],         // Publication date [year, month, day]
  container_title: string,  // Journal/conference name
  author_list: string[],    // List of author names
  url: string               // Crossref URL
}[]
```

---

### 2. arXiv Search

Query the arXiv preprint archive.

**Endpoint:** `POST /api/arxiv`

**Content-Type:** `application/x-www-form-urlencoded`

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `search_query` | string | Yes | `all:electron` | arXiv query syntax |
| `start` | number | No | 0 | Start index for pagination |
| `max_results` | number | No | 10 | Maximum results (1-100) |
| `sort_by` | string | No | `submittedDate` | Sort field |
| `sort_order` | string | No | `descending` | Sort order |

**Query Syntax:**
- `all:term` - Search all fields
- `ti:term` - Title
- `au:name` - Author
- `abs:term` - Abstract
- `cat:category` - Category (e.g., `cat:cs.AI`)
- Combine with `AND`, `OR`, `ANDNOT`

**Sort Options:**
- `relevance` - By relevance
- `lastUpdatedDate` - By last update
- `submittedDate` - By submission date

**Example Request:**

```bash
curl -X POST http://localhost:5173/api/arxiv \
  -d "search_query=cat:cs.AI+AND+ti:neural" \
  -d "max_results=10" \
  -d "sort_by=submittedDate"
```

**Summary Response Schema:**

```typescript
{
  id: string,           // arXiv identifier
  title: string,        // Paper title
  published: string,    // Publication date (ISO 8601)
  summary: string,      // Abstract
  authors: string[],    // List of authors
  categories: string[], // arXiv categories
  pdf_url: string       // Direct PDF link
}[]
```

---

### 3. NASA APOD

Retrieve NASA's Astronomy Picture of the Day.

**Endpoint:** `POST /api/nasa/apod`

**Content-Type:** `application/x-www-form-urlencoded`

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `date` | string | No | Today | Date in YYYY-MM-DD format |
| `hd` | boolean | No | false | Request HD image URL |
| `api_key` | string | No | DEMO_KEY | NASA API key |

**Example Request:**

```bash
curl -X POST http://localhost:5173/api/nasa/apod \
  -d "date=2024-01-01" \
  -d "hd=true"
```

**Summary Response Schema:**

```typescript
{
  date: string,        // Image date
  title: string,       // Image title
  media_type: string,  // "image" or "video"
  url: string,         // Image/video URL
  explanation: string  // Description
}
```

---

### 4. NASA Near Earth Objects

Query Near Earth Object data for a date range.

**Endpoint:** `POST /api/nasa/neo`

**Content-Type:** `application/x-www-form-urlencoded`

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `start_date` | string | No | 2 days ago | Start date (YYYY-MM-DD) |
| `end_date` | string | No | Today | End date (YYYY-MM-DD) |
| `api_key` | string | No | DEMO_KEY | NASA API key |

**Note:** Date range cannot exceed 7 days.

**Example Request:**

```bash
curl -X POST http://localhost:5173/api/nasa/neo \
  -d "start_date=2024-11-01" \
  -d "end_date=2024-11-02"
```

**Summary Response Schema:**

```typescript
{
  element_count: number,        // Total NEO count
  notable_objects: [{
    id: string,                 // NEO identifier
    name: string,               // NEO name
    approach_date: string,      // Close approach date
    hazardous: boolean,         // Potentially hazardous?
    estimated_diameter_meters: number  // Max diameter estimate
  }]  // Top 5 objects
}
```

---

## Error Handling

All endpoints implement consistent error handling:

1. **Input Validation**: Invalid parameters return 400 with descriptive message
2. **Upstream Errors**: API errors return the upstream status code with error details
3. **Timeouts**: Requests that exceed timeout return 504
4. **Server Errors**: Unexpected errors return 500 with sanitized message

**Example Error Response:**

```json
{
  "message": "Upstream API error: NASA API error: 429 Too Many Requests"
}
```

## Rate Limits

### Crossref
- No strict rate limits
- Use `mailto` parameter for "polite pool" (higher limits)
- Recommended: 1 request per second

### arXiv
- No official rate limit
- Recommended: 1 request per 3 seconds
- Bulk queries should be done with pagination

### NASA
- **DEMO_KEY**: 30 requests per hour, 50 requests per day
- **Personal Key**: 1000 requests per hour
- Get a free key at: https://api.nasa.gov/

## Best Practices

1. **Use Environment Variables**: Set `NASA_API_KEY` and `CROSSREF_MAILTO` in `.env`
2. **Handle Rate Limits**: Implement retry logic with exponential backoff
3. **Cache Results**: Cache responses to avoid redundant API calls
4. **Pagination**: Use pagination for large result sets (arXiv, Crossref)
5. **Error Handling**: Always check the `success` field in responses

## Testing

Use the included test commands:

```bash
# Test Crossref
curl -X POST http://localhost:5173/api/crossref \
  -d "query=machine+learning&rows=2"

# Test arXiv
curl -X POST http://localhost:5173/api/arxiv \
  -d "search_query=all:electron&max_results=2"

# Test NASA APOD
curl -X POST http://localhost:5173/api/nasa/apod

# Test NASA NEO
curl -X POST http://localhost:5173/api/nasa/neo \
  -d "start_date=2024-11-01&end_date=2024-11-02"
```

## TypeScript Types

All types are defined in `src/lib/adapters/types.ts`:

```typescript
export interface ApiResponse<T> {
  data: any;
  summary: T;
}

export interface CrossrefSummary { /* ... */ }
export interface ArxivEntry { /* ... */ }
export interface NasaApodSummary { /* ... */ }
export interface NasaNeoSummary { /* ... */ }
```

Import and use in your code:

```typescript
import type { ApiResponse, CrossrefSummary } from '$lib/adapters/types';

const response: ApiResponse<CrossrefSummary[]> = await fetchCrossrefWorks({
  query: 'machine learning'
});
```

