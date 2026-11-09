document.addEventListener('DOMContentLoaded', () => {
    // Delegation also covers the requisition form loaded or replaced by AJAX.
    document.addEventListener('click', async event => {
        const button = event.target.closest('.gc-inline-toggle, .gc-inline .gc-page');
        if (!button) return;
        const root = button.closest('.gc-inline');
        const content = root.querySelector('.gc-inline-content');
        const toggle = root.querySelector('.gc-inline-toggle');
        if (button === toggle && !content.hidden) {
            content.hidden = true;
            toggle.setAttribute('aria-expanded', 'false');
            root.requestVersion = (root.requestVersion || 0) + 1;
            return;
        }
        content.hidden = false;
        toggle.setAttribute('aria-expanded', 'true');
        const version = root.requestVersion = (root.requestVersion || 0) + 1;
        content.textContent = 'A consultar disponibilidade…';
        const url = new URL(root.dataset.url, window.location.href);
        url.searchParams.set('acao', 'cartoes_disponibilidade');
        url.searchParams.set('compacto', '1');
        url.searchParams.set('pagina', button.dataset.pagina || '1');
        try {
            const response = await fetch(url, {credentials: 'same-origin'});
            if (!response.ok || response.redirected) throw new Error('Não foi possível consultar a disponibilidade. Feche e volte a expandir para tentar novamente.');
            const data = await response.json();
            if (root.requestVersion === version && root.isConnected) content.innerHTML = data.html;
        } catch (error) {
            if (root.requestVersion === version && root.isConnected) content.textContent = error.message;
        }
    });
});
