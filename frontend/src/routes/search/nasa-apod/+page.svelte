<script lang="ts">
	import { page } from '$app/state';
	import { goto } from '$app/navigation';

	const dateParam = $derived(page.url.searchParams.get('date') || '');
	const hdParam = $derived(page.url.searchParams.get('hd') === 'true');

	let results: any = $state(null);
	let loading = $state(false);
	let error = $state('');

	let dateInput = $state(dateParam);
	let hdInput = $state(hdParam);

	async function handleSubmit(e: Event) {
		e.preventDefault();
		loading = true;
		error = '';

		const params = new URLSearchParams();
		if (dateInput) params.set('date', dateInput);
		if (hdInput) params.set('hd', 'true');
		
		goto(`?${params.toString()}`, { replaceState: false, keepFocus: true, noScroll: true });

		try {
			const formData = new FormData();
			if (dateInput) formData.append('date', dateInput);
			if (hdInput) formData.append('hd', 'true');

			const response = await fetch('http://localhost:5050/api/nasa/apod', {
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
		if (!results && !loading && !dateParam) {
			// Auto-load today's APOD
			const form = document.querySelector('form');
			if (form) {
				form.dispatchEvent(new Event('submit', { cancelable: true }));
			}
		}
	});
</script>

<div class="page-header">
	<h1>🚀 NASA Astronomy Picture of the Day</h1>
	<p>Explore stunning space imagery from NASA's APOD archive</p>
</div>

<form class="search-form" on:submit={handleSubmit}>
	<div class="form-row">
		<div class="form-field">
			<label for="date">Date (leave blank for today)</label>
			<input 
				id="date" 
				type="date" 
				bind:value={dateInput}
				max={new Date().toISOString().split('T')[0]}
			/>
		</div>
		<div class="form-field-small">
			<label for="hd">Quality</label>
			<select id="hd" bind:value={hdInput}>
				<option value={false}>Standard</option>
				<option value={true}>HD</option>
			</select>
		</div>
	</div>

	<button type="submit" class="btn-primary" disabled={loading}>
		{loading ? '🚀 Loading...' : '🚀 Get APOD'}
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
		<p>Loading APOD...</p>
	</div>
{/if}

{#if results?.success && results.summary}
	<div class="results">
		<article class="apod-card">
			<h2>{results.summary.title}</h2>
			<div class="apod-date">{results.summary.date}</div>

			{#if results.summary.media_type === 'image'}
				<div class="apod-media">
					<img 
						src={results.summary.url} 
						alt={results.summary.title}
						loading="lazy"
					/>
				</div>
			{:else if results.summary.media_type === 'video'}
				<div class="apod-media video">
					<a href={results.summary.url} target="_blank" rel="noopener noreferrer" class="video-link">
						🎥 Watch Video on External Site →
					</a>
				</div>
			{/if}

			<div class="apod-explanation">
				<h3>Explanation</h3>
				<p>{results.summary.explanation}</p>
			</div>

			{#if results.summary.copyright}
				<div class="copyright">
					© {results.summary.copyright}
				</div>
			{/if}
		</article>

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

	.form-field-small {
		display: flex;
		flex-direction: column;
		gap: 6px;
		width: 150px;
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

	.apod-card {
		background: white;
		border: 1px solid #d0d7de;
		border-radius: 12px;
		overflow: hidden;
		margin-bottom: 24px;
	}

	.apod-card h2 {
		font-size: 28px;
		font-weight: 700;
		margin: 0;
		padding: 24px 24px 8px;
		color: #1f2328;
	}

	.apod-date {
		padding: 0 24px 16px;
		font-size: 14px;
		color: #59636e;
		font-weight: 500;
	}

	.apod-media {
		width: 100%;
		background: #000;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.apod-media img {
		width: 100%;
		height: auto;
		display: block;
	}

	.apod-media.video {
		padding: 60px 20px;
	}

	.video-link {
		display: inline-flex;
		align-items: center;
		gap: 8px;
		padding: 16px 32px;
		background: #0969da;
		color: white;
		text-decoration: none;
		border-radius: 8px;
		font-weight: 600;
		transition: all 0.2s;
	}

	.video-link:hover {
		background: #0860ca;
		transform: translateY(-2px);
		box-shadow: 0 4px 12px rgba(9, 105, 218, 0.3);
	}

	.apod-explanation {
		padding: 24px;
	}

	.apod-explanation h3 {
		font-size: 18px;
		font-weight: 600;
		margin: 0 0 12px;
		color: #1f2328;
	}

	.apod-explanation p {
		font-size: 15px;
		line-height: 1.7;
		color: #1f2328;
		margin: 0;
	}

	.copyright {
		padding: 16px 24px;
		background: #f6f8fa;
		border-top: 1px solid #d0d7de;
		font-size: 13px;
		color: #59636e;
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
		.apod-card h2 {
			font-size: 24px;
		}
	}
</style>

