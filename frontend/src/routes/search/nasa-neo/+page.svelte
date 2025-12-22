<script lang="ts">
	import { page } from '$app/state';
	import { goto } from '$app/navigation';

	const startDate = $derived(page.url.searchParams.get('start') || '');
	const endDate = $derived(page.url.searchParams.get('end') || '');

	let results: any = $state(null);
	let loading = $state(false);
	let error = $state('');

	let startInput = $state(startDate || new Date().toISOString().split('T')[0]);
	let endInput = $state(endDate || new Date(Date.now() + 86400000).toISOString().split('T')[0]);

	async function handleSubmit(e: Event) {
		e.preventDefault();
		loading = true;
		error = '';

		const params = new URLSearchParams();
		if (startInput) params.set('start', startInput);
		if (endInput) params.set('end', endInput);
		
		goto(`?${params.toString()}`, { replaceState: false, keepFocus: true, noScroll: true });

		try {
			const formData = new FormData();
			formData.append('start_date', startInput);
			formData.append('end_date', endInput);

			const response = await fetch('http://localhost:5050/api/nasa/neo', {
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
		if (!results && !loading) {
			const form = document.querySelector('form');
			if (form) {
				form.dispatchEvent(new Event('submit', { cancelable: true }));
			}
		}
	});
</script>

<div class="page-header">
	<h1>🌍 Near Earth Objects</h1>
	<p>Track asteroids and comets approaching Earth with NASA NEO data</p>
</div>

<form class="search-form" on:submit={handleSubmit}>
	<div class="form-row">
		<div class="form-field">
			<label for="start">Start date</label>
			<input 
				id="start" 
				type="date" 
				bind:value={startInput}
				required
			/>
		</div>
		<div class="form-field">
			<label for="end">End date</label>
			<input 
				id="end" 
				type="date" 
				bind:value={endInput}
				required
			/>
		</div>
	</div>
	<small class="hint">Maximum 7-day range</small>

	<button type="submit" class="btn-primary" disabled={loading}>
		{loading ? '🌍 Searching...' : '🌍 Find NEOs'}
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
		<p>Searching for Near Earth Objects...</p>
	</div>
{/if}

{#if results?.success && results.summary}
	<div class="results">
		<div class="results-header">
			<h2>Near Earth Objects</h2>
			<span class="result-count">{results.summary.element_count || 0} objects found</span>
		</div>

		{#if results.summary.notable_objects?.length > 0}
			<div class="result-cards">
				{#each results.summary.notable_objects as neo}
					<article class="neo-card" class:hazardous={neo.hazardous}>
						<div class="neo-header">
							<h3>{neo.name || neo.id}</h3>
							{#if neo.hazardous}
								<span class="hazard-badge">⚠️ Potentially Hazardous</span>
							{/if}
						</div>

						<div class="neo-details">
							<div class="detail-row">
								<span class="label">Approach Date:</span>
								<span class="value">{neo.approach_date || 'Unknown'}</span>
							</div>
							<div class="detail-row">
								<span class="label">Diameter:</span>
								<span class="value">~{Math.round(neo.estimated_diameter_meters || 0)} meters</span>
							</div>
							<div class="detail-row">
								<span class="label">Velocity:</span>
								<span class="value">{neo.relative_velocity_kmh ? `${Math.round(parseFloat(neo.relative_velocity_kmh)).toLocaleString()} km/h` : 'Unknown'}</span>
							</div>
							<div class="detail-row">
								<span class="label">Miss Distance:</span>
								<span class="value">{neo.miss_distance_km ? `${Math.round(parseFloat(neo.miss_distance_km)).toLocaleString()} km` : 'Unknown'}</span>
							</div>
						</div>

						{#if neo.nasa_jpl_url}
							<a href={neo.nasa_jpl_url} target="_blank" rel="noopener noreferrer" class="neo-link">
								View on NASA JPL →
							</a>
						{/if}
					</article>
				{/each}
			</div>
		{:else}
			<div class="empty-state">
				<p>No notable objects found in this date range.</p>
			</div>
		{/if}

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
		grid-template-columns: 1fr 1fr;
		gap: 12px;
		margin-bottom: 8px;
	}

	.form-field {
		display: flex;
		flex-direction: column;
		gap: 6px;
	}

	.hint {
		display: block;
		font-size: 12px;
		color: #59636e;
		margin-bottom: 12px;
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

	.neo-card {
		background: white;
		border: 1px solid #d0d7de;
		border-left: 4px solid #22c55e;
		border-radius: 8px;
		padding: 20px;
		transition: all 0.2s;
	}

	.neo-card.hazardous {
		border-left-color: #cf222e;
	}

	.neo-card:hover {
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
		transform: translateX(2px);
	}

	.neo-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 12px;
		margin-bottom: 16px;
	}

	.neo-card h3 {
		font-size: 18px;
		font-weight: 600;
		margin: 0;
		color: #1f2328;
		flex: 1;
	}

	.hazard-badge {
		display: inline-flex;
		padding: 4px 10px;
		font-size: 12px;
		background: #fff1f0;
		border: 1px solid #ffccc7;
		border-radius: 999px;
		color: #cf222e;
		font-weight: 600;
		white-space: nowrap;
	}

	.neo-details {
		display: grid;
		gap: 8px;
		margin-bottom: 16px;
	}

	.detail-row {
		display: flex;
		justify-content: space-between;
		align-items: center;
		font-size: 14px;
	}

	.label {
		color: #59636e;
		font-weight: 500;
	}

	.value {
		color: #1f2328;
		font-weight: 600;
	}

	.neo-link {
		display: inline-flex;
		align-items: center;
		gap: 4px;
		font-size: 14px;
		color: #0969da;
		text-decoration: none;
		font-weight: 600;
		transition: all 0.2s;
	}

	.neo-link:hover {
		color: #0860ca;
		transform: translateX(2px);
	}

	.empty-state {
		text-align: center;
		padding: 60px 20px;
		background: #f6f8fa;
		border: 2px dashed #d0d7de;
		border-radius: 12px;
		margin-bottom: 24px;
	}

	.empty-state p {
		font-size: 15px;
		color: #59636e;
		margin: 0;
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
		.neo-header {
			flex-direction: column;
			align-items: flex-start;
		}
	}
</style>

