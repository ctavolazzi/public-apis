const ADAPTER_LABELS = {
  crossref: 'Crossref Search',
  arxiv: 'arXiv Query',
  'nasa-apod': 'NASA APOD',
  'nasa-neo': 'NASA NEO Feed',
  dog: '🐕 Dog Images',
  crypto: '💰 Crypto Prices',
  meal: '🍽️ Meal Recipes',
};

const summaryRenderers = {
  crossref: renderCrossrefSummary,
  arxiv: renderArxivSummary,
  'nasa-apod': renderApodSummary,
  'nasa-neo': renderNeoSummary,
  dog: renderDogSummary,
  crypto: renderCryptoSummary,
  meal: renderMealSummary,
};

const queryCounters = { crossref: 0, arxiv: 0, 'nasa-apod': 0, 'nasa-neo': 0, dog: 0, crypto: 0, meal: 0 };
const recentHistory = [];

document.addEventListener('DOMContentLoaded', () => {
  setDefaultNeoRange();
  const neoPresetButton = document.getElementById('neo-window-btn');
  if (neoPresetButton) {
    neoPresetButton.addEventListener('click', () => fillRecommendedNeoRange(true));
  }

  [
    { formId: 'nasa-apod-form', endpoint: '/api/nasa/apod', loadingId: 'nasa-apod-loading', adapterKey: 'nasa-apod', resultsId: 'nasa-apod-results' },
    { formId: 'crossref-form', endpoint: '/api/crossref', loadingId: 'crossref-loading', adapterKey: 'crossref', resultsId: 'crossref-results' },
    { formId: 'arxiv-form', endpoint: '/api/arxiv', loadingId: 'arxiv-loading', adapterKey: 'arxiv', resultsId: 'arxiv-results' },
    { formId: 'nasa-neo-form', endpoint: '/api/nasa/neo', loadingId: 'nasa-neo-loading', adapterKey: 'nasa-neo', resultsId: 'nasa-neo-results' },
    { formId: 'dog-form', endpoint: '/api/dog', loadingId: 'dog-loading', adapterKey: 'dog', resultsId: 'dog-results' },
    { formId: 'crypto-form', endpoint: '/api/crypto', loadingId: 'crypto-loading', adapterKey: 'crypto', resultsId: 'crypto-results' },
    { formId: 'meal-form', endpoint: '/api/meal', loadingId: 'meal-loading', adapterKey: 'meal', resultsId: 'meal-results' },
  ].forEach(handleFormSubmit);
});

function handleFormSubmit({ formId, endpoint, loadingId, adapterKey, resultsId }) {
  const form = document.getElementById(formId);
  const loading = document.getElementById(loadingId);
  if (!form) return;

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const submitButton = form.querySelector('button[type="submit"]');
    submitButton.disabled = true;
    loading.style.display = 'inline-flex';

    const formData = new FormData(form);
    const plainData = Object.fromEntries(formData.entries());

    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        body: formData,
      });
      const payload = await response.json();

      if (!response.ok || !payload.success) {
        throw new Error(payload.error || `Request failed (${response.status})`);
      }

      appendWikiBlock({
        adapterKey,
        summary: payload.summary,
        rawData: payload.data,
        formValues: plainData,
        resultsId,
      });
    } catch (error) {
      console.error(`[${adapterKey}]`, error);
      appendWikiBlock({
        adapterKey,
        summary: renderEmptyState(error.message),
        rawData: { error: error.message },
        formValues: plainData,
        resultsId,
        isError: true,
      });
    } finally {
      submitButton.disabled = false;
      loading.style.display = 'none';
    }
  });
}

