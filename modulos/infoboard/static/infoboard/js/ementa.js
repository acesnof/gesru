(() => {
    const modal = document.getElementById('ementa-modal');
    const dialog = modal.querySelector('.modal-dialog');
    const content = modal.querySelector('.modal-content');
    const aviso = document.getElementById('ementa-aviso');
    const tabela = document.getElementById('infoboard_ementa');
    const headers = {'X-Requested-With': 'XMLHttpRequest'};
    let acao;
    let ocupado = false;

    function avisar(texto, tipo) {
        aviso.className = 'alert alert-' + tipo;
        aviso.textContent = texto;
    }

    async function pedir(url, options = {}) {
        const resposta = await fetch(url, {...options, headers});
        if (resposta.redirected || !resposta.headers.get('Content-Type')?.includes('application/json')) {
            throw new Error('Não foi possível obter a resposta. Atualiza a página e tenta novamente.');
        }
        const dados = await resposta.json();
        if (!resposta.ok && !(resposta.status === 422 && dados.html)) {
            if (dados.erro) throw new Error(dados.erro);
            throw new Error('Não foi possível completar a operação.');
        }
        return dados;
    }

    document.addEventListener('click', async evento => {
        const link = evento.target.closest('[data-ementa-modal]');
        if (!link || evento.defaultPrevented || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
        evento.preventDefault();
        if (ocupado || modal.classList.contains('show')) return;

        ocupado = true;
        try {
            const dados = await pedir(link.href);
            acao = link.href;
            dialog.classList.toggle('modal-lg', !link.hasAttribute('data-ementa-apagar'));
            content.innerHTML = dados.html;
            bootstrap.Modal.getOrCreateInstance(modal).show(link);
            modal.addEventListener('hidden.bs.modal', () => {
                content.replaceChildren();
                if (link.isConnected) link.focus();
            }, {once: true});
        } catch (erro) {
            avisar(erro.message, 'danger');
        } finally {
            ocupado = false;
        }
    });

    modal.addEventListener('hide.bs.modal', evento => {
        if (ocupado) evento.preventDefault();
    });

    modal.addEventListener('change', evento => {
        if (!evento.target.matches('[data-ementa-sobremesa]')) return;
        const valor = evento.target.checked ? 'Fruta ou doce' : '';
        for (const campo of content.querySelectorAll('[data-ementa-campo-sobremesa]')) {
            campo.value = valor;
        }
    });

    modal.addEventListener('submit', async evento => {
        const form = evento.target.closest('[data-ementa-form]');
        if (!form) return;
        evento.preventDefault();
        if (ocupado) return;

        const botao = form.querySelector('[type="submit"]');
        const erroForm = form.querySelector('[data-ementa-erro]');
        const dadosForm = new FormData(form);
        if (form.hasAttribute('data-ementa-previsualizacao')) {
            const linhas = Array.from(form.querySelectorAll('tbody tr'), linha =>
                Array.from(linha.querySelectorAll('textarea'), campo => campo.value)
            );
            dadosForm.set('linhas', JSON.stringify(linhas));
        }
        ocupado = true;
        botao.disabled = true;
        erroForm.classList.add('d-none');
        try {
            const dados = await pedir(acao, {method: 'POST', body: dadosForm});
            if (dados.html) {
                content.innerHTML = dados.html;
                content.querySelector('[data-ementa-foco]')?.focus();
                return;
            }
            ocupado = false;
            bootstrap.Modal.getInstance(modal).hide();
            avisar(dados.mensagem, 'success');
            try {
                const lista = await pedir(window.location.href);
                tabela.tBodies[0].innerHTML = lista.html;
            } catch {
                avisar(dados.mensagem + ' Atualiza a página para ver a tabela atualizada.', 'warning');
            }
        } catch (erro) {
            erroForm.textContent = erro.message;
            erroForm.classList.remove('d-none');
        } finally {
            ocupado = false;
            botao.disabled = false;
        }
    });
})();
