// Client-side site search for pages/search.html.
// There is no build step, so each page is fetched and scanned in the browser.
(function () {
    'use strict';

    // Every indexable page, relative to /pages/. Keep in sync with sitemap.xml.
    // search.html itself and 404.html are deliberately excluded.
    const PAGES = [
        '../index.html',
        'blog.html',
        'computational-works.html',
        'cv.html',
        'cv-academic.html',
        'cv-technical.html',
        'gallery.html',
        'hardware-development.html',
        'presentations.html',
        'project-pica.html',
        'Project_Kusanagi-AI.html',
        'Project_TupperTransformer.html',
        'research.html',
        'resources.html',
        'sitemap.html',
        'Sudip_Mukherjee_Materials_Physics_Lab.html'
    ];

    const PREBUILT_INDEX_URL = '../_assets/search-index.json';
    const SOCIAL_INDEX_URL = '../_assets/social-search-index.json';
    const SNIPPET_PADDING = 50;

    const searchInput = document.getElementById('search-input');
    const searchButton = document.getElementById('search-button');
    const searchResults = document.getElementById('search-results');
    if (!searchInput || !searchButton || !searchResults) return;

    // The query goes into both a RegExp and the DOM, so it needs escaping twice over.
    const escapeRegExp = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

    function escapeHTML(s) {
        const div = document.createElement('div');
        div.textContent = s;
        return div.innerHTML;
    }

    // Text as a reader sees it: no <script>/<style> bodies, so the JSON-LD blocks
    // embedded in every page don't match (and drown) real queries.
    function visibleText(doc) {
        doc.querySelectorAll('script, style, noscript').forEach(el => el.remove());
        return (doc.body?.textContent || '').replace(/\s+/g, ' ').trim();
    }

    function pageUrl(path) {
        // Resolve against the current page, then keep only the site-root path.
        return new URL(path, window.location.href).pathname;
    }

    async function fetchPage(path) {
        try {
            const response = await fetch(path);
            if (!response.ok) return null;
            const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
            return {
                url: pageUrl(path),
                title: doc.querySelector('title')?.textContent?.trim() || path,
                content: visibleText(doc)
            };
        } catch (error) {
            console.error('Search: could not load', path, error);
            return null;
        }
    }

    async function fetchSocialProfiles() {
        try {
            const response = await fetch(SOCIAL_INDEX_URL);
            if (!response.ok) return [];
            const profiles = await response.json();
            return profiles.map(profile => ({
                url: profile.url,
                title: profile.title,
                content: profile.content
            }));
        } catch (error) {
            console.error('Search: could not load the social index:', error);
            return [];
        }
    }

    async function fetchPrebuiltIndex() {
        try {
            const response = await fetch(PREBUILT_INDEX_URL);
            if (!response.ok) return null;
            const items = await response.json();
            if (!Array.isArray(items) || items.length === 0) return null;
            return items.map(item => ({
                url: item.url || pageUrl(item.path),
                title: item.title,
                content: item.content
            }));
        } catch (_) {
            return null;
        }
    }

    // Cache fetched index in memory so repeat searches don't re-download anything.
    // Prefers the single pre-built JSON index; falls back to live page fetches if missing.
    let cachedIndexPromise = null;
    function loadIndex() {
        if (!cachedIndexPromise) {
            cachedIndexPromise = fetchPrebuiltIndex().then(prebuilt => {
                if (prebuilt) return prebuilt;
                return Promise.all([
                    fetchSocialProfiles(),
                    ...PAGES.map(fetchPage)
                ]).then(([profiles, ...pages]) => [...profiles, ...pages].filter(Boolean));
            });
        }
        return cachedIndexPromise;
    }

    function scoreEntry(entry, needle, terms) {
        const title = entry.title.toLowerCase();
        const content = entry.content.toLowerCase();
        const combined = title + ' ' + content;

        // Require either the exact phrase or every individual word to appear.
        if (!combined.includes(needle) && !terms.every(t => combined.includes(t))) {
            return 0;
        }

        let score = 0;
        if (title.includes(needle)) score += 100;
        else if (terms.length > 1 && terms.every(t => title.includes(t))) score += 60;
        else if (terms.some(t => title.includes(t))) score += 20;

        if (content.includes(needle)) score += 30;
        else score += 10;

        return score;
    }

    async function performSearch() {
        const query = searchInput.value.trim();
        if (!query) {
            searchResults.textContent = 'Please enter a search term.';
            return;
        }

        const url = new URL(window.location.href);
        if (url.searchParams.get('q') !== query) {
            url.searchParams.set('q', query);
            window.history.replaceState(null, '', url.toString());
        }

        const entries = await loadIndex();
        const needle = query.toLowerCase();
        const terms = needle.split(/\s+/).filter(Boolean);
        const results = entries
            .map(entry => ({ entry, score: scoreEntry(entry, needle, terms) }))
            .filter(item => item.score > 0)
            .sort((a, b) => b.score - a.score)
            .map(item => item.entry);

        displayResults(results, query, terms);
    }

    function displayResults(results, query, terms) {
        if (results.length === 0) {
            searchResults.textContent = `No results found for "${query}".`;
            return;
        }

        const countLabel = `${results.length} ${results.length === 1 ? 'result' : 'results'} for "${escapeHTML(query)}"`;
        const items = results.map(result => {
            const isExternal = /^https?:/i.test(result.url);
            const target = isExternal ? ' target="_blank" rel="noopener noreferrer"' : '';
            const icon = isExternal ? ' <i class="fas fa-external-link-alt text-sm ml-1" aria-hidden="true"></i>' : '';
            const shown = isExternal ? result.url : window.location.origin + result.url;
            return `<li class="mb-4">
                <a href="${escapeHTML(result.url)}" class="text-xl text-accent-orange hover:underline"${target}>${escapeHTML(result.title)}${icon}</a>
                <p class="text-light-slate">${snippetHTML(result.content, query, terms)}</p>
                <p class="text-sm text-slate mt-1">${escapeHTML(shown)}</p>
            </li>`;
        });

        searchResults.innerHTML = `<p class="text-sm text-slate mb-4">${countLabel}</p><ul>${items.join('')}</ul>`;
    }

    // Returns escaped HTML with every occurrence of the query (or its terms) highlighted.
    function snippetHTML(content, query, terms) {
        const lower = content.toLowerCase();
        let index = lower.indexOf(query.toLowerCase());
        let matchLen = query.length;
        if (index === -1 && terms && terms.length) {
            for (const t of terms) {
                const idx = lower.indexOf(t);
                if (idx !== -1) {
                    index = idx;
                    matchLen = t.length;
                    break;
                }
            }
        }
        if (index === -1) return '';

        const start = Math.max(0, index - SNIPPET_PADDING);
        const end = Math.min(content.length, index + matchLen + SNIPPET_PADDING);
        const highlightTerms = (terms && terms.length > 1 ? [query, ...terms] : [query])
            .map(t => escapeRegExp(escapeHTML(t)));
        const highlighted = escapeHTML(content.slice(start, end))
            .replace(
                new RegExp(highlightTerms.join('|'), 'gi'),
                match => `<strong class="text-accent-orange">${match}</strong>`
            );

        return `…${highlighted}…`;
    }

    let debounceTimer;
    searchButton.addEventListener('click', performSearch);
    searchInput.addEventListener('input', () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(performSearch, 180);
    });
    searchInput.addEventListener('keyup', (event) => {
        if (event.key === 'Enter') {
            clearTimeout(debounceTimer);
            performSearch();
        }
    });

    // Warm the index immediately so typing is instant.
    loadIndex();

    // Run immediately when arriving from the header search form (search.html?q=...).
    const initialQuery = new URLSearchParams(window.location.search).get('q');
    if (initialQuery) {
        searchInput.value = initialQuery;
        performSearch();
    }
})();
