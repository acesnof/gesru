// Modal «Gerar Modelo D5 editável»: escolher quem assina e a proposta, e gerir ambos.
// Interceta qualquer ligação para …/mod16_pdf/ (lista de requerimentos e pré-visualização do D5).
(() => {
    const modalEl = document.getElementById('modal-gerar-d5');
    if (!modalEl) return;

    const conteudo = modalEl.querySelector('.modal-content');
    const urlPropostas = modalEl.dataset.urlPropostas;
    const csrf = () => (document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/) || [])[1] || '';
    const modal = () => bootstrap.Modal.getOrCreateInstance(modalEl);
    const escolha = {proposta: '', assinatura: ''};
    let urlPdf = null;

    async function pedir(url, opcoes = {}) {
        const resposta = await fetch(url, {
            ...opcoes,
            headers: {'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': csrf(), ...(opcoes.headers || {})},
        });
        if (!resposta.ok) throw new Error(resposta.status);
        return resposta.json();
    }

    function lerEscolhas() {
        for (const nome of Object.keys(escolha)) {
            const marcada = conteudo.querySelector(`input[name="${nome}"]:checked`);
            if (marcada) escolha[nome] = marcada.value;
        }
    }

    function mostrar(html) {
        const anterior = conteudo.querySelector('select#id_user');
        if (anterior && window.jQuery && $(anterior).data('select2')) $(anterior).select2('destroy');
        conteudo.innerHTML = html;
        lerEscolhas();
        const pessoa = conteudo.querySelector('select#id_user');
        if (pessoa && window.jQuery && $.fn.select2) {
            $(pessoa).select2({dropdownParent: $(modalEl), width: '100%', placeholder: 'Pesquisar por NIM, posto ou nome...'});
        }
    }

    async function mostrarLista() {
        const url = new URL(urlPropostas, window.location.href);
        if (escolha.proposta) url.searchParams.set('selecionada', escolha.proposta);
        if (escolha.assinatura) url.searchParams.set('assinatura', escolha.assinatura);
        mostrar((await pedir(url)).html);
    }

    async function executar(acao) {
        try {
            await acao();
        } catch (erro) {
            alert('Não foi possível concluir a operação.');
        }
    }

    document.addEventListener('click', event => {
        const ligacao = event.target.closest('a[href*="/mod16_pdf/"]');
        if (!ligacao || modalEl.contains(ligacao)) return;
        event.preventDefault();
        urlPdf = ligacao.href;
        executar(async () => {
            await mostrarLista();
            modal().show();
        });
    });

    modalEl.addEventListener('change', event => {
        if (event.target.matches('input[name="proposta"], input[name="assinatura"]')) {
            escolha[event.target.name] = event.target.value;
        }
    });

    modalEl.addEventListener('click', event => {
        const acao = event.target.closest('.js-proposta-acao');
        if (acao) {
            event.preventDefault();
            executar(async () => mostrar((await pedir(acao.dataset.url)).html));
            return;
        }
        if (event.target.closest('.js-proposta-voltar')) {
            event.preventDefault();
            executar(mostrarLista);
            return;
        }
        if (event.target.closest('.js-gerar-pdf')) {
            event.preventDefault();
            const url = new URL(urlPdf, window.location.href);
            url.searchParams.set('proposta', escolha.proposta);
            if (escolha.assinatura) url.searchParams.set('assinatura', escolha.assinatura);
            modal().hide();
            window.location.href = url.toString();
        }
    });

    modalEl.addEventListener('submit', event => {
        const form = event.target.closest('#form-proposta');
        if (!form) return;
        event.preventDefault();
        const botao = form.querySelector('button[type="submit"]');
        if (botao) botao.disabled = true;
        executar(async () => {
            try {
                const dados = await pedir(form.action, {method: 'POST', body: new FormData(form)});
                mostrar(dados.html);
            } finally {
                if (botao && botao.isConnected) botao.disabled = false;
            }
        });
    });
})();
