document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const modal = document.getElementById('cf-modal-admin');
    if (!modal) return;
    const content = document.getElementById('cf-admin-conteudo');
    const message = document.getElementById('cf-admin-mensagem');
    let busy = false;
    function notify(text, error = false) {
        message.textContent = text;
        message.className = text ? 'alert ' + (error ? 'alert-warning' : 'alert-success') : '';
    }
    async function load(url, options = {}) {
        if (busy) return;
        busy = true;
        const controls = Array.from(modal.querySelectorAll('input,select,textarea,button'));
        const states = controls.map(el => [el, el.disabled]);
        states.forEach(([el]) => el.disabled = true);
        notify(options.method === 'POST' ? 'A guardar…' : 'A carregar…');
        try {
            const response = await fetch(url, {credentials: 'same-origin', ...options,
                headers: {'X-Requested-With': 'XMLHttpRequest', Accept: 'application/json'}});
            if (response.redirected) throw new Error('Sem acesso ou sessão expirada. Atualize a página.');
            let result;
            try { result = await response.json(); }
            catch (_) { throw new Error('Não foi possível processar o pedido (HTTP ' + response.status + ').'); }
            if (result.html) content.innerHTML = result.html;
            notify(result.message || (response.ok ? '' : 'Corrija os campos assinalados.'), !response.ok);
            if (result.html && !response.ok) content.querySelector('input:not([type=hidden]),select,textarea')?.focus();
        } catch (error) { notify(error.message || 'Não foi possível concluir a operação.', true); }
        finally { states.forEach(([el, disabled]) => el.disabled = disabled); busy = false; }
    }
    document.querySelectorAll('.cf-admin-abrir').forEach(link => link.addEventListener('click', event => {
        event.preventDefault();
        if (busy) return;
        document.getElementById('cf-admin-titulo').textContent = link.dataset.title;
        modal.classList.toggle('cf-admin-wide', link.dataset.title === 'UEO Origem');
        content.replaceChildren();
        bootstrap.Modal.getOrCreateInstance(modal).show();
        load(link.href);
    }));
    content.addEventListener('submit', event => {
        const form = event.target.closest('.cf-admin-form');
        if (!form) return;
        event.preventDefault();
        if (!busy && form.reportValidity()) load(form.action, {method: 'POST', body: new FormData(form)});
    });
    content.addEventListener('click', event => {
        if (busy) return;
        const edit = event.target.closest('.cf-admin-load');
        if (edit) { load(edit.dataset.url); return; }
        const remove = event.target.closest('.cf-admin-delete');
        if (remove && window.confirm('Apagar a UEO ' + remove.dataset.name + '?')) {
            const data = new FormData();
            data.set('csrfmiddlewaretoken', document.querySelector('#cf-csrf [name=csrfmiddlewaretoken]').value);
            load(remove.dataset.url, {method: 'POST', body: data});
        }
    });
    content.addEventListener('input', event => {
        if (event.target.id !== 'cf-ueo-filtro') return;
        const query = event.target.value.toLocaleLowerCase().trim();
        content.querySelectorAll('tbody tr').forEach(row => row.hidden = !row.textContent.toLocaleLowerCase().includes(query));
    });
    window.jQuery(modal).on('hide.bs.modal', event => { if (busy) event.preventDefault(); });
});