function appendWikiBlock({ adapterKey, summary, rawData, formValues, resultsId, isError = false }) {
  const container = document.getElementById(resultsId);
  if (!container) return;
  const emptyState = container.querySelector('.empty-state');
  if (emptyState) {
    emptyState.remove();
  }

  queryCounters[adapterKey] = (queryCounters[adapterKey] || 0) + 1;
  const count = queryCounters[adapterKey];
  const timestamp = new Date();
  const title = `${ADAPTER_LABELS[adapterKey] || 'Adapter'} ${count}`;
  const subtitle = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' }).format(timestamp);
  const metadata = renderMetadata(adapterKey, formValues) || 'Default parameters';

  const summaryMarkup = typeof summary === 'string' ? summary : (summaryRenderers[adapterKey] || renderFallbackSummary)(summary);
  const summaryJson = formatJson(summary);
  const rawJson = formatJson(rawData);

  const block = document.createElement('article');
  block.className = 'wiki-block';
  block.innerHTML = `
    <div class="wiki-block-header">
      <div>
        <h4>${escapeHtml(title)}</h4>
        <p class="block-meta">${escapeHtml(subtitle)} · ${escapeHtml(metadata)}</p>
      </div>
      <button type="button" class="wiki-btn ghost remove-btn">Remove</button>
    </div>
    <div class="summary-wrapper">
      ${summaryMarkup}
    </div>
    <details class="wiki-details" open>
      <summary>View normalized summary JSON</summary>
      <pre><code class="language-json">${escapeHtml(summaryJson)}</code></pre>
    </details>
    <details class="wiki-details">
      <summary>View raw API response</summary>
      <pre><code class="language-json">${escapeHtml(rawJson)}</code></pre>
    </details>
  `;

  block.querySelector('.remove-btn').addEventListener('click', () => block.remove());
  container.prepend(block);

  if (window.Prism) {
    Prism.highlightAllUnder(block);
  }

  if (!isError) {
    updateRecentQueries({ label: title, timestamp, metadata });
  }
}

function updateRecentQueries(entry) {
  const list = document.getElementById('recent-queries');
  if (!list) return;
  recentHistory.unshift(entry);
  recentHistory.splice(5);

  if (recentHistory.length === 0) {
    list.innerHTML = '<li class="recent-empty">No queries yet</li>';
    return;
  }

  list.innerHTML = recentHistory
    .map((item) => {
      const time = new Intl.DateTimeFormat(undefined, { hour: 'numeric', minute: '2-digit' }).format(item.timestamp);
      return `<li><span class="recent-label">${escapeHtml(item.label)}</span><time>${escapeHtml(time)}</time></li>`;
    })
    .join('');
}

function renderMetadata(adapterKey, values) {
  switch (adapterKey) {
    case 'crossref':
      return values.query ? `Query: ${values.query}` : 'Default parameters';
    case 'arxiv':
      return values.search_query ? `Query: ${values.search_query}` : 'Default arXiv pull';
    case 'nasa-apod':
      return values.date ? `Date ${values.date}` : 'Latest APOD';
    case 'nasa-neo':
      return values.start_date || values.end_date
        ? `${values.start_date || 'start?'} → ${values.end_date || 'end?'}`
        : 'Recommended window';
    default:
      return '';
  }
}

function renderCrossrefSummary(items) {
  if (!Array.isArray(items) || items.length === 0) {
    return renderEmptyState('No Crossref results. Try broadening your query.');
  }
  return `<div class="summary-grid">${items
    .map((item) => {
      const authors = Array.isArray(item.author_list) ? item.author_list.join(', ') : 'Unknown author';
      const doi = item.doi ? `<span class="badge doi-badge">${escapeHtml(item.doi)}</span>` : '';
      const url = safeUrl(item.url);
      const issued = Array.isArray(item.issued) ? item.issued.join('-') : '';
      const containerTitle = item.container_title ? `${item.container_title}${issued ? ` · ${issued}` : ''}` : issued;
      return `
        <div class="summary-card">
          <h4>${escapeHtml(item.title || 'Untitled work')}</h4>
          <p>${escapeHtml(authors)}</p>
          <p>${escapeHtml(containerTitle || '')}</p>
          <div class="summary-meta-row">
            ${doi}
            ${url ? `<a class="link-button" href="${url}" target="_blank" rel="noopener">View record →</a>` : ''}
          </div>
        </div>`;
    })
    .join('')}</div>`;
}

