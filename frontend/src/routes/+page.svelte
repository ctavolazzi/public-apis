<script lang="ts">
	import { onMount } from 'svelte';
	import Icon from '@iconify/svelte';
	import { annotate } from 'rough-notation';
	import type { RoughAnnotation, RoughAnnotationConfig } from 'rough-notation';

	const adapterConfig = {
		crossref: {
			label: 'Crossref Search',
			description: 'Bibliographic metadata with normalized author and DOI fields.',
			icon: 'mdi:database-search',
			accent: '#2d6cdf'
		},
		arxiv: {
			label: 'arXiv Preprints',
			description: 'Atom feed access to physics, CS, and math research.',
			icon: 'mdi:file-document-multiple-outline',
			accent: '#b45309'
		},
		'nasa-apod': {
			label: 'NASA APOD',
			description: 'Astronomy Picture of the Day media summaries.',
			icon: 'mdi:camera-star',
			accent: '#7c3aed'
		},
		'nasa-neo': {
			label: 'Near Earth Objects',
			description: 'Notable approaches with hazard indicators.',
			icon: 'mdi:orbit',
			accent: '#059669'
		}
	} as const;

	type AdapterKey = keyof typeof adapterConfig;

	type SectionEntry = {
		id: number;
		adapter: AdapterKey;
		summary: any;
		rawData: any;
		timestamp: string;
		collapsed: boolean;
	};

	type ToastState = { show: boolean; message: string; type: 'success' | 'error' };

const adapterEndpoints: Record<AdapterKey, string> = {
	crossref: '/api/crossref',
	arxiv: '/api/arxiv',
	'nasa-apod': '/api/nasa/apod',
	'nasa-neo': '/api/nasa/neo'
};

const STORAGE_KEYS = {
	sections: 'wiki_sections',
	recent: 'wiki_recent',
	neoRange: 'wiki_neo_range'
} as const;

	let sections: SectionEntry[] = [];
	let sectionCounter = 0;
	let activeAdapter: AdapterKey | '' = '';
	let recentQueries: { adapter: AdapterKey; time: number }[] = [];
	let darkMode = false;
	let mobileMenuOpen = false;
	let loading = false;
	let toast: ToastState = { show: false, message: '', type: 'success' };
	let neoStart = '';
	let neoEnd = '';

	function showQueryForm(adapter: AdapterKey) {
		activeAdapter = adapter;
		if (typeof window !== 'undefined' && window.innerWidth < 768) {
			mobileMenuOpen = false;
		}
	}

	function toggleDarkMode() {
		darkMode = !darkMode;
		if (typeof document !== 'undefined') {
			document.documentElement.classList.toggle('dark', darkMode);
		}
		if (typeof localStorage !== 'undefined') {
			localStorage.setItem('darkMode', darkMode ? 'true' : 'false');
		}
	}

function showToast(message: string, type: 'success' | 'error' = 'success') {
	toast = { show: true, message, type };
	setTimeout(() => {
		toast = { show: false, message: '', type };
	}, 3000);
}

function persistSections() {
	if (typeof localStorage === 'undefined') return;
	try {
		localStorage.setItem(STORAGE_KEYS.sections, JSON.stringify(sections));
	} catch (err) {
		console.warn('Unable to persist sections', err);
	}
}

function persistRecent() {
	if (typeof localStorage === 'undefined') return;
	try {
		localStorage.setItem(STORAGE_KEYS.recent, JSON.stringify(recentQueries));
	} catch (err) {
		console.warn('Unable to persist recents', err);
	}
}

function persistNeoRange() {
	if (typeof localStorage === 'undefined') return;
	try {
		localStorage.setItem(
			STORAGE_KEYS.neoRange,
			JSON.stringify({ start: neoStart, end: neoEnd })
		);
	} catch (err) {
		console.warn('Unable to persist neo range', err);
	}
}

type WireframeOptions = Partial<RoughAnnotationConfig>;

