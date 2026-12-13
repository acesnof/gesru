// Parque Informático — comportamentos comuns das páginas (modelo da casa).
//  - Modais AJAX: [data-pi-modal="<url>"] (+ data-pi-modal-tamanho="lg|xl"). Respostas JSON {success, html} / {success: false, message}.
//    Com sucesso o modal fecha e a página chama PI.recarregar() (por omissão recarrega a tabela, sem perder filtros).
//  - Tabelas por AJAX: PI.tabela({...}) com pesquisa, filtros por coluna (select[data-pi-coluna]), filtros da barra
//    (select[data-pi-filtro] comparado com tr.dataset), «Limpar filtros» e contagem de registos.
//  - Seleção de linhas: PI.selecao(contentor) com checkboxes [data-pi-sel] e botões [data-pi-sel-acao="<url>"] (abrem o modal com ?ids=).
(function () {
    'use strict';
    if (window.PI) return;

    const csrf = () => decodeURIComponent((document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/) || [])[1] || '');
    const normalizar = texto => (texto || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ').trim().toLowerCase();
    const textoCelula = celula => (celula ? (celula.dataset.piValor ?? celula.textContent) : '').replace(/\s+/g, ' ').trim();
    const $ = window.jQuery;

    const PI = {recarregar: () => window.location.reload()};
    window.PI = PI;

    // ------------------------------------------------------------------ modal
    let modalEl, conteudo, visivel;

    function criarModal() {
        modalEl = document.createElement('div');
        modalEl.className = 'modal fade';
        modalEl.tabIndex = -1;
        modalEl.setAttribute('aria-hidden', 'true');
        modalEl.innerHTML = '<div class="modal-dialog modal-dialog-centered modal-dialog-scrollable"><div class="modal-content"></div></div>';
        document.body.appendChild(modalEl);
        conteudo = modalEl.querySelector('.modal-content');

        conteudo.addEventListener('submit', async evento => {
            const form = evento.target.closest('form');
            if (!form || form.hasAttribute('data-pi-normal')) return;
            evento.preventDefault();
            const confirmar = form.querySelector('[data-pi-confirmar]:checked');
            if (confirmar && !window.confirm(confirmar.dataset.piConfirmar)) return;
            const botoes = [...form.querySelectorAll('button[type="submit"]')];
            botoes.forEach(b => { b.disabled = true; });
            try {
                const resposta = await fetch(form.action, {
                    method: 'POST', body: new FormData(form),
                    headers: {'X-CSRFToken': csrf(), 'X-Requested-With': 'XMLHttpRequest'},
                });
                await tratar(await resposta.json());
            } catch (erro) {
                mostrarErro('Não foi possível guardar. Tente novamente.');
            } finally {
                botoes.forEach(b => { if (b.isConnected) b.disabled = false; });
            }
        });

        // ligações dentro do modal que abrem outro passo no mesmo modal
        conteudo.addEventListener('click', evento => {
            const passo = evento.target.closest('[data-pi-modal-passo]');
            if (!passo) return;
            evento.preventDefault();
            carregar(passo.dataset.piModalPasso);
        });
        return modalEl;
    }

    function preparar(raiz) {
        if ($ && $.fn.select2) {
            $(raiz).find('select.select2').each(function () {
                const $campo = $(this);
                if ($campo.data('select2')) $campo.select2('destroy');
                $campo.select2({
                    width: '100%', dropdownParent: $(modalEl),
                    placeholder: this.dataset.placeholder || 'Escolher…',
                    allowClear: !this.multiple, closeOnSelect: !this.multiple,
                });
            });
        }
        raiz.querySelectorAll('[data-pi-se-estado]').length && alternarPorEstado(raiz);
        raiz.dispatchEvent(new CustomEvent('pi:modal-pronto', {bubbles: true}));
    }

    function mostrarErro(mensagem) {
        let caixa = conteudo.querySelector('[data-pi-erro]');
        if (!caixa) {
            caixa = document.createElement('div');
            caixa.className = 'alert alert-danger py-2 small mb-3';
            caixa.setAttribute('role', 'alert');
            caixa.dataset.piErro = '';
            (conteudo.querySelector('.modal-body') || conteudo).prepend(caixa);
        }
        caixa.textContent = mensagem;
        caixa.scrollIntoView({block: 'nearest'});
    }

    async function tratar(dados) {
        if (dados.success && dados.abrir) { window.location.href = dados.abrir; return; }  // ex.: ticket acabado de criar
        if (dados.success) {
            bootstrap.Modal.getOrCreateInstance(modalEl).hide();
            PI.recarregar();
            return;
        }
        if (dados.html) {
            await visivel;  // modais.js só formata conteúdo de modais já visíveis
            conteudo.innerHTML = dados.html;
            preparar(conteudo);
            return;
        }
        mostrarErro(dados.message || 'Não foi possível concluir a operação.');
    }

    async function carregar(url) {
        conteudo.innerHTML = '<div class="modal-body text-center text-muted py-4 small"><span class="spinner-border spinner-border-sm me-1"></span>A carregar…</div>';
        try {
            const resposta = await fetch(url, {headers: {'X-Requested-With': 'XMLHttpRequest'}});
            await tratar(await resposta.json());
        } catch (erro) {
            conteudo.innerHTML = '<div class="modal-header"><h4 class="modal-title">Erro</h4><button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Fechar"></button></div>'
                + '<div class="modal-body"><p class="mb-0">Não foi possível abrir. Tente novamente.</p></div>';
        }
    }

    PI.abrir = function (url, tamanho) {
        if (!modalEl) criarModal();
        const dialogo = modalEl.querySelector('.modal-dialog');
        dialogo.classList.remove('modal-sm', 'modal-lg', 'modal-xl');
        if (tamanho) dialogo.classList.add('modal-' + tamanho);
        const instancia = bootstrap.Modal.getOrCreateInstance(modalEl);
        visivel = modalEl.classList.contains('show') ? Promise.resolve()
            : new Promise(resolver => modalEl.addEventListener('shown.bs.modal', resolver, {once: true}));
        instancia.show();
        carregar(url);
    };
    PI.fechar = () => modalEl && bootstrap.Modal.getOrCreateInstance(modalEl).hide();

    document.addEventListener('click', evento => {
        const botao = evento.target.closest('[data-pi-modal]');
        if (!botao || botao.disabled) return;
        evento.preventDefault();
        PI.abrir(botao.dataset.piModal, botao.dataset.piModalTamanho);
    });

    // blocos do formulário de manutenção que dependem do estado escolhido
    function alternarPorEstado(raiz) {
        const campo = raiz.querySelector('select[name="estado"]');
        const estado = campo ? campo.value : (raiz.querySelector('[data-pi-estado-fixo]')?.dataset.piEstadoFixo || '');
        raiz.querySelectorAll('[data-pi-se-estado]').forEach(bloco => {
            bloco.hidden = !bloco.dataset.piSeEstado.split(',').includes(estado);
        });
    }
    document.addEventListener('change', evento => {
        if (evento.target.matches('.modal select[name="estado"]')) alternarPorEstado(evento.target.closest('.modal-content'));
    });

    // ------------------------------------------------------------------ tabela
    PI.tabela = function (opcoes) {
        const contentor = document.querySelector(opcoes.contentor);
        const pesquisa = document.querySelector(opcoes.pesquisa);
        const contador = document.querySelector(opcoes.contador);
        const filtrosBarra = [...document.querySelectorAll(opcoes.filtros || '[data-pi-filtro]')];  // filtros: seletor próprio quando há várias tabelas
        const memoria = {};  // valores escolhidos nos filtros por coluna (sobrevivem ao recarregar a tabela)
        let pedido = 0;

        const linhas = () => [...contentor.querySelectorAll('tbody tr[data-pi-linha]')];

        function montarFiltrosColuna() {
            if (!($ && $.fn.select2)) return;
            contentor.querySelectorAll('select[data-pi-coluna]').forEach(select => {
                const coluna = Number(select.dataset.piColuna);
                // ordem das opções: data-pi-ordem da célula (se existir), senão alfabética
                const ordem = new Map();
                linhas().forEach(l => {
                    const celula = l.cells[coluna], valor = textoCelula(celula);
                    if (valor && !ordem.has(valor)) ordem.set(valor, (celula.dataset.piOrdem || '').trim());
                });
                const valores = new Set(ordem.keys());
                select.innerHTML = '';
                [...valores].sort((a, b) => ordem.get(a).localeCompare(ordem.get(b), 'en', {numeric: true}) || a.localeCompare(b, 'pt', {numeric: true}))
                    .forEach(v => select.add(new Option(v, v)));
                const $s = $(select);
                $s.val((memoria[coluna] || []).filter(v => valores.has(v)));
                $s.select2({placeholder: 'Filtrar…', width: '100%', allowClear: true, closeOnSelect: false, dropdownAutoWidth: true});
                $s.on('change', () => { memoria[coluna] = $s.val() || []; aplicar(); });
            });
        }

        function aplicar() {
            const termo = normalizar(pesquisa?.value);
            const colunas = Object.entries(memoria).filter(([, v]) => v.length);
            const barra = filtrosBarra.filter(f => f.value).map(f => [f.dataset.piFiltro, f.value]);
            let total = 0;
            for (const linha of linhas()) {
                linha.dataset.piTexto ??= normalizar(linha.textContent);
                const mostrar = (!termo || linha.dataset.piTexto.includes(termo))
                    && colunas.every(([c, v]) => v.includes(textoCelula(linha.cells[c])))
                    && barra.every(([chave, valor]) => (linha.dataset[chave] || '').split(' ').includes(valor));
                linha.hidden = !mostrar;
                if (mostrar) total += 1;
            }
            const vazio = contentor.querySelector('[data-pi-sem-resultados]');
            if (vazio) vazio.hidden = total > 0 || !linhas().length;
            if (contador) contador.textContent = total;
            opcoes.aoAplicar && opcoes.aoAplicar(total);
        }

        async function carregar() {
            const meu = ++pedido;
            contentor.setAttribute('aria-busy', 'true');
            try {
                const resposta = await fetch(opcoes.url(), {headers: {'X-Requested-With': 'XMLHttpRequest'}});
                const dados = await resposta.json();
                if (meu !== pedido) return;
                contentor.innerHTML = dados.html;
                montarFiltrosColuna();
                aplicar();
                opcoes.depois && opcoes.depois();
            } catch (erro) {
                contentor.innerHTML = '<div class="pi-vazio"><i class="ti ti-alert-triangle" aria-hidden="true"></i>Não foi possível carregar a tabela.</div>';
            } finally {
                contentor.removeAttribute('aria-busy');
            }
        }

        pesquisa?.addEventListener('input', aplicar);
        filtrosBarra.forEach(f => f.addEventListener('change', aplicar));
        document.querySelector(opcoes.limpar)?.addEventListener('click', () => {
            if (pesquisa) pesquisa.value = '';
            filtrosBarra.forEach(f => { f.value = ''; });
            Object.keys(memoria).forEach(k => delete memoria[k]);
            if ($) $(contentor).find('select[data-pi-coluna]').val(null).trigger('change.select2');
            aplicar();
            opcoes.aoLimpar && opcoes.aoLimpar();
            pesquisa?.focus();
        });

        PI.recarregar = carregar;
        return {carregar, aplicar, linhas, filtros: filtrosBarra};
    };

    // ------------------------------------------------------------------ seleção de linhas
    PI.selecao = function (seletorContentor) {
        const contentor = document.querySelector(seletorContentor);
        const caixa = linha => linha.querySelector('input[data-pi-sel]:not(:disabled)');
        const linhas = () => [...contentor.querySelectorAll('tbody tr[data-pi-linha]')].filter(caixa);
        const ids = () => linhas().filter(l => caixa(l).checked).map(l => caixa(l).value);
        // botões com data-pi-sel-filtro="x" só levam as linhas com data-pi-sel-x (ex.: «Atribuir vários» só o material livre)
        const idsPara = botao => {
            const filtro = botao.dataset.piSelFiltro;
            return linhas().map(caixa).filter(c => c.checked && (!filtro || c.hasAttribute('data-pi-sel-' + filtro))).map(c => c.value);
        };

        function atualizar() {
            const todas = linhas();
            todas.forEach(l => {
                if (l.hidden) caixa(l).checked = false;  // linhas escondidas pelos filtros deixam de contar
                l.classList.toggle('table-active', caixa(l).checked);
            });
            const n = ids().length;
            document.querySelectorAll('[data-pi-sel-contador]').forEach(c => { if (!c.closest('[data-pi-sel-acao]')) c.textContent = n; });
            document.querySelectorAll('[data-pi-sel-acao]').forEach(b => {
                const nb = idsPara(b).length;
                b.disabled = !nb;
                b.querySelectorAll('[data-pi-sel-contador]').forEach(c => { c.textContent = nb; });
            });
            const geral = contentor.querySelector('[data-pi-sel-todas]');
            if (geral) {
                const visiveis = todas.filter(l => !l.hidden);
                const marcadas = visiveis.filter(l => caixa(l).checked).length;
                geral.checked = !!visiveis.length && marcadas === visiveis.length;
                geral.indeterminate = marcadas > 0 && marcadas < visiveis.length;
            }
        }

        contentor.addEventListener('change', evento => {
            if (evento.target.matches('[data-pi-sel-todas]')) {
                linhas().filter(l => !l.hidden).forEach(l => { caixa(l).checked = evento.target.checked; });
            } else if (!evento.target.matches('[data-pi-sel]')) return;
            atualizar();
        });
        // clicar na linha também seleciona (exceto em botões, ligações e campos)
        contentor.addEventListener('click', evento => {
            if (evento.target.closest('a, button, input, select, label, .select2')) return;
            const linha = evento.target.closest('tbody tr[data-pi-linha]');
            if (!linha || !caixa(linha)) return;
            caixa(linha).checked = !caixa(linha).checked;
            atualizar();
        });
        document.addEventListener('click', evento => {
            const botao = evento.target.closest('[data-pi-sel-acao]');
            const escolhidos = botao ? idsPara(botao) : [];
            if (!escolhidos.length) return;
            const url = botao.dataset.piSelAcao;
            const parametro = botao.dataset.piSelParam || 'ids';
            PI.abrir(url + (url.includes('?') ? '&' : '?') + parametro + '=' + escolhidos.join(','), botao.dataset.piModalTamanho);
        });
        return {atualizar, ids};
    };

    // ------------------------------------------------------------------ guias de entrega (dentro do modal)
    document.addEventListener('click', evento => {
        // editar guia: remover material
        const remover = evento.target.closest('[data-pi-guia-remover]');
        if (remover) {
            const linha = remover.closest('tr');
            const form = linha.closest('form');
            form.querySelector('[data-pi-guia-ocultos]').append(Object.assign(document.createElement('input'), {type: 'hidden', name: 'remover_ids[]', value: linha.dataset.distId}));
            linha.remove();
            form.querySelector('[data-pi-guia-vazio]').hidden = !!form.querySelector('tr[data-dist-id]');
            return;
        }
        // editar guia: adicionar material
        const adicionar = evento.target.closest('[data-pi-guia-adicionar]');
        if (adicionar) {
            const form = adicionar.closest('form');
            const select = form.querySelector('[data-pi-guia-elegiveis]');
            const opcao = select.selectedOptions[0];
            if (!opcao || !opcao.value || form.querySelector(`tr[data-dist-id="${opcao.value}"]`)) return;
            form.querySelector('[data-pi-guia-ocultos]').append(Object.assign(document.createElement('input'), {type: 'hidden', name: 'adicionar_ids[]', value: opcao.value}));
            const linha = document.createElement('tr');
            linha.dataset.distId = opcao.value;
            linha.innerHTML = '<td></td><td class="text-muted"></td><td class="text-end"><button type="button" class="btn btn-soft-danger btn-icon btn-sm" data-pi-guia-remover title="Remover da guia" aria-label="Remover da guia"><i class="ti ti-x" aria-hidden="true"></i></button></td>';
            linha.cells[0].textContent = opcao.textContent.trim();
            linha.cells[1].textContent = opcao.dataset.local || '—';
            form.querySelector('[data-pi-guia-itens]').append(linha);
            form.querySelector('[data-pi-guia-vazio]').hidden = true;
            opcao.remove();
            if ($) $(select).val(null).trigger('change');
            return;
        }
        // gerar guia de entrega: abre a impressão num separador novo
        const gerar = evento.target.closest('[data-pi-guia-gerar]');
        if (gerar) {
            const raiz = gerar.closest('.modal-content');
            const ids = [...raiz.querySelectorAll('input[data-pi-guia-linha]:checked')].map(c => c.value);
            const erro = raiz.querySelector('[data-pi-guia-msg]');
            const numero = raiz.querySelector('#pi-numero-guia').value.trim();
            erro.textContent = !ids.length ? 'Selecione pelo menos um material.' : !numero ? 'Indique o número da guia.' : '';
            erro.hidden = !erro.textContent;
            if (erro.textContent) return;
            const form = Object.assign(document.createElement('form'), {method: 'POST', action: gerar.dataset.piGuiaGerar, target: '_blank'});
            form.hidden = true;
            for (const [nome, valor] of [['csrfmiddlewaretoken', csrf()], ['ids', ids.join(',')], ['numero_guia', numero]]) {
                form.append(Object.assign(document.createElement('input'), {type: 'hidden', name: nome, value: valor}));
            }
            document.body.append(form);
            form.submit();
            form.remove();
            PI.fechar();
            setTimeout(() => PI.recarregar(), 400);
        }
    });

    document.addEventListener('change', evento => {
        const alvo = evento.target;
        // gerar guia: selecionar todos
        if (alvo.matches('[data-pi-guia-todas], [data-pi-exec-todos]')) {
            alvo.closest('table').querySelectorAll('input[data-pi-guia-linha]:not(:disabled)').forEach(c => { c.checked = alvo.checked; c.closest('tr').classList.toggle('table-active', alvo.checked); });
        } else if (alvo.matches('input[data-pi-guia-linha]')) {
            alvo.closest('tr').classList.toggle('table-active', alvo.checked);
        }
        // editar guia: «Eliminar distribuição» só com «Arquivar» marcado
        if (alvo.matches('.modal input[name="arquivado"]')) {
            const form = alvo.closest('form');
            const eliminar = form.querySelector('input[name="eliminar_distribuicao"]');
            eliminar.disabled = !alvo.checked;
            if (!alvo.checked) eliminar.checked = false;
            form.querySelector('[data-pi-aviso-arquivo]').hidden = !alvo.checked;
        }
    });
    // gerar guia: clicar na linha marca a checkbox
    document.addEventListener('click', evento => {
        const linha = evento.target.closest('.modal tr[data-pi-guia-tr]');
        if (!linha || evento.target.closest('input, a, button, label')) return;
        const caixa = linha.querySelector('input[data-pi-guia-linha]:not(:disabled)');
        if (!caixa) return;
        caixa.checked = !caixa.checked;
        caixa.dispatchEvent(new Event('change', {bubbles: true}));
    });
})();
