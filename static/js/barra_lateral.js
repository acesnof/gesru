document.addEventListener('DOMContentLoaded', () => {
    const menu = document.getElementById('gesrud-side-nav');
    if (!menu) return;

    const currentUrl = new URL(window.location.href);
    const normalizePath = path => path.replace(/\/+$/, '') || '/';
    const currentPath = normalizePath(currentUrl.pathname);
    const sectionPath = currentPath.replace(/\/\d+\/situacoes_diarias(?=\/|$)/, '/situacoes_diarias');
    const currentView = menu.dataset.currentView;
    const personMenu = document.querySelector('[data-menu-pessoa]')?.dataset.menuPessoa;
    let activeLink;
    let activeScore = -1;

    // data-menu-atalho: ligação extra para uma página que já tem o seu lugar no menu (nunca fica ativa)
    for (const link of menu.querySelectorAll('a[href]:not([data-bs-toggle]):not([target="_blank"]):not([data-menu-atalho])')) {
        const url = new URL(link.href);
        if (url.origin !== currentUrl.origin) continue;

        const path = normalizePath(url.pathname);
        const exactMatch = path === currentPath;
        const queryKey = link.dataset.menuQuery;
        if (queryKey && !currentUrl.searchParams.has(queryKey)) continue;
        const queryValue = link.dataset.menuQueryValue;
        if (queryKey && queryValue !== undefined && currentUrl.searchParams.get(queryKey) !== queryValue) continue;
        const alias = link.dataset.menuAlias;
        const aliasMatch = alias && normalizePath(alias) === currentPath;
        const viewMatch = currentView && link.dataset.menuViews?.split(/\s+/).includes(currentView);
        const prefix = link.dataset.menuPrefix;
        const prefixMatch = prefix && currentPath.startsWith(normalizePath(prefix) + '/');
        const personMatch = personMenu && path === normalizePath(personMenu);
        const section = path.match(/\/(situacoes_diarias|pessoas_vinculadas)\/lista$/)?.[1];
        const sectionRoot = section && path.slice(0, -'/lista'.length);
        const sectionMatch = sectionRoot && (sectionPath === sectionRoot || sectionPath.startsWith(sectionRoot + '/'));
        if (!exactMatch && !aliasMatch && !viewMatch && !prefixMatch && !personMatch && !sectionMatch && (path === '/' || !currentPath.startsWith(path + '/'))) continue;

        let score = (prefixMatch && !exactMatch ? normalizePath(prefix).length : path.length) +
            (exactMatch ? 100000 : (aliasMatch || viewMatch) ? 50000 : 0);
        if (exactMatch && queryKey) score += 100000;
        if (exactMatch && url.search === currentUrl.search) {
            score += 100000;
            if (url.hash && url.hash === currentUrl.hash) score += 100000;
        }
        if (personMatch) score += 500000;
        if (sectionMatch && section === 'situacoes_diarias') score += 1000000;
        // A ligação exata para a página atual (ex.: Férias › Gestão) ganha sempre ao bónus da secção.
        if (exactMatch) score += 2000000;
        if (score <= activeScore) continue;
        activeLink = link;
        activeScore = score;
    }

    if (!activeLink) return;

    const trail = [];
    for (let item = activeLink.closest('.side-nav-item'); item && menu.contains(item); item = item.parentElement.closest('.side-nav-item')) {
        const label = item.querySelector(':scope > .side-nav-link > .menu-text');
        if (label) trail.unshift(label.textContent.trim());
    }

    if (trail.length) {
        for (const heading of document.querySelectorAll('[data-page-heading]')) {
            heading.querySelector('[data-page-title]').textContent = trail.at(-1);
        }

        const sectionLink = /\/(situacoes_diarias|pessoas_vinculadas)\/lista$/.test(
            normalizePath(new URL(activeLink.href).pathname)
        );
        const breadcrumbSelector = sectionLink
            ? '[data-page-breadcrumb], .page-title-head .breadcrumb'
            : '[data-page-breadcrumb]';
        for (const breadcrumb of document.querySelectorAll(breadcrumbSelector)) {
            const crumbs = trail.map((label, index) => {
                const item = document.createElement('li');
                item.className = 'breadcrumb-item';
                item.textContent = label;
                if (index === trail.length - 1) {
                    item.classList.add('active');
                    item.setAttribute('aria-current', 'page');
                }
                return item;
            });
            breadcrumb.replaceChildren(...crumbs);
        }
    }

    function activateCurrentPage() {
        menu.querySelectorAll('.active').forEach(element => element.classList.remove('active'));
        activeLink.classList.add('active');
        activeLink.setAttribute('aria-current', 'page');

        const ancestors = new Set();
        for (let element = activeLink.parentElement; element !== menu; element = element.parentElement) {
            if (element.matches('.side-nav-item')) element.classList.add('active');
            if (element.matches('.collapse')) ancestors.add(element.id);
        }

        for (const toggle of menu.querySelectorAll('[data-bs-toggle="collapse"]')) {
            const id = toggle.getAttribute('aria-controls');
            const expanded = ancestors.has(id);
            document.getElementById(id).classList.toggle('show', expanded);
            toggle.classList.toggle('collapsed', !expanded);
            toggle.setAttribute('aria-expanded', String(expanded));
        }

        const scrollArea = menu.closest('.scrollbar')?.querySelector('.simplebar-content-wrapper');
        if (scrollArea && activeLink.getBoundingClientRect().bottom > scrollArea.getBoundingClientRect().bottom) {
            scrollArea.scrollTop += activeLink.getBoundingClientRect().top - scrollArea.getBoundingClientRect().top;
        }
    }

    // Let Inspinia finish its initial Bootstrap transitions before selecting the route.
    window.setTimeout(() => {
        if (!menu.querySelector('.collapsing')) {
            activateCurrentPage();
            return;
        }

        function finishWhenSettled() {
            if (menu.querySelector('.collapsing')) return;
            menu.removeEventListener('shown.bs.collapse', finishWhenSettled);
            menu.removeEventListener('hidden.bs.collapse', finishWhenSettled);
            activateCurrentPage();
        }

        menu.addEventListener('shown.bs.collapse', finishWhenSettled);
        menu.addEventListener('hidden.bs.collapse', finishWhenSettled);
    }, 0);
});
