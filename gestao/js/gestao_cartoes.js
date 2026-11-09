document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('lg-modal-cartoes');
    if (!modal) return;
    const content = document.getElementById('lg-cartoes-content');
    let busy = false, version = 0;
    const endpoint = action => {
        const url = new URL(document.getElementById('lg-nim-form').dataset.url, window.location.href);
        url.searchParams.set('acao', action); return url;
    };
    async function responseJSON(response) {
        if (!response.ok || response.redirected) throw new Error('Não foi possível consultar os cartões. Atualize a página e tente novamente.');
        return response.json();
    }
    async function load(action, page = 1) {
        if (busy) return;
        const current = ++version;
        content.textContent = 'A carregar…';
        window.jQuery(modal).modal('show');
        const url = endpoint(action); url.searchParams.set('pagina', page);
        try {
            const data = await responseJSON(await fetch(url, {credentials: 'same-origin'}));
            if (current === version) content.innerHTML = data.html;
        } catch (error) { if (current === version) content.textContent = error.message; }
    }
    document.getElementById('lg-formandos').addEventListener('click', event => {
        const button = event.target.closest('.lg-cartoes');
        if (button) load(button.dataset.acao);
    });
    content.addEventListener('click', event => {
        const page = event.target.closest('.gc-page');
        if (page) load('cartoes_disponibilidade', page.dataset.pagina);
        if (event.target.closest('.gc-configurar')) load('cartoes_gerir');
    });
    content.addEventListener('submit', async event => {
        if (event.target.id !== 'gc-form') return;
        event.preventDefault(); if (busy) return;
        busy = true;
        const button = event.target.querySelector('[type=submit]'); button.disabled = true;
        try {
            const data = await responseJSON(await fetch(endpoint('cartoes_gerir'), {
                method: 'POST', credentials: 'same-origin', body: new FormData(event.target)}));
            if (!data.ok) { content.innerHTML = data.html; return; }
            busy = false; await load('cartoes_disponibilidade');
        } catch (error) {
            let message = content.querySelector('.gc-error');
            if (!message) { message = document.createElement('p'); message.className = 'gc-error alert alert-warning'; content.prepend(message); }
            message.textContent = error.message;
        } finally { busy = false; button.disabled = false; }
    });
    window.jQuery(modal).on('hide.bs.modal', event => { if (busy) event.preventDefault(); else version++; });
});
