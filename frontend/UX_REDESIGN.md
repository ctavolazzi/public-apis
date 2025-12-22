# API Wiki UX Redesign - User Story Driven

## User Stories Addressed

### US1: Multi-API Comparison Dashboard
**As a researcher tracking literature, I want to execute Crossref, arXiv, and NASA queries from a single dashboard so I can compare results without switching tools.**

**Solution:**
- Compact tab-based API selector at top
- Split-screen mode (optional): Query builder | Results
- "Compare Mode" button to view 2-3 results side-by-side
- Pin/favorite results for later comparison
- Quick switch between APIs without losing context

### US2: Session Persistence
**As someone returning after a break, I want my prior wiki sections, recent queries, and preferred date ranges to persist so I can pick up where I left off.**

**Solution:**
- Save to localStorage:
  - All query history (last 50)
  - All result sections with timestamps
  - Form field defaults per API
  - NEO date ranges
  - Sidebar state (open/closed)
- "Restore Last Session" button on load
- "Clear History" option in settings

### US3: Mobile Experience
**As a mobile user, I want responsive, collapsible sidebar and touch-friendly controls so I can run queries on my phone during conferences.**

**Solution:**
- Swipeable sidebar (already exists, enhance)
- Bottom sheet for forms on mobile
- Larger tap targets (min 44x44px)
- Sticky header with quick access
- Horizontal swipe between result cards
- FAB (floating action button) for quick query

### US4: Dark Mode Preference
**As a night-owl analyst, I want a dark-mode toggle that remembers my preference so long sessions are easier on my eyes.**

**Solution:**
- ✅ Already implemented
- Enhance: Auto-detect system preference on first visit
- Add: Scheduled dark mode (auto at sunset)

### US5: Expandable Result Cards
**As a team member reviewing past findings, I want each query to capture normalized summaries and raw JSON in expandable cards so I can inspect both curated and raw data on demand.**

**Solution:**
- ✅ Already exists
- Enhance:
  - Tab view (Summary | Raw JSON | Metadata)
  - Copy button for each section
  - "Share" button (generate link/export)
  - Syntax highlighting for JSON (use Prism)
  - Diff view for comparing two results

### US6: Status Feedback
**As someone running multiple feeds, I want toast notifications and loading overlays so I know when a request is in flight or if it fails without digging into logs.**

**Solution:**
- ✅ Already implemented
- Enhance:
  - Show request timing in toast
  - "Retry" button in error toast
  - Queue multiple requests (show count)
  - Progress bar for slow requests
  - Rate limit warnings

## New Layout Architecture

```
┌─────────────────────────────────────────────────────────┐
│ 🚀 API Wiki    [Recent ▼] [Compare] [Settings] [🌙]    │  <- Sticky header
├─────────────────────────────────────────────────────────┤
│                                                         │
│  [📚 Crossref] [📄 arXiv] [🌌 NASA APOD] [🌍 NASA NEO] │  <- Tabs (compact)
│  ─────────────                                          │
│                                                         │
│  ┌─ Query Builder ──────────┐ ┌─ Results ─────────────┐│
│  │                           │ │                       ││
│  │ Quick Start:              │ │ ▼ Crossref #1        ││
│  │ • [Latest ML Papers]      │ │   Summary | Raw | ⋮  ││
│  │ • [Climate Research]      │ │                       ││
│  │ • [COVID Studies]         │ │ ▼ Crossref #2        ││
│  │                           │ │   (collapsed)         ││
│  │ Custom Query:             │ │                       ││
│  │ ┌─────────────────────┐   │ │ [Export All]         ││
│  │ │ machine learning    │   │ │ [Compare Selected]   ││
│  │ └─────────────────────┘   │ │                       ││
│  │                           │ │                       ││
│  │ ▼ Advanced Options        │ │                       ││
│  │   (collapsed by default)  │ │                       ││
│  │                           │ │                       ││
│  │ [🔍 Run Query]  [💾 Save] │ │                       ││
│  └───────────────────────────┘ └───────────────────────┘│
│                                                         │
│  [📌 Pinned Results: 3]  [⏱️ Recent Queries: 8]        │  <- Footer stats
└─────────────────────────────────────────────────────────┘

Mobile (< 768px):
┌─────────────────┐
│ 🚀 API Wiki  ☰ │  <- Hamburger menu
├─────────────────┤
│ Tabs (scroll)   │
├─────────────────┤
│ Results stack   │
│ vertically      │
└─────────────────┘
│ ⊕ Query (FAB)   │  <- Floating button opens bottom sheet
```

## Implementation Priority

1. **Phase 1: Persistence** (30 min)
   - Save query history to localStorage
   - Restore sections on reload
   - Remember form defaults

2. **Phase 2: Quick Actions** (45 min)
   - Pre-filled query templates
   - One-click popular searches
   - Recent queries dropdown

3. **Phase 3: Comparison Mode** (1 hour)
   - Select multiple results
   - Side-by-side view
   - Diff highlighting

4. **Phase 4: Mobile Refinement** (45 min)
   - Bottom sheet for forms
   - Swipe gestures
   - FAB for quick access

5. **Phase 5: Enhanced Feedback** (30 min)
   - Request timing
   - Retry buttons
   - Queue indicators

## Key UX Improvements

### Before:
- 4 giant forms always visible
- Scroll hell
- No way to compare
- Lose everything on refresh
- Forms buried on mobile

### After:
- Compact tabs, one visible at a time
- Quick templates for common queries
- Comparison mode with 2-3 results side-by-side
- Complete persistence
- Mobile-first with bottom sheets
- Smart defaults pre-filled

## Feature Additions

1. **Recent Queries Dropdown**
   - Last 20 queries with one-click re-run
   - Show timestamp and result count
   - Clear individual or all

2. **Quick Start Templates**
   - Per API: 3-5 pre-configured searches
   - "Latest AI Research" → pre-filled arXiv query
   - "Today's APOD" → auto-fill today's date
   - "This Week's NEOs" → auto date range

3. **Comparison View**
   - Checkbox on each result
   - "Compare Selected (2)" button
   - Split screen with synchronized scrolling
   - Highlight differences in metadata

4. **Pin/Favorite System**
   - Star icon on result cards
   - Pinned section at top
   - Persist across sessions
   - Max 10 pinned results

5. **Export Options**
   - Export single result (JSON/CSV)
   - Export all results
   - Generate shareable link
   - Copy citation format

## Metrics to Track

- Average queries per session
- Most used APIs
- Common query patterns
- Comparison feature usage
- Mobile vs desktop split
- Dark mode adoption

## Next Steps

1. Implement Phase 1 (persistence)
2. Get user feedback
3. Iterate on comparison mode
4. Mobile testing with real users
5. Add export features based on demand