function renderArxivSummary(entries) {
  if (!Array.isArray(entries) || entries.length === 0) {
    return renderEmptyState('No arXiv entries for this request.');
  }
  return `<div class="summary-grid">${entries
    .map((entry) => {
      const categories = Array.isArray(entry.categories)
        ? entry.categories.map((cat) => `<span class="category-chip">${escapeHtml(cat)}</span>`).join('')
        : '';
      const pdfLink = safeUrl(entry.pdf_url);
      return `
        <div class="summary-card">
          <h4>${escapeHtml(entry.title || 'Untitled preprint')}</h4>
          <p>${escapeHtml((entry.authors || []).join(', ') || 'Unknown authors')}</p>
          <p>${escapeHtml(entry.published || '')}</p>
          <div class="category-row">${categories}</div>
          ${pdfLink ? `<a class="link-button" href="${pdfLink}" target="_blank" rel="noopener">Download PDF</a>` : ''}
        </div>`;
    })
    .join('')}</div>`;
}

function renderApodSummary(summary) {
  if (!summary || typeof summary !== 'object') {
    return renderEmptyState('No APOD summary available yet.');
  }
  const mediaUrl = safeUrl(summary.url);
  const isImage = summary.media_type === 'image';
  const mediaContent = isImage
    ? `<img src="${mediaUrl}" alt="${escapeHtml(summary.title || 'Astronomy Picture')}" loading="lazy" />`
    : `<div class="video-preview"><a class="link-button" href="${mediaUrl}" target="_blank" rel="noopener">View video →</a></div>`;
  return `
    <div class="summary-card">
      <div class="apod-media">
        ${mediaContent}
        <div class="apod-overlay">
          <h3>${escapeHtml(summary.title || 'Astronomy Picture')}</h3>
          <p>${escapeHtml(summary.date || '')}</p>
        </div>
      </div>
      <p class="apod-description">${escapeHtml(summary.explanation || 'No explanation provided.')}</p>
    </div>`;
}

function renderNeoSummary(summary) {
  if (!summary || typeof summary !== 'object') {
    return renderEmptyState('No NEO data returned.');
  }
  const objects = Array.isArray(summary.notable_objects) ? summary.notable_objects : [];
  if (!objects.length) {
    return renderEmptyState('No notable objects within this window.');
  }
  const countBadge = `<span class="badge">Total objects: ${summary.element_count ?? objects.length}</span>`;
  return `
    <div class="summary-card">
      <div class="neo-header">
        <h4>Top approaches</h4>
        ${countBadge}
      </div>
      <div class="neo-grid">
        ${objects
          .map((neo) => {
            const hazardous = !!neo.hazardous;
            const diameter = neo.estimated_diameter_meters ? `${Math.round(neo.estimated_diameter_meters)} m` : 'Unknown size';
            return `
              <div class="neo-card ${hazardous ? 'danger' : ''}">
                <strong>${escapeHtml(neo.name || neo.id || 'Object')}</strong>
                <p>Approach: ${escapeHtml(neo.approach_date || 'n/a')}</p>
                <p>Diameter: ${escapeHtml(diameter)}</p>
                ${hazardous ? '<p class="hazard-flag">⚠️ Potentially hazardous</p>' : ''}
              </div>`;
          })
          .join('')}
      </div>
    </div>`;
}

function renderFallbackSummary(summary) {
  return `
    <div class="summary-card">
      <pre><code class="language-json">${escapeHtml(formatJson(summary))}</code></pre>
    </div>`;
}

function renderEmptyState(message) {
  return `<div class="empty-state">${escapeHtml(message)}</div>`;
}

function formatJson(value) {
  try {
    return JSON.stringify(value ?? null, null, 2);
  } catch (err) {
    return String(value);
  }
}