function wireframe(node: HTMLElement, options: WireframeOptions = {}) {
	let annotation: RoughAnnotation | null = null;
	const observer = new ResizeObserver(() => {
		requestAnimationFrame(draw);
	});

	const resolvedColor = () => {
		const computed = getComputedStyle(node).getPropertyValue('--wireframe-accent').trim();
		return options.color ?? (computed || '#94a3b8');
	};

	const draw = () => {
		annotation?.remove();
		annotation = annotate(node, {
			type: 'box',
			padding: 12,
			strokeWidth: 1.5,
			roughness: 1.8,
			animationDuration: 600,
			color: resolvedColor(),
			...options
		});
		annotation.show();
	};

	draw();
	observer.observe(node);

	return {
		update(newOptions: WireframeOptions) {
			options = newOptions;
			draw();
		},
		destroy() {
			observer.disconnect();
			annotation?.remove();
		}
	};
}

function setRecommendedNeoRange(force = false) {
	const end = new Date();
	const start = new Date();
	start.setDate(end.getDate() - 2);
	const startStr = start.toISOString().split('T')[0];
	const endStr = end.toISOString().split('T')[0];
	if (!neoStart || force) neoStart = startStr;
	if (!neoEnd || force) neoEnd = endStr;
	persistNeoRange();
}

	async function handleSubmit(adapter: AdapterKey, formData: Record<string, any>) {
		loading = true;
		const endpoint = adapterEndpoints[adapter];

		try {
			const form = new FormData();
			Object.entries(formData).forEach(([key, value]) => {
				if (value !== undefined && value !== null && value !== '') {
					form.append(key, String(value));
				}
			});

			const response = await fetch(endpoint, {
				method: 'POST',
				body: form
			});

			const data = await response.json();

			if (data.success) {
				addSection(adapter, data.summary, data.data);
				updateRecentQueries(adapter);
				activeAdapter = '';
				showToast(`Added ${adapterConfig[adapter].label}`, 'success');
			} else {
				showToast(data.error || 'Unknown error', 'error');
			}
		} catch (error) {
			console.error(error);
			showToast((error as Error).message, 'error');
		} finally {
			loading = false;
		}
	}

function addSection(adapter: AdapterKey, summary: any, rawData: any) {
	sectionCounter += 1;
	sections = [
			...sections,
			{
				id: sectionCounter,
				adapter,
				summary,
				rawData,
				timestamp: new Date().toLocaleString(),
				collapsed: false
		}
	];
	persistSections();
}

function updateRecentQueries(adapter: AdapterKey) {
	recentQueries = [{ adapter, time: Date.now() }, ...recentQueries].slice(0, 5);
	persistRecent();
}

function toggleSection(id: number) {
	sections = sections.map((section) =>
		section.id === id ? { ...section, collapsed: !section.collapsed } : section
	);
	persistSections();
}

function removeSection(id: number) {
	if (confirm('Remove this entry?')) {
		sections = sections.filter((section) => section.id !== id);
		persistSections();
	}
}

onMount(() => {
	if (typeof localStorage !== 'undefined') {
		darkMode = localStorage.getItem('darkMode') === 'true';
		const savedSections = localStorage.getItem(STORAGE_KEYS.sections);
		const savedRecents = localStorage.getItem(STORAGE_KEYS.recent);
		const savedRange = localStorage.getItem(STORAGE_KEYS.neoRange);
		try {
			if (savedSections) {
				const parsed = JSON.parse(savedSections);
				if (Array.isArray(parsed)) {
					sections = parsed;
					sectionCounter = parsed.reduce((max, s) => Math.max(max, s.id ?? 0), sectionCounter);
				}
			}
			if (savedRecents) {
				const parsedRecent = JSON.parse(savedRecents);
				if (Array.isArray(parsedRecent)) {
					recentQueries = parsedRecent;
				}
			}
			if (savedRange) {
				const { start, end } = JSON.parse(savedRange);
				if (start) neoStart = start;
				if (end) neoEnd = end;
			}
		} catch (err) {
			console.warn('Failed to restore saved state', err);
		}
	}
	if (darkMode && typeof document !== 'undefined') {
		document.documentElement.classList.add('dark');
	}
	if (!neoStart || !neoEnd) {
		setRecommendedNeoRange(true);
	}
});
</script>

<svelte:head>
	<title>Scholarly API Research Portal</title>
	<link rel="preconnect" href="https://fonts.googleapis.com" />
	<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
	<link
		href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Libre+Baskerville:wght@400;700&display=swap"
		rel="stylesheet"
	/>
</svelte:head>

