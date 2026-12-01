// Comportamentos comuns das páginas da Secção de Formação (modelo da casa).
//  - Pesquisa rápida: barra .unidade-barra-pesquisa[data-sf-pesquisa="<seletor da tabela>"] com campo, [data-sf-limpar] e [data-sf-contador].
//    Filtra as linhas pelo texto, conta só as tabelas visíveis (separadores) e ignora as linhas «sem registos».
//  - Confirmação de apagar: ligações/botões com data-sf-confirmar="<pergunta>" abrem um modal só com texto (Cancelar / Apagar).
(function () {
    'use strict';
    if (window.Secform) return;
    window.Secform = true;

    const normalizar = texto => (texto || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

    // ---------------- pesquisa ----------------
    function linhas(tabela) {
        return Array.from(tabela.tBodies).flatMap(corpo => Array.from(corpo.rows))
            .filter(linha => !(linha.cells.length === 1 && linha.cells[0].colSpan > 1));
    }

    function visivel(elemento) {
        const painel = elemento.closest('.tab-pane');
        return !painel || painel.classList.contains('active');
    }

    function iniciarPesquisa(barra) {
        const seletor = barra.dataset.sfPesquisa;
        const campo = barra.querySelector('input[type="text"]');
        const limpar = barra.querySelector('[data-sf-limpar]');
        const contador = barra.querySelector('[data-sf-contador]');
        if (!campo) return;

        function aplicar() {
            const termo = normalizar(campo.value.trim());
            let total = 0;
            document.querySelectorAll(seletor).forEach(tabela => {
                linhas(tabela).forEach(linha => {
                    const mostrar = !termo || normalizar(linha.textContent).includes(termo);
                    linha.hidden = !mostrar;
                    // filtros próprios da página (ex.: por coluna) escondem com style.display
                    if (mostrar && linha.style.display !== 'none' && visivel(tabela)) total += 1;
                });
            });
            if (contador) contador.textContent = total + (total === 1 ? ' registo' : ' registos');
        }

        campo.addEventListener('input', aplicar);
        // recontar quando um filtro de coluna (dentro da tabela) muda
        document.addEventListener('change', evento => {
            if (evento.target.closest && evento.target.closest(seletor)) setTimeout(aplicar, 0);
        });
        window.addEventListener('secform:recontar', aplicar);
        if (limpar) limpar.addEventListener('click', () => { campo.value = ''; aplicar(); campo.focus(); });
        document.addEventListener('shown.bs.tab', aplicar);
        aplicar();
    }

    // ---------------- confirmação de apagar ----------------
    let modal, destino;

    function criarModal() {
        const el = document.createElement('div');
        el.className = 'modal fade';
        el.tabIndex = -1;
        el.setAttribute('aria-hidden', 'true');
        el.innerHTML = `
            <div class="modal-dialog modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h4 class="modal-title">Confirmar</h4>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Fechar"></button>
                    </div>
                    <div class="modal-body"><p class="mb-0" data-sf-pergunta></p></div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-light btn-sm" data-bs-dismiss="modal"><i class="ti ti-x me-1" aria-hidden="true"></i>Cancelar</button>
                        <button type="button" class="btn btn-danger btn-sm" data-sf-confirmar-sim><i class="ti ti-trash me-1" aria-hidden="true"></i>Apagar</button>
                    </div>
                </div>
            </div>`;
        document.body.appendChild(el);
        el.querySelector('[data-sf-confirmar-sim]').addEventListener('click', () => {
            if (!destino) return;
            if (destino.tagName === 'A' && destino.href) {
                window.location.href = destino.href;
            } else if (destino.form) {
                destino.dataset.sfConfirmado = '1';
                destino.click();
            }
        });
        return el;
    }

    document.addEventListener('click', evento => {
        const alvo = evento.target.closest('[data-sf-confirmar]');
        if (!alvo || alvo.dataset.sfConfirmado) return;
        evento.preventDefault();
        evento.stopImmediatePropagation();
        destino = alvo;
        modal = modal || criarModal();
        const pergunta = alvo.dataset.sfConfirmar;
        modal.querySelector('[data-sf-pergunta]').textContent = pergunta;
        // mensagens que só informam (sem apagar) ficam só com «Fechar»
        const informativa = alvo.dataset.sfInformar !== undefined;
        modal.querySelector('.modal-title').textContent = informativa ? 'Informação' : 'Apagar';
        modal.querySelector('[data-sf-confirmar-sim]').classList.toggle('d-none', informativa);
        modal.querySelector('[data-bs-dismiss].btn').innerHTML = informativa
            ? '<i class="ti ti-x me-1" aria-hidden="true"></i>Fechar'
            : '<i class="ti ti-x me-1" aria-hidden="true"></i>Cancelar';
        bootstrap.Modal.getOrCreateInstance(modal).show();
    }, true);

    // ---------------- modais AJAX (modelo de modais: {success, html}) ----------------
    // Botões com data-sf-modal="<url>" (e opcional data-sf-modal-tamanho="lg|xl|xxl") abrem o modal comum.
    // Resposta {success: false, html} mostra o conteúdo; {success: true} recarrega a página;
    // {success: true, seguinte: "<url>"} carrega esse endereço no mesmo modal (fluxos em vários passos).
    let modalAjax, conteudoAjax;
    const csrf = () => (document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/) || [])[1] || '';

    function prepararCampos(raiz) {
        if (window.jQuery && jQuery.fn.select2) {
            jQuery(raiz).find('select.js-pesquisa, .js-pesquisa select').each(function () {
                jQuery(this).select2({width: '100%', dropdownParent: jQuery(modalAjax), placeholder: 'Escolher…', allowClear: !this.multiple && !this.required});
            });
        }
        if (window.GesruCalendario) GesruCalendario.inicializar(raiz.querySelectorAll('input.js-data, .js-data input'), {dateFormat: 'd/m/Y'});
    }

    function criarModalAjax() {
        const el = document.createElement('div');
        el.className = 'modal fade unidade-popup';  // mesmos estilos dos modais da página (cabeçalho, select2)
        el.tabIndex = -1;
        el.setAttribute('aria-hidden', 'true');
        el.innerHTML = '<div class="modal-dialog modal-dialog-centered modal-dialog-scrollable"><div class="modal-content"></div></div>';
        if (!document.getElementById('sf-modal-estilos')) {
            const estilo = document.createElement('style');
            estilo.id = 'sf-modal-estilos';
            estilo.textContent = '@media (min-width: 1200px) { .modal-dialog.sf-modal-xxl { max-width: min(1560px, 96vw); } }'
                // conteúdo envolvido num <form>/<div>: manter cabeçalho e rodapé fixos e o corpo com scroll (modal-dialog-scrollable)
                + '.modal-dialog-scrollable .modal-content > form, .modal-dialog-scrollable .modal-content > div { display: flex; flex-direction: column; min-height: 0; max-height: 100%; overflow: hidden; }'
                + '.modal-dialog-scrollable .modal-content > form > .modal-body, .modal-dialog-scrollable .modal-content > div > .modal-body { overflow-y: auto; }';
            document.head.appendChild(estilo);
        }
        document.body.appendChild(el);
        conteudoAjax = el.querySelector('.modal-content');
        conteudoAjax.addEventListener('submit', async evento => {
            const form = evento.target.closest('form');
            if (!form) return;
            evento.preventDefault();
            const submeter = form.querySelector('button[type="submit"]');
            if (submeter) submeter.disabled = true;
            try {
                const resposta = await fetch(form.action, {method: 'POST', body: new FormData(form), headers: {'X-CSRFToken': csrf(), 'X-Requested-With': 'XMLHttpRequest'}});
                tratar(await resposta.json());
            } catch (erro) {
                alert('Não foi possível guardar.');
                if (submeter && submeter.isConnected) submeter.disabled = false;
            }
        });
        // ligações dentro do modal que carregam outro passo (ex.: editar/apagar um formador)
        conteudoAjax.addEventListener('click', evento => {
            const ligacao = evento.target.closest('[data-sf-modal-passo]');
            if (!ligacao) return;
            evento.preventDefault();
            carregar(ligacao.dataset.sfModalPasso);
        });
        el.addEventListener('hidden.bs.modal', () => { if (el.dataset.recarregar) location.reload(); });
        return el;
    }

    function tratar(dados) {
        if (dados.success && dados.seguinte) { modalAjax.dataset.recarregar = '1'; carregar(dados.seguinte); return; }
        if (dados.success) { location.reload(); return; }
        if (dados.html) { conteudoAjax.innerHTML = dados.html; prepararCampos(conteudoAjax); return; }
        alert(dados.message || 'Não foi possível guardar.');
        const submeter = conteudoAjax.querySelector('button[type="submit"]');
        if (submeter) submeter.disabled = false;
    }

    async function carregar(url) {
        conteudoAjax.innerHTML = '<div class="modal-body text-center text-muted py-4 small"><span class="spinner-border spinner-border-sm me-1"></span>A carregar…</div>';
        try {
            const resposta = await fetch(url, {headers: {'X-Requested-With': 'XMLHttpRequest'}});
            tratar(await resposta.json());
        } catch (erro) {
            conteudoAjax.innerHTML = '<div class="modal-body"><div class="alert alert-danger py-2 mb-0">Não foi possível abrir.</div></div>';
        }
    }

    document.addEventListener('click', evento => {
        const botao = evento.target.closest('[data-sf-modal]');
        if (!botao) return;
        evento.preventDefault();
        modalAjax = modalAjax || criarModalAjax();
        delete modalAjax.dataset.recarregar;
        const dialogo = modalAjax.querySelector('.modal-dialog');
        dialogo.classList.remove('modal-lg', 'modal-xl', 'sf-modal-xxl');
        const tamanho = botao.dataset.sfModalTamanho;
        if (tamanho === 'xxl') dialogo.classList.add('modal-xl', 'sf-modal-xxl');  // mais largo que o xl (formulários extensos)
        else if (tamanho) dialogo.classList.add('modal-' + tamanho);
        bootstrap.Modal.getOrCreateInstance(modalAjax).show();
        carregar(botao.dataset.sfModal);
    });

    document.addEventListener('DOMContentLoaded', () => document.querySelectorAll('[data-sf-pesquisa]').forEach(iniciarPesquisa));
})();