function escapeHtml(value) {
  return String(value || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function safeUrl(url) {
  if (!url) return '';
  try {
    const parsed = new URL(url, window.location.origin);
    return parsed.href;
  } catch (err) {
    return '';
  }
}

function setDefaultNeoRange() {
  fillRecommendedNeoRange(false);
}

function fillRecommendedNeoRange(force) {
  const startInput = document.getElementById('nasa-neo-start');
  const endInput = document.getElementById('nasa-neo-end');
  if (!startInput || !endInput) return;
  if (!force && (startInput.value || endInput.value)) {
    return;
  }
  const end = new Date();
  const start = new Date();
  start.setDate(end.getDate() - 2);
  startInput.value = start.toISOString().split('T')[0];
  endInput.value = end.toISOString().split('T')[0];
}

function renderDogSummary(summary) {
  if (!summary || typeof summary !== 'object') {
    return renderEmptyState('No dog data returned.');
  }

  const imageUrl = summary.image_url;
  const imageUrls = summary.image_urls;

  if (imageUrls && Array.isArray(imageUrls)) {
    return `
      <div class="summary-card">
        <div class="dog-grid">
          ${imageUrls.map(url => `
            <div class="dog-card">
              <img src="${escapeHtml(safeUrl(url))}" alt="Random dog" loading="lazy" />
            </div>
          `).join('')}
        </div>
      </div>`;
  }

  if (imageUrl) {
    return `
      <div class="summary-card">
        <div class="dog-card">
          <img src="${escapeHtml(safeUrl(imageUrl))}" alt="Random dog" loading="lazy" style="max-width: 100%; border-radius: 8px;" />
        </div>
      </div>`;
  }

  return renderEmptyState('No dog images found.');
}

function renderCryptoSummary(summary) {
  if (!summary || typeof summary !== 'object') {
    return renderEmptyState('No crypto data returned.');
  }

  const prices = Array.isArray(summary.prices) ? summary.prices : [];
  if (!prices.length) {
    return renderEmptyState('No price data available.');
  }

  return `
    <div class="summary-card">
      <div class="crypto-grid">
        ${prices.map(item => `
          <div class="crypto-card">
            <h4>${escapeHtml(item.coin_id).toUpperCase()}</h4>
            <p class="crypto-price">$${item.price ? item.price.toLocaleString() : 'N/A'} ${escapeHtml(item.currency)}</p>
          </div>
        `).join('')}
      </div>
    </div>`;
}

function renderMealSummary(summary) {
  if (!summary || typeof summary !== 'object') {
    return renderEmptyState('No meal data returned.');
  }

  const meals = Array.isArray(summary.meals) ? summary.meals : [];
  if (!meals.length) {
    return renderEmptyState('No meals found.');
  }

  return `
    <div class="summary-card">
      ${meals.map(meal => `
        <div class="meal-card">
          ${meal.image ? `<img src="${escapeHtml(safeUrl(meal.image))}" alt="${escapeHtml(meal.name)}" loading="lazy" style="width: 100%; border-radius: 8px; margin-bottom: 1rem;" />` : ''}
          <h4>${escapeHtml(meal.name)}</h4>
          <p><strong>Category:</strong> ${escapeHtml(meal.category || 'Unknown')}</p>
          <p><strong>Area:</strong> ${escapeHtml(meal.area || 'Unknown')}</p>
          ${meal.ingredients && meal.ingredients.length > 0 ? `
            <details style="margin-top: 0.5rem;">
              <summary style="cursor: pointer; font-weight: bold;">Ingredients (${meal.ingredients.length})</summary>
              <ul style="margin-top: 0.5rem; padding-left: 1.5rem;">
                ${meal.ingredients.map(ing => `<li>${escapeHtml(ing)}</li>`).join('')}
              </ul>
            </details>
          ` : ''}
          ${meal.instructions ? `
            <details style="margin-top: 0.5rem;">
              <summary style="cursor: pointer; font-weight: bold;">Instructions</summary>
              <p style="margin-top: 0.5rem; white-space: pre-wrap;">${escapeHtml(meal.instructions)}</p>
            </details>
          ` : ''}
          ${meal.youtube ? `<p style="margin-top: 0.5rem;"><a href="${escapeHtml(safeUrl(meal.youtube))}" target="_blank" rel="noopener noreferrer">🎥 Watch video</a></p>` : ''}
        </div>
      `).join('<hr style="margin: 1.5rem 0; border: none; border-top: 1px solid #e0e0e0;" />')}
    </div>`;
}
