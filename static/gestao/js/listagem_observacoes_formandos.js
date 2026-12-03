document.addEventListener('DOMContentLoaded', () => {
    const root = document.getElementById('lg-formandos');
    const dialog = document.getElementById('lg-modal-observacoes');
    const modal = bootstrap.Modal.getOrCreateInstance(dialog);
    const form = dialog.querySelector('form');
    const textarea = form.elements.observacoes;
    const submit = form.querySelector('[type=submit]');
    const status = form.querySelector('[role=status]');
    let endpoint, formando, loading;
    let saving = false;

    async function consultar(options) {
        const response = await fetch(endpoint, options);
        if (!response.ok || response.redirected) throw new Error();
        return response.json();
    }

    root.addEventListener('click', async event => {
        const button = event.target.closest('.lg-observacoes');
        if (!button) return;
        formando = button.dataset.formando;
        endpoint = new URL(document.getElementById('lg-nim-form').dataset.url, window.location.href);
        endpoint.searchParams.set('acao', 'observacoes');
        endpoint.searchParams.set('inscricao', button.dataset.inscricao);
        const controller = new AbortController();
        loading = controller;
        textarea.value = '';
        textarea.disabled = submit.disabled = true;
        status.textContent = 'A carregar…';
        modal.show();
        try {
            const data = await consultar({signal: controller.signal, cache: 'no-store'});
            if (controller.signal.aborted) return;
            textarea.value = data.observacoes;
            textarea.disabled = submit.disabled = false;
            status.textContent = '';
        } catch {
            if (!controller.signal.aborted) status.textContent = 'Não foi possível carregar as observações.';
        }
    });

    form.addEventListener('submit', async event => {
        event.preventDefault();
        if (submit.disabled) return;
        const body = new FormData(form);
        saving = true;
        textarea.disabled = submit.disabled = true;
        status.textContent = 'A guardar…';
        try {
            const data = await consultar({method: 'POST', body});
            root.querySelectorAll('.lg-observacoes').forEach(button => {
                if (button.dataset.formando !== formando) return;
                button.querySelector('.lg-observacoes-adicionar').classList.toggle('d-none', data.tem_observacoes);
                button.querySelector('.lg-observacoes-indicador').classList.toggle('d-none', !data.tem_observacoes);
                button.setAttribute('aria-label', data.tem_observacoes ? 'Editar observações guardadas' : 'Adicionar observações');
            });
            saving = false;
            modal.hide();
        } catch {
            status.textContent = 'Não foi possível guardar as observações.';
        } finally {
            saving = false;
            textarea.disabled = submit.disabled = false;
        }
    });

    dialog.addEventListener('hide.bs.modal', event => {
        if (saving) event.preventDefault();
        else loading?.abort();
    });
});
