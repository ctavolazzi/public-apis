<script lang="ts">
	import { page } from '$app/state';
	import { goto } from '$app/navigation';

	const searchQuery = $derived(page.url.searchParams.get('q') || '');
	const maxResults = $derived(parseInt(page.url.searchParams.get('max') || '5'));

	let results: any = $state(null);
	let loading = $state(false);
	let error = $state('');

	let queryInput = $state(searchQuery);
	let maxInput = $state(maxResults);

	async function handleSubmit(e: Event) {
		e.preventDefault();
		loading = true;
		error = '';

		const params = new URLSearchParams();
		if (queryInput) params.set('q', queryInput);
		if (maxInput) params.set('max', String(maxInput));
		
		goto(`?${params.toString()}`, { replaceState: false, keepFocus: true, noScroll: true });

		try {
			const formData = new FormData();
			formData.append('search_query', queryInput);
			formData.append('max_results', String(maxInput));

			const response = await fetch('http://localhost:5050/api/arxiv', {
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

	$effect(() => {
		if (searchQuery && !results && !loading) {
			const form = document.querySelector('form');
			if (form) {
				form.dispatchEvent(new Event('submit', { cancelable: true }));
			}
		}
	});
</script>

<div class="page-header">
	<h1>📄 arXiv Preprints</h1>
	<p>Search preprint papers in physics, mathematics, computer science, and more</p>
</div>

<form class="search-form" on:submit={handleSubmit}>
	<div class="form-row">
		<div class="form-field">
			<label for="query">Search query</label>
			<input 
				id="query" 
				type="text" 
				bind:value={queryInput}
				placeholder="all:electron, ti:quantum, au:einstein" 
				required
			/>
			<small>Use prefixes: ti: (title), au: (author), abs: (abstract), all: (all fields)</small>
		</div>
		<div class="form-field-small">
			<label for="max">Max results</label>
			<input 
				id="max" 
				type="number" 
				bind:value={maxInput}
				min="1" 
				max="50" 
			/>
		</div>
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
		<p>Searching arXiv...</p>
	</div>
{/if}

{#if results?.success}
	<div class="results">
		<div class="results-header">
			<h2>Results</h2>
			<span class="result-count">{results.summary?.length || 0} papers</span>
		</div>

		<div class="result-cards">
			{#each results.summary || [] as entry}
				<article class="result-card">
					<h3>{entry.title || 'Untitled'}</h3>
					<div class="authors">{entry.authors?.join(', ') || 'Unknown'}</div>
					<div class="metadata">
						Published: {entry.published || 'Unknown'}
						{#if entry.updated && entry.updated !== entry.published}
							· Updated: {entry.updated}
						{/if}
					</div>
					{#if entry.summary}
						<p class="abstract">{entry.summary}</p>
					{/if}
					<div class="badges">
						{#each entry.categories || [] as cat}
							<span class="badge badge-category">{cat}</span>
						{/each}
						{#if entry.pdf_url}
							<a href={entry.pdf_url} target="_blank" rel="noopener noreferrer" class="badge badge-pdf">
								📄 PDF
							</a>
						{/if}
						{#if entry.entry_url}
							<a href={entry.entry_url} target="_blank" rel="noopener noreferrer" class="badge badge-link">
								View on arXiv →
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
	}

	.form-field small {
		font-size: 12px;
		color: #59636e;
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

	input {
		padding: 10px 12px;
		border: 1.5px solid #d0d7de;
		border-radius: 6px;
		font-size: 14px;
		background: white;
		color: #1f2328;
		font-family: inherit;
		transition: all 0.2s;
	}

	input:focus {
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
		border-left: 4px solid #ff6b35;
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
		color: #ff6b35;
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

	.abstract {
		font-size: 14px;
		line-height: 1.6;
		color: #1f2328;
		margin: 12px 0;
		padding: 12px;
		background: #f6f8fa;
		border-radius: 6px;
		border-left: 3px solid #ff6b35;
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

	.badge-category {
		background: #dff6ff;
		border: 1px solid #91d5ff;
		color: #0969da;
	}

	.badge-pdf {
		background: #fff1f0;
		border: 1px solid #ffccc7;
		color: #cf222e;
	}

	.badge-link {
		background: #fff4e6;
		border: 1px solid #ffd591;
		color: #ff6b35;
	}

	.badge-link:hover, .badge-pdf:hover {
		transform: translateY(-1px);
		box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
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

