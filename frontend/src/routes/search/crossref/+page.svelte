<script lang="ts">
	import { page } from '$app/state';
	import { goto } from '$app/navigation';

	// Read URL state
	const query = $derived(page.url.searchParams.get('q') || '');
	const rows = $derived(parseInt(page.url.searchParams.get('rows') || '5'));
	const filters = $derived(page.url.searchParams.get('filters') || '');

	let results: any = $state(null);
	let loading = $state(false);
	let error = $state('');

	// Form values
	let queryInput = $state(query);
	let rowsInput = $state(rows);
	let filtersInput = $state(filters);

	async function handleSubmit(e: Event) {
		e.preventDefault();
		loading = true;
		error = '';

		// Update URL with search params
		const params = new URLSearchParams();
		if (queryInput) params.set('q', queryInput);
		if (rowsInput) params.set('rows', String(rowsInput));
		if (filtersInput) params.set('filters', filtersInput);
		
		goto(`?${params.toString()}`, { replaceState: false, keepFocus: true, noScroll: true });

		try {
			const formData = new FormData();
			if (queryInput) formData.append('query', queryInput);
			if (rowsInput) formData.append('rows', String(rowsInput));
			if (filtersInput) formData.append('filters', filtersInput);

			const response = await fetch('http://localhost:5050/api/crossref', {
				method: 'POST',
				body: formData
			});

			const data = await response.json();
			
			if (data.success) {
				results = data;
			} else {
				error = data.error || 'Unknown error';
			}
		} catch (err: any) {
			error = err.message;
		} finally {
			loading = false;
		}
	}

	// Auto-search on mount if URL has params
	$effect(() => {
		if (query && !results && !loading) {
			const form = document.querySelector('form');
			if (form) {
				form.dispatchEvent(new Event('submit', { cancelable: true }));
			}
		}
	});
</script>

<div class="page-header">
	<h1>🔬 Crossref Search</h1>
	<p>Search scholarly articles, journals, and publications with DOI metadata</p>
</div>

<form class="search-form" on:submit={handleSubmit}>
	<div class="form-row">
		<div class="form-field">
			<label for="query">Search query</label>
			<input 
				id="query" 
				type="text" 
				bind:value={queryInput}
				placeholder="machine learning, quantum computing..." 
				required
			/>
		</div>
		<div class="form-field-small">
			<label for="rows">Results</label>
			<input 
				id="rows" 
				type="number" 
				bind:value={rowsInput}
				min="1" 
				max="20" 
			/>
		</div>
	</div>

	<div class="form-field">
		<label for="filters">Filters (key:value, comma-separated)</label>
		<input 
			id="filters"
			type="text"
			bind:value={filtersInput}
			placeholder="from-pub-date:2023-01-01,type:journal-article" 
		/>
	</div>

	<button type="submit" class="btn-primary" disabled={loading}>
		{loading ? '🔍 Searching...' : '🔍 Search'}
	</button>
</form>