<div class="wiki-shell" class:dark={darkMode}>
	<header class="mobile-header">
		<button class="hamburger" on:click={() => (mobileMenuOpen = !mobileMenuOpen)} aria-label="Toggle navigation">
			<span></span>
			<span></span>
			<span></span>
		</button>
		<div class="mobile-title">
			<Icon icon="mdi:book-open-page-variant" width="20" height="20" />
			<h1>API Wiki</h1>
		</div>
		<button class="dark-mode-toggle" on:click={toggleDarkMode} title="Toggle dark mode">
			<Icon icon={darkMode ? 'mdi:weather-sunny' : 'mdi:weather-night'} width="20" height="20" />
		</button>
	</header>

	<aside class="wiki-sidebar" class:mobile-open={mobileMenuOpen}>
		<div class="sidebar-header">
			<h1>📚 API Wiki</h1>
			<p>Scholarly research portal</p>
			<button class="dark-mode-toggle desktop-only" on:click={toggleDarkMode} title="Toggle dark mode">
				<Icon icon={darkMode ? 'mdi:weather-sunny' : 'mdi:weather-night'} width="20" height="20" />
			</button>
		</div>

		<nav class="sidebar-section">
			<h2>Query tools</h2>
			{#each Object.entries(adapterConfig) as [key, meta]}
				<button
					class="nav-link"
					class:active={activeAdapter === key}
					on:click={() => showQueryForm(key as AdapterKey)}
					style={`--nav-accent:${meta.accent}`}
				>
					<Icon icon={meta.icon} width="18" height="18" />
					{meta.label}
				</button>
			{/each}
		</nav>

		<section class="sidebar-section">
			<h2>Recent queries</h2>
			{#if recentQueries.length === 0}
				<p class="recent-empty">No queries yet</p>
			{:else}
				{#each recentQueries as entry}
					<div class="recent-item">
						<Icon icon={adapterConfig[entry.adapter].icon} width="16" height="16" />
						<div>
							<strong>{adapterConfig[entry.adapter].label}</strong>
							<span>{new Date(entry.time).toLocaleTimeString()}</span>
						</div>
					</div>
				{/each}
			{/if}
		</section>
	</aside>

	<main class="wiki-main">
		<section class="wiki-hero">
			<h2>Home › API Wiki</h2>
			<h1>Scholarly API Research Portal</h1>
			<p>
				Queue adapters from the sidebar, execute live API calls, and watch the results accumulate as wiki blocks with
				summary cards and raw JSON.
			</p>
		</section>

		{#each Object.entries(adapterConfig) as [adapter, meta]}
			<section class="wiki-tool" id={`${adapter}-tool`} use:wireframe={{ padding: 24 }}>
				<header class="tool-header" style={`--tool-accent:${meta.accent}`}>
					<div>
						<h3>{meta.label}</h3>
						<p>{meta.description}</p>
					</div>
					<Icon icon={meta.icon} width="28" height="28" />
				</header>

				{#if adapter === 'crossref'}
					<form
						class="tool-form"
						on:submit|preventDefault={(e) => {
							const data = Object.fromEntries(new FormData(e.currentTarget));
							handleSubmit('crossref', data);
							e.currentTarget.reset();
						}}
					>
						<div class="form-grid">
							<label>
								<span>Query</span>
								<input name="query" placeholder="machine learning" autocomplete="on" spellcheck="false" />
							</label>
							<label>
								<span>Results</span>
								<input type="number" name="rows" value="5" min="1" max="100" />
							</label>
						</div>
						<label>
							<span>Filters (key:value comma separated)</span>
							<input
								name="filters"
								placeholder="from-pub-date:2023-01-01,type:journal-article"
								autocomplete="off"
								spellcheck="false"
							/>
						</label>
						<label>
							<span>Select fields</span>
							<input name="select" placeholder="title,author,container-title" autocomplete="off" />
						</label>
						<label>
							<span>Mailto (optional)</span>
							<input name="mailto" type="email" placeholder="you@example.com" autocomplete="email" />
						</label>
						<div class="form-actions">
							<button type="submit" class="btn primary">Add search</button>
							<button type="button" class="btn ghost" on:click={() => (activeAdapter = '')}>Cancel</button>
						</div>
					</form>
				{:else if adapter === 'arxiv'}
					<form
						class="tool-form"
						on:submit|preventDefault={(e) => {
							const data = Object.fromEntries(new FormData(e.currentTarget));
							handleSubmit('arxiv', data);
						}}
					>
						<label>
							<span>Search query *</span>
							<input name="search_query" value="cat:cs.AI" required autocomplete="on" spellcheck="false" />
						</label>
						<div class="form-grid">
							<label>
								<span>Start</span>
								<input type="number" name="start" min="0" value="0" />
							</label>
							<label>
								<span>Max results</span>
								<input type="number" name="max_results" min="1" max="50" value="5" />
							</label>
						</div>
						<div class="form-grid">
							<label>
								<span>Sort by</span>
								<select name="sort_by">
									<option value="submittedDate">Submitted date</option>
									<option value="lastUpdatedDate">Last updated date</option>
								</select>
							</label>
							<label>
								<span>Sort order</span>
								<select name="sort_order">
									<option value="descending">Descending</option>
									<option value="ascending">Ascending</option>
								</select>
							</label>
						</div>
						<div class="form-actions">
							<button type="submit" class="btn primary">Add search</button>
						</div>
					</form>
				{:else if adapter === 'nasa-apod'}
					<form
						class="tool-form"
						on:submit|preventDefault={(e) => {
							const data = Object.fromEntries(new FormData(e.currentTarget));
							handleSubmit('nasa-apod', data);
						}}
					>
						<label>
							<span>Date (optional)</span>
							<input type="date" name="date" autocomplete="off" />
						</label>
						<label>
							<span>Image quality</span>
							<select name="hd">
								<option value="">Standard</option>
								<option value="on">Request HD</option>
							</select>
						</label>
						<label>
							<span>API key (optional)</span>
							<input name="api_key" placeholder="defaults to DEMO_KEY" autocomplete="off" />
						</label>
						<div class="form-actions">
							<button type="submit" class="btn primary">Add APOD</button>
						</div>
					</form>
				{:else}
					<form
						class="tool-form"
						on:submit|preventDefault={(e) => {
							const data = Object.fromEntries(new FormData(e.currentTarget));
							handleSubmit('nasa-neo', data);
						}}
					>
						<div class="form-grid">
							<label>
								<span>Start date</span>
								<input type="date" name="start_date" bind:value={neoStart} />
							</label>
							<label>
								<span>End date</span>
								<input type="date" name="end_date" bind:value={neoEnd} />
							</label>
						</div>
						<button type="button" class="btn ghost" on:click={() => setRecommendedNeoRange(true)}>
							Use recommended window
						</button>
						<label>
							<span>API key (optional)</span>
							<input name="api_key" placeholder="defaults to DEMO_KEY" autocomplete="off" />
						</label>
						<div class="form-actions">
							<button type="submit" class="btn primary">Add feed</button>
						</div>
					</form>
				{/if}
			</section>
		{/each}

		<section class="wiki-results">
			{#if sections.length === 0}
				<div class="empty-state">
					<h2>Start exploring</h2>
					<p>Select an adapter, run a query, and your results will appear here as wiki entries.</p>
				</div>
			{/if}

			{#each sections as section (section.id)}
				<article
					class="result-section"
					style={`--section-accent:${adapterConfig[section.adapter].accent}`}
					use:wireframe={{ padding: 18, roughness: 1.4 }}
				>
					<header class="result-header" on:click={() => toggleSection(section.id)}>
						<div>
							<h3>
								<Icon icon={adapterConfig[section.adapter].icon} width="20" height="20" />
								{adapterConfig[section.adapter].label} #{section.id}
							</h3>
							<span>{section.timestamp}</span>
						</div>
						<div class="result-controls">
							<button class="btn ghost" on:click|stopPropagation={() => removeSection(section.id)}>
								Remove
							</button>
							<button class="btn icon" on:click|stopPropagation={() => toggleSection(section.id)}>
								<Icon icon={section.collapsed ? 'mdi:chevron-right' : 'mdi:chevron-down'} width="18" height="18" />
							</button>
						</div>
					</header>

					{#if !section.collapsed}
						<div class="result-body">
							<div class="result-cards">
								{#if section.adapter === 'crossref'}
									{#each section.summary as item}
										<div class="result-card" use:wireframe={{ padding: 12, strokeWidth: 1.2 }}>
											<h4>{item.title || 'Untitled'}</h4>
											<div class="metadata">{item.author_list?.join(', ') || 'Unknown authors'}</div>
											<div class="metadata">
												{item.container_title || ''} {item.issued ? `(${item.issued.join('-')})` : ''}
											</div>
											<div class="badges">
												{#if item.doi}
													<span class="badge badge-doi">DOI: {item.doi}</span>
												{/if}
												{#if item.url}
													<a href={item.url} target="_blank" class="badge">View →</a>
												{/if}
											</div>
										</div>
									{/each}
								{:else if section.adapter === 'arxiv'}
									{#each section.summary as entry}
										<div class="result-card" use:wireframe={{ padding: 12, strokeWidth: 1.2 }}>
											<h4>{entry.title || 'Untitled'}</h4>
											<div class="metadata">{entry.authors?.join(', ') || 'Unknown authors'}</div>
											<div class="metadata">{entry.published || ''}</div>
											<div class="badges">
												{#each entry.categories || [] as cat}
													<span class="badge badge-category">{cat}</span>
												{/each}
												{#if entry.pdf_url}
													<a href={entry.pdf_url} target="_blank" class="badge">PDF →</a>
												{/if}
											</div>
										</div>
									{/each}
								{:else if section.adapter === 'nasa-apod'}
									<div class="apod-media" use:wireframe={{ padding: 12, roughness: 1.2 }}>
										{#if section.summary?.media_type === 'image'}
											<img src={section.summary.url} alt={section.summary.title} />
										{:else if section.summary?.url}
											<div class="video-link">
												<a href={section.summary.url} target="_blank">View media →</a>
											</div>
										{/if}
										<div class="apod-caption">
											<strong>{section.summary.title}</strong> · {section.summary.date}<br />
											{section.summary.explanation}
										</div>
									</div>
								{:else}
									<p><strong>Total objects:</strong> {section.summary.element_count || 0}</p>
									{#each section.summary.notable_objects || [] as neo}
										<div class="result-card" class:hazardous={neo.hazardous} use:wireframe={{ padding: 10, strokeWidth: 1.1 }}>
											<h4>{neo.name || neo.id}</h4>
											<div class="metadata">Approach: {neo.approach_date || 'Unknown'}</div>
											<div class="metadata">Diameter: ~{Math.round(neo.estimated_diameter_meters || 0)} m</div>
											{#if neo.hazardous}
												<div class="badges">
													<span class="badge badge-danger">⚠️ Potentially Hazardous</span>
												</div>
											{/if}
										</div>
									{/each}
								{/if}
							</div>

							<details class="json-panel">
								<summary>
									<Icon icon="mdi:code-json" width="18" height="18" /> View normalized summary JSON
								</summary>
								<pre><code>{JSON.stringify(section.summary, null, 2)}</code></pre>
							</details>

							<details class="json-panel">
								<summary>
									<Icon icon="mdi:package-variant" width="18" height="18" /> View raw API response
								</summary>
								<pre><code>{JSON.stringify(section.rawData, null, 2)}</code></pre>
							</details>
						</div>
					{/if}
				</article>
			{/each}
		</section>
	</main>
</div>

{#if toast.show}
	<div class="toast" class:error={toast.type === 'error'} class:success={toast.type === 'success'}>
		<Icon icon={toast.type === 'error' ? 'mdi:alert-circle' : 'mdi:check-circle'} width="20" height="20" />
		<span>{toast.message}</span>
	</div>
{/if}

{#if loading}
	<div class="loading-overlay">
		<div class="spinner">
			<Icon icon="mdi:loading" width="42" height="42" />
		</div>
	</div>
{/if}

<style>
	:root {
		--wiki-bg: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
		--wiki-bg-solid: #f7f9fc;
		--wiki-sidebar: rgba(255, 255, 255, 0.95);
		--wiki-border: rgba(99, 102, 241, 0.1);
		--wiki-card: rgba(255, 255, 255, 0.9);
		--wiki-link: #6366f1;
		--wiki-text: #1e293b;
		--wiki-muted: #64748b;
		--wiki-accent: #6366f1;
		--wireframe-accent: #94a3b8;
		--shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
		--shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
		--shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
		--shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
	}

	.dark {
		--wiki-bg: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
		--wiki-bg-solid: #0f172a;
		--wiki-sidebar: rgba(15, 23, 42, 0.95);
		--wiki-border: rgba(148, 163, 184, 0.1);
		--wiki-card: rgba(30, 41, 59, 0.8);
		--wiki-link: #818cf8;
		--wiki-text: #f1f5f9;
		--wiki-muted: #94a3b8;
		--wiki-accent: #818cf8;
		--wireframe-accent: #cbd5f5;
	}

	:global(body) {
		margin: 0;
		font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
		background: var(--wiki-bg);
		color: var(--wiki-text);
		-webkit-font-smoothing: antialiased;
	}

	.wiki-shell {
		display: grid;
		grid-template-columns: 280px 1fr;
		min-height: 100vh;
		gap: 0;
		position: relative;
	}

	.wiki-shell::before {
		content: '';
		position: fixed;
		inset: 0;
		background: var(--wiki-bg);
		z-index: -1;
	}

	.mobile-header {
		display: none;
	}

	@media (max-width: 768px) {
		.wiki-shell {
			grid-template-columns: 1fr;
		}
		.mobile-header {
			display: flex;
			justify-content: space-between;
			align-items: center;
			padding: 1rem;
			background: var(--wiki-sidebar);
			border-bottom: 1px solid var(--wiki-border);
		}
		.wiki-sidebar {
			display: none;
		}
		.wiki-sidebar.mobile-open {
			display: block;
			position: fixed;
			top: 60px;
			left: 0;
			right: 0;
			bottom: 0;
			z-index: 1000;
			overflow-y: auto;
		}
	}

	.wiki-sidebar {
		background: var(--wiki-sidebar);
		backdrop-filter: blur(20px);
		border-right: 1px solid var(--wiki-border);
		padding: 2rem 1.5rem;
		overflow-y: auto;
		position: sticky;
		top: 0;
		height: 100vh;
		box-shadow: var(--shadow-lg);
	}

	.sidebar-header h1 {
		font-size: 1.625rem;
		margin: 0 0 0.75rem 0;
		font-weight: 700;
		background: linear-gradient(135deg, var(--wiki-accent) 0%, #a855f7 100%);
		-webkit-background-clip: text;
		-webkit-text-fill-color: transparent;
		background-clip: text;
	}

	.sidebar-header p {
		color: var(--wiki-muted);
		margin: 0 0 2rem 0;
		font-size: 0.9375rem;
		line-height: 1.5;
	}

	.sidebar-section {
		margin-bottom: 2rem;
	}

	.sidebar-section h2 {
		font-size: 0.875rem;
		text-transform: uppercase;
		letter-spacing: 0.05em;
		color: var(--wiki-muted);
		margin: 0 0 0.75rem 0;
	}

	.nav-link {
		display: flex;
		align-items: center;
		gap: 0.875rem;
		width: 100%;
		padding: 0.875rem 1rem;
		margin-bottom: 0.5rem;
		background: transparent;
		border: 1px solid transparent;
		border-radius: 10px;
		text-align: left;
		cursor: pointer;
		transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
		color: var(--wiki-text);
		font-weight: 500;
		position: relative;
		overflow: hidden;
	}

	.nav-link::before {
		content: '';
		position: absolute;
		inset: 0;
		background: linear-gradient(135deg, var(--nav-accent, var(--wiki-accent)), transparent);
		opacity: 0;
		transition: opacity 0.3s;
	}

	.nav-link:hover {
		background: var(--wiki-card);
		border-color: rgba(99, 102, 241, 0.2);
		transform: translateX(4px);
		box-shadow: var(--shadow-md);
	}

	.nav-link:hover::before {
		opacity: 0.05;
	}

	.nav-link.active {
		background: var(--wiki-card);
		border-color: var(--nav-accent);
		font-weight: 600;
		box-shadow: var(--shadow-md);
		transform: translateX(4px);
	}

	.nav-link.active::before {
		opacity: 0.1;
	}

	.wiki-main {
		padding: 3rem;
		overflow-y: auto;
		background: var(--wiki-bg-solid);
		max-width: 1400px;
		margin: 0 auto;
	}

	.wiki-hero {
		margin-bottom: 4rem;
		padding: 2.5rem;
		background: var(--wiki-card);
		backdrop-filter: blur(20px);
		border-radius: 20px;
		border: 1px solid var(--wiki-border);
		box-shadow: var(--shadow-xl);
	}

	.wiki-hero h2 {
		font-size: 0.875rem;
		text-transform: uppercase;
		letter-spacing: 0.1em;
		color: var(--wiki-accent);
		margin: 0 0 0.5rem 0;
		font-weight: 600;
	}

	.wiki-hero h1 {
		font-size: 2.5rem;
		margin: 0.5rem 0 1.25rem 0;
		font-weight: 800;
		line-height: 1.2;
		background: linear-gradient(135deg, var(--wiki-text) 0%, var(--wiki-muted) 100%);
		-webkit-background-clip: text;
		-webkit-text-fill-color: transparent;
		background-clip: text;
	}

	.wiki-hero p {
		font-size: 1.125rem;
		line-height: 1.7;
		color: var(--wiki-muted);
		max-width: 700px;
	}

	.wiki-tool {
		background: var(--wiki-card);
		backdrop-filter: blur(20px);
		border: 1px solid var(--wiki-border);
		border-radius: 16px;
		padding: 2rem;
		margin-bottom: 2rem;
		box-shadow: var(--shadow-lg);
		transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
	}

	.wiki-tool:hover {
		box-shadow: var(--shadow-xl);
		transform: translateY(-2px);
	}

	.tool-header {
		display: flex;
		justify-content: space-between;
		align-items: start;
		margin-bottom: 2rem;
		padding-bottom: 1.5rem;
		border-bottom: 3px solid var(--tool-accent);
		position: relative;
	}

	.tool-header::after {
		content: '';
		position: absolute;
		bottom: -3px;
		left: 0;
		width: 60px;
		height: 3px;
		background: linear-gradient(90deg, var(--tool-accent), transparent);
		border-radius: 3px;
	}

	.tool-header h3 {
		margin: 0 0 0.5rem 0;
		font-size: 1.5rem;
		font-weight: 700;
	}

	.tool-header p {
		color: var(--wiki-muted);
		font-size: 0.9375rem;
		margin: 0;
	}

	.tool-form {
		display: flex;
		flex-direction: column;
		gap: 1rem;
	}

	.form-grid {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
		gap: 1rem;
	}

	label {
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
	}

	label span {
		font-weight: 500;
		font-size: 0.875rem;
	}

	input,
	select {
		padding: 0.875rem 1rem;
		border: 2px solid var(--wiki-border);
		border-radius: 10px;
		background: var(--wiki-bg-solid);
		color: var(--wiki-text);
		font-size: 0.9375rem;
		transition: all 0.3s;
	}

	input:focus,
	select:focus {
		outline: none;
		border-color: var(--wiki-accent);
		box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
	}

	input:hover,
	select:hover {
		border-color: rgba(99, 102, 241, 0.3);
	}

	.form-actions {
		display: flex;
		gap: 0.75rem;
		margin-top: 0.5rem;
	}

	.btn {
		padding: 0.875rem 1.75rem;
		border: none;
		border-radius: 10px;
		cursor: pointer;
		font-weight: 600;
		font-size: 0.9375rem;
		transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
		position: relative;
		overflow: hidden;
	}

	.btn::before {
		content: '';
		position: absolute;
		inset: 0;
		background: linear-gradient(135deg, rgba(255,255,255,0.2), transparent);
		opacity: 0;
		transition: opacity 0.3s;
	}

	.btn:hover::before {
		opacity: 1;
	}

	.btn.primary {
		background: linear-gradient(135deg, var(--wiki-accent) 0%, #a855f7 100%);
		color: white;
		box-shadow: var(--shadow-md);
	}

	.btn.primary:hover {
		transform: translateY(-2px);
		box-shadow: var(--shadow-lg);
	}

	.btn.primary:active {
		transform: translateY(0);
	}

	.btn.ghost {
		background: transparent;
		border: 2px solid var(--wiki-border);
		color: var(--wiki-text);
	}

	.btn.ghost:hover {
		background: var(--wiki-card);
		border-color: var(--wiki-accent);
	}

	.wiki-results {
		margin-top: 3rem;
	}

	.result-section {
		background: var(--wiki-card);
		backdrop-filter: blur(20px);
		border: 1px solid var(--wiki-border);
		border-left: 4px solid var(--section-accent);
		border-radius: 16px;
		margin-bottom: 2rem;
		overflow: hidden;
		box-shadow: var(--shadow-lg);
		transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
	}

	.result-section:hover {
		box-shadow: var(--shadow-xl);
		transform: translateY(-2px);
	}

	.result-header {
		padding: 1.5rem 2rem;
		cursor: pointer;
		user-select: none;
		display: flex;
		justify-content: space-between;
		align-items: center;
		transition: background 0.2s;
	}

	.result-header:hover {
		background: rgba(99, 102, 241, 0.03);
	}

	.result-header h3 {
		display: flex;
		align-items: center;
		gap: 0.875rem;
		margin: 0;
		font-size: 1.25rem;
		font-weight: 700;
	}

	.result-content {
		padding: 0 1.5rem 1.5rem 1.5rem;
	}

	.empty-state {
		text-align: center;
		padding: 6rem 2rem;
		color: var(--wiki-muted);
		background: var(--wiki-card);
		backdrop-filter: blur(20px);
		border-radius: 20px;
		border: 2px dashed var(--wiki-border);
	}

	.empty-state h2 {
		font-size: 1.5rem;
		margin: 0 0 0.75rem 0;
		color: var(--wiki-text);
	}

	.empty-state p {
		font-size: 1.0625rem;
	}

	.toast {
		position: fixed;
		bottom: 2rem;
		right: 2rem;
		background: var(--wiki-card);
		backdrop-filter: blur(20px);
		border: 1px solid var(--wiki-border);
		border-radius: 12px;
		padding: 1.125rem 1.75rem;
		display: flex;
		align-items: center;
		gap: 0.875rem;
		box-shadow: var(--shadow-xl);
		z-index: 1000;
		animation: slideIn 0.3s cubic-bezier(0.4, 0, 0.2, 1);
		font-weight: 500;
	}

	@keyframes slideIn {
		from {
			transform: translateX(400px);
			opacity: 0;
		}
		to {
			transform: translateX(0);
			opacity: 1;
		}
	}

	.toast.success {
		border-left: 4px solid #10b981;
	}

	.toast.error {
		border-left: 4px solid #ef4444;
	}

	.loading-overlay {
		position: fixed;
		inset: 0;
		background: rgba(0, 0, 0, 0.6);
		backdrop-filter: blur(8px);
		display: flex;
		align-items: center;
		justify-content: center;
		z-index: 2000;
		animation: fadeIn 0.2s;
	}

	@keyframes fadeIn {
		from { opacity: 0; }
		to { opacity: 1; }
	}

	.spinner {
		animation: spin 1s linear infinite;
		filter: drop-shadow(0 4px 12px rgba(99, 102, 241, 0.4));
		color: var(--wiki-accent);
	}

	@keyframes spin {
		to {
			transform: rotate(360deg);
		}
	}

	.dark-mode-toggle {
		background: var(--wiki-card);
		border: 2px solid var(--wiki-border);
		border-radius: 10px;
		padding: 0.625rem;
		cursor: pointer;
		color: var(--wiki-text);
		display: flex;
		align-items: center;
		justify-content: center;
		transition: all 0.3s;
		box-shadow: var(--shadow-sm);
	}

	.dark-mode-toggle:hover {
		background: var(--wiki-accent);
		color: white;
		border-color: var(--wiki-accent);
		transform: rotate(15deg) scale(1.1);
		box-shadow: var(--shadow-md);
	}

	.hamburger {
		background: transparent;
		border: none;
		cursor: pointer;
		display: flex;
		flex-direction: column;
		gap: 4px;
		padding: 0.5rem;
	}

	.hamburger span {
		width: 24px;
		height: 2px;
		background: var(--wiki-text);
		border-radius: 2px;
	}

	.recent-empty {
		color: var(--wiki-muted);
		font-size: 0.875rem;
	}

	.recent-item {
		display: flex;
		align-items: center;
		gap: 0.5rem;
		padding: 0.5rem;
		font-size: 0.875rem;
		color: var(--wiki-muted);
		margin-bottom: 0.25rem;
	}

	.desktop-only {
		display: block;
	}

	@media (max-width: 768px) {
		.desktop-only {
			display: none;
		}
	}

	.mobile-title {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}

	.mobile-title h1 {
		font-size: 1.25rem;
		margin: 0;
	}
</style>
