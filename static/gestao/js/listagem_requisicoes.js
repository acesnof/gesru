document.addEventListener('DOMContentLoaded', () => {
    const root = document.getElementById('lg-formandos');
    if (!root) return;
    const modal = document.getElementById('lg-modal-requisicao');
    const content = document.getElementById('lg-req-content');
    const message = document.getElementById('lg-req-message');
    let endpoint, saving = false, version = 0;
    const showError = text => { message.className = 'alert alert-warning'; message.textContent = text; };
    async function jsonResponse(response) {
        if (response.redirected) throw new Error('Sessão expirada ou sem acesso. Atualize a página.');
        if (!response.ok) throw new Error('Não foi possível consultar ou guardar a requisição.');
        return response.json();
    }
    function bindForm() {
        const form = content.querySelector('form');
        if (!form) return;
        const field = name => form.elements.namedItem(name);
        const update = () => {
            form.querySelectorAll('[data-if]').forEach(section => {
                section.hidden = !field(section.dataset.if).checked;
            });
            const acesso = field('cartao_acesso').checked, parque = field('cartao_parqueamento').checked;
            for (const [name, required] of Object.entries({numero_cartao: acesso, ca_data_entrega: acesso,
                ca_data_devolvido: acesso && field('ca_devolvido').checked, cp_data_entrega: parque,
                cp_data_devolvido: parque && field('cp_devolvido').checked, marca_modelo: parque, matricula: parque})) {
                field(name).required = required;
            }
        };
        form.addEventListener('change', update);
        form.addEventListener('input', event => {
            if (['marca_modelo', 'matricula'].includes(event.target.name)) event.target.value = event.target.value.toUpperCase();
        });
        update();
        form.addEventListener('submit', async event => {
            event.preventDefault();
            if (saving) return;
            saving = true;
            const button = form.querySelector('[type=submit]');
            button.disabled = true;
            message.className = ''; message.textContent = 'A guardar…';
            try {
                const data = await jsonResponse(await fetch(endpoint, {method: 'POST', credentials: 'same-origin', body: new FormData(form)}));
                if (!data.ok) { content.innerHTML = data.html; bindForm(); message.textContent = 'Verifique os campos assinalados.'; return; }
                // Reload the current server filter, then reapply the local text search.
                const response = await fetch(window.location.href, {credentials: 'same-origin'});
                if (!response.ok || response.redirected) throw new Error('Requisição guardada. Atualize a página para consultar a tabela.');
                const page = new DOMParser().parseFromString(await response.text(), 'text/html');
                for (const id of ['lg-linhas', 'lg-total', 'lg-alerta-requisicoes']) {
                    const atual = document.getElementById(id), novo = page.getElementById(id);
                    if (atual && novo) atual.innerHTML = novo.innerHTML;
                }
                document.getElementById('lg-sem-resultados').innerHTML = page.getElementById('lg-sem-resultados').innerHTML;
                document.dispatchEvent(new Event('lg:updated'));
                saving = false;
                bootstrap.Modal.getOrCreateInstance(modal).hide();
            } catch (error) { showError(error.message); }
            finally { saving = false; button.disabled = false; }
        });
    }
    root.addEventListener('click', async event => {
        const button = event.target.closest('.lg-requisicao');
        if (!button || saving) return;
        const current = ++version;
        endpoint = new URL(document.getElementById('lg-nim-form').dataset.url, window.location.href);
        endpoint.searchParams.set('acao', 'requisicao'); endpoint.searchParams.set('inscricao', button.dataset.inscricao);
        content.replaceChildren(); message.className = ''; message.textContent = 'A carregar…';
        bootstrap.Modal.getOrCreateInstance(modal, {backdrop: 'static', keyboard: false}).show();
        try {
            const data = await jsonResponse(await fetch(endpoint, {credentials: 'same-origin'}));
            if (current !== version) return;
            content.innerHTML = data.html; message.textContent = ''; bindForm();
        } catch (error) { if (current === version) showError(error.message); }
    });
    modal.addEventListener('hide.bs.modal', event => { if (saving) event.preventDefault(); else version++; });
});
