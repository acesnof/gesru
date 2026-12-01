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

    modal.addEventListener('submit', async evento => {
        const form = evento.target.closest('[data-ementa-form]');
        if (!form) return;
        evento.preventDefault();
        if (ocupado) return;

        const botao = form.querySelector('[type="submit"]');
        const erroForm = form.querySelector('[data-ementa-erro]');
        const dadosForm = new FormData(form);
        ocupado = true;
        botao.disabled = true;
        erroForm.classList.add('d-none');
        try {
            const dados = await pedir(acao, {method: 'POST', body: dadosForm});
            if (dados.html) {
                content.innerHTML = dados.html;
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
