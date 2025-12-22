# Console Logging Guide

The Flask web demo now includes comprehensive console logging to help debug and investigate API adapter behavior.

## How to Use

1. Open your browser's Developer Tools (F12 or Cmd+Opt+I)
2. Navigate to the **Console** tab
3. Load the demo at `http://127.0.0.1:5050`
4. Submit any adapter form and watch the logs

## Log Categories

### 🚀 Initialization
- App startup message
- Available adapters list
- Form handlers registration
- Default date range setup

### 📤 Form Submission
- **Format:** `📤 [adapter-name] Form submitted`
- Shows when a form is submitted
- Includes all form field values

### 🌐 Network Requests
- **Format:** `🌐 [adapter-name] Fetching /api/endpoint...`
- Shows outgoing API request
- Includes endpoint URL

### ⏱️ Response Timing
- **Format:** `⏱️ [adapter-name] Response received in XXms (status: 200)`
- Shows response time and HTTP status
- Helps identify slow requests

### 📦 Payload Inspection
- **Format:** `📦 [adapter-name] Payload:`
- Full response payload logged as object
- Expandable in console for deep inspection

### 🎨 Rendering
- **Format:** `🎨 [adapter-name] Displaying results...`
- Shows rendering pipeline start
- Includes record count and renderer name
- Tracks Prism highlighting application

### 📋 Copy Operations
- Shows byte size of copied content
- Success/failure feedback
- Tracks clipboard API usage

### ❌ Error Tracking
- **Format:** `❌ [adapter-name] Request failed:`
- Full error object with stack trace
- HTTP error details

## Example Console Output

```
🔬 Scholarly API Explorer
Console logging enabled for debugging
Available adapters: (4) ['crossref', 'arxiv', 'nasa-apod', 'nasa-neo']
🚀 API Adapters Demo initialized
🗓️ Set default NEO range: 2025-11-12 to 2025-11-14
✅ All form handlers registered

📤 [crossref] Form submitted
📋 [crossref] Form data: {query: 'machine learning', rows: '5', filters: '', select: '', mailto: ''}
🌐 [crossref] Fetching /api/crossref...
⏱️ [crossref] Response received in 1234.56ms (status: 200)
📦 [crossref] Payload: {success: true, summary: Array(5), data: {…}}
✨ [crossref] Rendering 5 result(s)
🎨 [crossref] Displaying results...
🔬 Rendering Crossref summary with 5 items
📊 [crossref] Rendering 5 record(s) using renderCrossrefSummary
🔘 [crossref] Attached 2 copy button listener(s)
🎨 [crossref] Applying Prism syntax highlighting...
✅ [crossref] Results displayed successfully

📋 Copying 1234 bytes to clipboard...
✅ Successfully copied 1234 bytes
```

## Filtering Logs

Use the browser console filter to focus on specific adapters:

- Type `[crossref]` to see only Crossref logs
- Type `[arxiv]` to see only arXiv logs
- Type `[nasa-apod]` to see only NASA APOD logs
- Type `[nasa-neo]` to see only NASA NEO logs
- Type `❌` to see only errors
- Type `⏱️` to see only timing info

## Tips

1. **Performance debugging**: Look for long response times in `⏱️` logs
2. **Data inspection**: Click the expand arrow on `📦 Payload` to explore structure
3. **Error diagnosis**: Check `❌` logs for full error details
4. **Form debugging**: Verify `📋 Form data` matches your inputs
5. **Copy issues**: Watch for clipboard permission errors in `📋 Copying` logs

## Disabling Logs

If you want to disable logging, open the browser console and run:

```javascript
console.log = () => {};
console.error = () => {};
```

Or edit `web_demo/templates/index.html` and remove the `console.log()` calls.