{#if error}
	<div class="error-box">
		<strong>Error:</strong> {error}
	</div>
{/if}

{#if loading}
	<div class="loading">
		<div class="spinner"></div>
		<p>Searching Crossref...</p>
	</div>
{/if}

{#if results?.success}
	<div class="results">
		<div class="results-header">
			<h2>Results</h2>
			<span class="result-count">{results.summary?.length || 0} items</span>
		</div>

		<div class="result-cards">
			{#each results.summary || [] as item}
				<article class="result-card">
					<h3>{item.title || 'Untitled'}</h3>
					<div class="authors">{item.author_list?.join(', ') || 'Unknown authors'}</div>
					<div class="metadata">
						{item.container_title || ''} 
						{#if item.issued}
							<span class="year">({item.issued.join('-')})</span>
						{/if}
					</div>
					<div class="badges">
						{#if item.doi}
							<span class="badge badge-doi">DOI: {item.doi}</span>
						{/if}
						{#if item.url}
							<a href={item.url} target="_blank" rel="noopener noreferrer" class="badge badge-link">
								View Article →
							</a>
						{/if}
					</div>
				</article>
			{/each}
		</div>

		<details class="json-details">
			<summary>📦 Raw JSON Response</summary>
			<pre>{JSON.stringify(results.data, null, 2)}</pre>
		</details>
	</div>
{/if}

<style>
	.page-header {
		margin-bottom: 32px;
		padding-bottom: 20px;
		border-bottom: 2px solid #d0d7de;
	}

	.page-header h1 {
		font-size: 36px;
		font-weight: 700;
		margin: 0 0 8px;
		color: #1f2328;
	}

	.page-header p {
		font-size: 16px;
		color: #59636e;
		margin: 0;
	}

	.search-form {
		background: white;
		border: 1px solid #d0d7de;
		border-radius: 12px;
		padding: 24px;
		margin-bottom: 24px;
	}

	.form-row {
		display: grid;
		grid-template-columns: 1fr auto;
		gap: 12px;
		margin-bottom: 12px;
	}

	.form-field {
		display: flex;
		flex-direction: column;
		gap: 6px;
		margin-bottom: 12px;
	}

	.form-field-small {
		display: flex;
		flex-direction: column;
		gap: 6px;
		width: 120px;
	}

	label {
		font-size: 13px;
		font-weight: 600;
		color: #1f2328;
	}

	input, select {
		padding: 10px 12px;
		border: 1.5px solid #d0d7de;
		border-radius: 6px;
		font-size: 14px;
		background: white;
		color: #1f2328;
		font-family: inherit;
		transition: all 0.2s;
	}

	input:focus, select:focus {
		outline: none;
		border-color: #0969da;
		box-shadow: 0 0 0 3px rgba(9, 105, 218, 0.2);
	}

	.btn-primary {
		width: 100%;
		padding: 12px 24px;
		background: #0969da;
		color: white;
		border: none;
		border-radius: 6px;
		font-size: 14px;
		font-weight: 600;
		cursor: pointer;
		transition: all 0.2s;
	}

	.btn-primary:hover:not(:disabled) {
		background: #0860ca;
		transform: translateY(-1px);
	}

	.btn-primary:disabled {
		opacity: 0.6;
		cursor: not-allowed;
	}

	.error-box {
		background: #fff1f0;
		border: 1px solid #ffccc7;
		border-radius: 8px;
		padding: 16px;
		color: #cf222e;
		margin-bottom: 24px;
	}

	.loading {
		text-align: center;
		padding: 60px 20px;
		color: #59636e;
	}

	.spinner {
		width: 40px;
		height: 40px;
		border: 3px solid #d0d7de;
		border-top-color: #0969da;
		border-radius: 50%;
		animation: spin 0.8s linear infinite;
		margin: 0 auto 16px;
	}

	@keyframes spin {
		to { transform: rotate(360deg); }
	}

	.results {
		animation: fadeIn 0.3s;
	}

	@keyframes fadeIn {
		from { opacity: 0; transform: translateY(10px); }
		to { opacity: 1; transform: translateY(0); }
	}

	.results-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 20px;
	}

	.results-header h2 {
		font-size: 24px;
		font-weight: 600;
		margin: 0;
	}

	.result-count {
		font-size: 14px;
		color: #59636e;
		font-weight: 500;
	}

	.result-cards {
		display: grid;
		gap: 16px;
		margin-bottom: 24px;
	}

	.result-card {
		background: white;
		border: 1px solid #d0d7de;
		border-left: 4px solid #0969da;
		border-radius: 8px;
		padding: 20px;
		transition: all 0.2s;
	}

	.result-card:hover {
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
		transform: translateX(2px);
	}

	.result-card h3 {
		font-size: 18px;
		font-weight: 600;
		margin: 0 0 8px;
		color: #0969da;
		line-height: 1.4;
	}

	.authors {
		font-size: 14px;
		color: #59636e;
		margin-bottom: 4px;
	}

	.metadata {
		font-size: 13px;
		color: #59636e;
		margin-bottom: 12px;
	}

	.year {
		font-weight: 500;
	}

	.badges {
		display: flex;
		gap: 8px;
		flex-wrap: wrap;
	}

	.badge {
		display: inline-flex;
		padding: 4px 10px;
		font-size: 12px;
		border-radius: 999px;
		font-weight: 500;
		text-decoration: none;
		transition: all 0.2s;
	}

	.badge-doi {
		background: #fff1f0;
		border: 1px solid #ffccc7;
		color: #cf222e;
	}

	.badge-link {
		background: #dff6ff;
		border: 1px solid #91d5ff;
		color: #0969da;
	}

	.badge-link:hover {
		background: #91d5ff;
		color: white;
	}

	.json-details {
		background: white;
		border: 1px solid #d0d7de;
		border-radius: 8px;
		padding: 16px;
	}

	.json-details summary {
		cursor: pointer;
		font-weight: 600;
		color: #1f2328;
		user-select: none;
	}

	.json-details pre {
		margin-top: 12px;
		padding: 16px;
		background: #0f172a;
		border-radius: 6px;
		overflow: auto;
		max-height: 500px;
		font-size: 12px;
		color: #e2e8f0;
		line-height: 1.5;
	}

	@media (max-width: 768px) {
		.form-row {
			grid-template-columns: 1fr;
		}
		.form-field-small {
			width: 100%;
		}
	}
</style>

