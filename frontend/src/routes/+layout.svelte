<script lang="ts">
	import { page } from '$app/state';

	const adapterLabels: Record<string, string> = {
		crossref: '🔬 Crossref',
		arxiv: '📄 arXiv',
		'nasa-apod': '🚀 NASA APOD',
		'nasa-neo': '🌍 Near Earth'
	};

	let { children } = $props();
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

<div class="wiki-container">
	<!-- Sidebar -->
	<nav class="wiki-sidebar">
		<div class="wiki-logo">
			<a href="/">
				<h1>📚 API Wiki</h1>
				<p>Scholarly research portal</p>
			</a>
		</div>

		<div class="wiki-nav">
			<div class="wiki-nav-title">Search Tools</div>
			<a href="/" class="wiki-nav-link" class:active={page.url.pathname === '/'}>
				🏠 Home
			</a>
			{#each Object.entries(adapterLabels) as [key, label]}
				<a 
					href="/search/{key}" 
					class="wiki-nav-link" 
					class:active={page.url.pathname === `/search/${key}`}
				>
					{label}
				</a>
			{/each}
		</div>

		<div class="wiki-nav">
			<div class="wiki-nav-title">Resources</div>
			<a href="/about" class="wiki-nav-link" class:active={page.url.pathname === '/about'}>
				ℹ️ About
			</a>
		</div>
	</nav>

	<!-- Main Content -->
	<main class="wiki-content">
		{@render children()}
	</main>
</div>

<style>
	:global(body) {
		margin: 0;
		font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
		background: #f6f8fa;
		color: #1f2328;
		-webkit-font-smoothing: antialiased;
	}

	:global(:root) {
		--wiki-bg: #f6f8fa;
		--wiki-card: #ffffff;
		--wiki-border: #d0d7de;
		--wiki-text: #1f2328;
		--wiki-muted: #59636e;
		--wiki-link: #0969da;
	}

	.wiki-container {
		display: grid;
		grid-template-columns: 240px 1fr;
		max-width: 1440px;
		margin: 0 auto;
		min-height: 100vh;
	}

	.wiki-sidebar {
		background: white;
		border-right: 1px solid #d0d7de;
		position: sticky;
		top: 0;
		height: 100vh;
		overflow-y: auto;
		padding: 24px 0;
	}

	.wiki-logo {
		padding: 0 20px 20px;
		border-bottom: 1px solid #d0d7de;
		margin-bottom: 20px;
	}

	.wiki-logo a {
		text-decoration: none;
		color: inherit;
	}

	.wiki-logo h1 {
		font-size: 18px;
		font-weight: 700;
		margin: 0 0 4px;
	}

	.wiki-logo p {
		font-size: 13px;
		color: #59636e;
		margin: 0;
	}

	.wiki-nav {
		margin-bottom: 24px;
	}

	.wiki-nav-title {
		padding: 8px 20px;
		font-size: 12px;
		font-weight: 600;
		color: #59636e;
		text-transform: uppercase;
		letter-spacing: 0.08em;
	}

	.wiki-nav-link {
		display: flex;
		align-items: center;
		gap: 8px;
		width: 100%;
		padding: 10px 20px 10px 28px;
		border: none;
		border-left: 3px solid transparent;
		background: none;
		color: #0969da;
		text-align: left;
		font-size: 13px;
		font-weight: 600;
		cursor: pointer;
		transition: all 0.2s;
		text-decoration: none;
	}

	.wiki-nav-link:hover {
		background: rgba(9, 105, 218, 0.08);
		border-left-color: #d0d7de;
	}

	.wiki-nav-link.active {
		background: rgba(9, 105, 218, 0.15);
		border-left-color: #0969da;
		color: #1f2328;
	}

	.wiki-content {
		background: #f6f8fa;
		padding: 32px;
		min-height: 100vh;
	}

	@media (max-width: 768px) {
		.wiki-container {
			grid-template-columns: 1fr;
		}
		.wiki-sidebar {
			display: none;
		}
	}
</style>
