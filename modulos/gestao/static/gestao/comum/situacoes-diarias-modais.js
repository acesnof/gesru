document.addEventListener('DOMContentLoaded', () => {
    const modal = document.getElementById('situacao-acao-modal');
    if (!modal) return;

    const dialog = bootstrap.Modal.getOrCreateInstance(modal);
    const content = modal.querySelector('.modal-content');
    const headers = {'X-Situacao-Modal': '1', 'X-Requested-With': 'XMLHttpRequest'};
    let loading;
    let saving = false;
    let recarregar = false;

    function limparCalendarios() {
        content.querySelectorAll('input').forEach(input => input._flatpickr?.destroy());
    }

    function mostrarErro(message) {
        content.querySelector('[data-situacao-erro]')?.remove();
        const alert = document.createElement('div');
        alert.className = 'alert alert-danger m-3';
        alert.setAttribute('role', 'alert');
        alert.setAttribute('data-situacao-erro', '');
        alert.textContent = message;
        (content.querySelector('.modal-body') || content).prepend(alert);
    }

    function apresentar(html) {
        const fragmento = document.createElement('template');
        fragmento.innerHTML = html;
        if (!fragmento.content.querySelector('[data-situacao-fragmento]')) throw new Error();

        limparCalendarios();
        content.replaceChildren(fragmento.content);
        const form = content.querySelector('[data-situacao-submissao]');
        const acoes = form?.querySelector('[data-situacao-botoes]');
        const submit = acoes?.querySelector('button[type="submit"]');
        if (submit) {
            form.id = 'situacao-acao-form';
            submit.setAttribute('form', form.id);
            content.querySelector('.modal-footer').append(submit);
            content.querySelector('.modal-footer [data-bs-dismiss]').textContent = 'Cancelar';
            acoes.remove();
        }

        for (const original of content.querySelectorAll('script:not([src])')) {
            const script = document.createElement('script');
            script.textContent = original.textContent;
            original.replaceWith(script);
        }

        const camposData = content.querySelectorAll('#id_data_hora_inicio, #id_data_hora_fim');
        window.iniciarCalendarioComando?.(camposData, {formato: 'd/m/Y H:i', passo: 5});
        dialog.handleUpdate();
    }

    document.addEventListener('click', async event => {
        const link = event.target.closest('a[data-situacao-modal]');
        if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (saving) return;

        loading?.abort();
        const request = new AbortController();
        loading = request;
        recarregar = link.hasAttribute('data-situacao-recarregar');
        modal.classList.toggle('situacao-modal-apagar',
            link.dataset.situacaoModal === 'apagar' && !link.hasAttribute('data-situacao-modal-padrao'));
        modal.classList.toggle('situacao-modal-largo', link.hasAttribute('data-situacao-modal-largo'));
        limparCalendarios();
        content.innerHTML = '<div class="modal-body text-center" role="status">A carregar…</div>';
        dialog.show();
        try {
            const response = await fetch(link.href, {headers, signal: request.signal});
            if (response.redirected) {
                window.location.assign(response.url);
                return;
            }
            if (!response.ok) throw new Error();
            const html = await response.text();
            if (!request.signal.aborted) apresentar(html);
        } catch {
            if (request.signal.aborted) return;
            content.innerHTML = '<div class="modal-body"></div><div class="modal-footer"><button type="button" class="btn btn-light btn-sm" data-bs-dismiss="modal">Fechar</button></div>';
            mostrarErro('Não foi possível carregar a situação.');
        }
    });

    content.addEventListener('submit', async event => {
        const form = event.target;
        if (!form.matches('[data-situacao-submissao]')) return;
        event.preventDefault();
        if (saving) return;
        saving = true;
        const submit = event.submitter || content.querySelector('button[form="situacao-acao-form"]');
        if (submit) submit.disabled = true;

        try {
            const response = await fetch(form.action, {method: 'POST', body: new FormData(form), headers});
            if (response.redirected) {
                const caminho = new URL(response.url).pathname;
                if (form.hasAttribute('data-situacao-atualizar-modal') && caminho.endsWith('/controlo_anual/adicionar/')) {
                    modal.classList.remove('situacao-modal-apagar');
                    modal.classList.add('situacao-modal-largo');
                    apresentar(await response.text());
                } else if (recarregar || caminho === window.location.pathname ||
                           (window.location.pathname === caminho + 'global/' && caminho.endsWith('/merito_dispensa/'))) window.location.reload();
                else window.location.assign(response.url);
                return;
            }
            if (!response.ok && response.status !== 422) throw new Error();
            apresentar(await response.text());
        } catch {
            mostrarErro('Não foi possível guardar a alteração. Tente novamente.');
        } finally {
            saving = false;
            if (submit?.isConnected) submit.disabled = false;
        }
    });

    modal.addEventListener('hide.bs.modal', event => {
        if (saving) event.preventDefault();
    });
    modal.addEventListener('hidden.bs.modal', () => {
        loading?.abort();
        limparCalendarios();
        content.replaceChildren();
    });
});
