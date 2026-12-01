(function () {
    'use strict';
    var tabela = document.getElementById('pvTabelaPessoasVinculadasRapida');
    var modal = document.getElementById('pvModalEdicao');
    if (!tabela || !modal) return;
    var carregamento;
    var cadeia;
    var versao = 0;
    var versaoCadeia = 0;
    var guardando = false;
    var cadeiaPronta = true;

    async function ler(resposta) {
        if (resposta.redirected) throw new Error('A sessão expirou ou não tem permissão. Atualize a página.');
        if (!(resposta.headers.get('Content-Type') || '').includes('application/json')) {
            throw new Error('Não foi possível concluir o pedido (HTTP ' + resposta.status + '). Tente novamente.');
        }
        var dados = await resposta.json();
        if (!resposta.ok && resposta.status !== 422) throw new Error(dados.erro || 'Não foi possível concluir o pedido.');
        return dados;
    }

    function fechar() {
        if (guardando) return;
        versao++;
        versaoCadeia++;
        if (carregamento) carregamento.abort();
        if (cadeia) cadeia.abort();
        modal.close();
    }

    function mensagem(texto) {
        var alerta = modal.querySelector('[data-pv-edicao-erro]');
        if (alerta) { alerta.hidden = false; alerta.textContent = texto; }
    }

    function focarErro() {
        var campo = modal.querySelector('.pv-ed-invalid input, .pv-ed-invalid select, .pv-ed-invalid textarea');
        if (campo) campo.focus();
        else {
            var body = modal.querySelector('.pv-ed-body');
            if (body) body.scrollTop = 0;
        }
    }

    function estadoFormulario() {
        var botao = modal.querySelector('[type="submit"]');
        if (botao) botao.disabled = guardando || !cadeiaPronta;
        var apagar = modal.querySelector('[data-pv-apagar-submit]');
        if (apagar) {
            var confirmacoes = Array.from(modal.querySelectorAll('input[type="checkbox"]'));
            var confirmado = confirmacoes.length === 3 && confirmacoes.every(function (campo) { return campo.checked; });
            apagar.hidden = !confirmado;
            apagar.disabled = guardando || !confirmado;
        }
        var body = modal.querySelector('.pv-ed-body');
        if (body) body.inert = guardando;
        modal.querySelectorAll('[data-pv-edicao-fechar]').forEach(function (botao) { botao.disabled = guardando; });
    }

    function atualizarColocacao(form) {
        var subunidade = form.querySelector('[name="pv-edicao-subunidade"]');
        if (!subunidade || !subunidade.options) return;
        var opcao = subunidade.options[subunidade.selectedIndex];
        var abreviatura = opcao ? (opcao.dataset.abreviatura || '') : '';
        var temOrganico = false;
        form.querySelectorAll('[data-pv-colocacao-subunidades]').forEach(function (campo) {
            var mostrar = campo.dataset.pvColocacaoSubunidades.split('|').includes(abreviatura);
            campo.closest('.pv-ed-field').hidden = !mostrar;
            campo.disabled = !mostrar;
            temOrganico = temOrganico || mostrar;
        });
        var organico = form.querySelector('[data-pv-colocacao-secao="organico"]');
        if (organico) organico.hidden = !temOrganico;
        var batalhao = form.querySelector('[data-pv-colocacao-secao="batalhao"]');
        if (batalhao) {
            var mostrarBatalhao = ['BTm/CCS', 'BTm/CTm', 'BTm/CTmAp'].includes(abreviatura);
            batalhao.hidden = !mostrarBatalhao;
            batalhao.querySelectorAll('input').forEach(function (campo) { campo.disabled = !mostrarBatalhao; });
        }
    }

    function preparar(html) {
        modal.innerHTML = html;
        cadeiaPronta = true;
        atualizarColocacao(modal.querySelector('[data-pv-edicao-form]'));
        atualizarPermissoes();
        estadoFormulario();
    }

    function atualizarPermissoes() {
        var pesquisa = modal.querySelector('[data-pv-perm-search]');
        if (!pesquisa) return;
        var normalizar = function (texto) { return texto.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
        var termo = normalizar(pesquisa.value);
        var total = 0;
        modal.querySelectorAll('[data-pv-perm-item]').forEach(function (item) {
            item.hidden = !normalizar(item.dataset.search).includes(termo);
            if (item.querySelector('input').checked) total++;
        });
        modal.querySelectorAll('[data-pv-perm-section]').forEach(function (secao) {
            secao.hidden = !Array.from(secao.querySelectorAll('[data-pv-perm-item]')).some(function (item) { return !item.hidden; });
        });
        modal.querySelector('[data-pv-perm-count]').textContent = total + ' grupos selecionados';
    }

    tabela.addEventListener('click', async function (event) {
        var botao = event.target.closest('[data-pv-editar-url]');
        if (!botao || tabela.getAttribute('aria-busy') === 'true' || guardando) return;
        if (carregamento) carregamento.abort();
        carregamento = new AbortController();
        var atual = ++versao;
        modal.innerHTML = '<header class="pv-ed-header"><h2 id="pvEdicaoTitulo"></h2><button type="button" class="pv-ed-close" data-pv-edicao-fechar aria-label="Fechar">×</button></header><div class="pv-ed-loading" role="status">A carregar o formulário…</div>';
        modal.querySelector('#pvEdicaoTitulo').textContent = botao.dataset.pvEditarTitulo;
        modal.showModal();
        try {
            var resposta = await fetch(botao.dataset.pvEditarUrl, {
                credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}, signal: carregamento.signal
            });
            var dados = await ler(resposta);
            if (atual === versao) preparar(dados.html);
        } catch (falha) {
            if (atual === versao && falha.name !== 'AbortError') modal.querySelector('.pv-ed-loading').textContent = falha.message;
        }
    });

    modal.addEventListener('click', function (event) {
        if (event.target.closest('[data-pv-edicao-fechar]')) fechar();
        if (guardando) return;
        var cadeado = event.target.closest('[data-pv-nim-lock]');
        if (cadeado) {
            var nim = modal.querySelector('[name="pv-conta-username"]');
            var desbloquear = modal.querySelector('[name="pv-conta-desbloquear_nim"]');
            var abrir = nim.disabled;
            if (!abrir) nim.value = nim.getAttribute('data-pv-nim-original');
            nim.disabled = !abrir;
            desbloquear.value = abrir ? '1' : '';
            cadeado.setAttribute('aria-pressed', String(abrir));
            var descricao = abrir ? 'Bloquear NIM e repor o valor original' : 'Desbloquear NIM';
            cadeado.setAttribute('aria-label', descricao);
            cadeado.title = descricao;
            cadeado.querySelector('i').className = 'ti ' + (abrir ? 'ti-lock-open' : 'ti-lock');
            if (abrir) nim.focus();
            return;
        }
        var navegar = event.target.closest('[data-pv-perm-nav]');
        if (navegar) modal.querySelector('#' + navegar.dataset.pvPermNav).scrollIntoView({behavior: 'smooth', block: 'start'});
        var botao = event.target.closest('[data-pv-perm-action]');
        if (!botao) return;
        var acao = botao.dataset.pvPermAction;
        var contexto = acao.startsWith('section-') ? botao.closest('[data-pv-perm-section]') : modal;
        contexto.querySelectorAll('[data-pv-perm-item]').forEach(function (item) {
            if (!acao.startsWith('all-') && item.hidden) return;
            item.querySelector('input').checked = acao.endsWith('-select');
        });
        atualizarPermissoes();
    });
    modal.addEventListener('input', function (event) {
        if (event.target.matches('[data-pv-perm-search]')) atualizarPermissoes();
    });
    modal.addEventListener('cancel', function (event) { event.preventDefault(); fechar(); });

    modal.addEventListener('change', async function (event) {
        var form = modal.querySelector('[data-pv-edicao-form]');
        if (!form || guardando) return;
        estadoFormulario();
        atualizarPermissoes();
        atualizarColocacao(form);
        var dependentes = Array.from(form.querySelectorAll('[data-pv-chain-parent]'));
        if (!dependentes.some(function (campo) { return campo.dataset.pvChainParent === event.target.name; })) return;
        var alterados = new Set([event.target.name]);
        var mudou = true;
        while (mudou) {
            mudou = false;
            dependentes.forEach(function (campo) {
                if (alterados.has(campo.dataset.pvChainParent) && !alterados.has(campo.name)) {
                    campo.value = '';
                    alterados.add(campo.name);
                    mudou = true;
                }
            });
        }
        var params = new URLSearchParams();
        params.set('dependencias', '1');
        form.querySelectorAll('select').forEach(function (campo) { params.set(campo.name, campo.value); });
        if (cadeia) cadeia.abort();
        cadeia = new AbortController();
        var atual = ++versaoCadeia;
        cadeiaPronta = false;
        dependentes.forEach(function (campo) { campo.disabled = true; });
        form.querySelector('[data-pv-edicao-estado]').textContent = 'A atualizar as opções dependentes…';
        estadoFormulario();
        try {
            var resposta = await fetch(form.action + '?' + params, {
                credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}, signal: cadeia.signal
            });
            var dados = await ler(resposta);
            if (atual !== versaoCadeia) return;
            Object.keys(dados.campos).forEach(function (nome) {
                var campo = form.elements.namedItem(nome);
                if (!campo) return;
                var opcoes = dados.campos[nome];
                campo.replaceChildren(new Option('---------', ''));
                opcoes.options.forEach(function (opcao) {
                    var option = new Option(opcao.label, opcao.value);
                    option.dataset.abreviatura = opcao.abreviatura || '';
                    campo.add(option);
                });
                campo.value = opcoes.value;
            });
            cadeiaPronta = true;
            form.querySelector('[data-pv-edicao-estado]').textContent = 'Opções atualizadas.';
        } catch (falha) {
            if (atual === versaoCadeia && falha.name !== 'AbortError') mensagem('Não foi possível atualizar os campos dependentes. Altere novamente o campo de origem ou reabra o modal.');
        } finally {
            if (atual === versaoCadeia) {
                dependentes.forEach(function (campo) { campo.disabled = false; });
                atualizarColocacao(form);
                estadoFormulario();
            }
        }
    });

    modal.addEventListener('submit', async function (event) {
        var form = event.target.closest('[data-pv-edicao-form]');
        if (!form) return;
        event.preventDefault();
        if (guardando || !cadeiaPronta) return;
        var dados = new FormData(form);
        guardando = true;
        estadoFormulario();
        form.querySelector('[data-pv-edicao-estado]').textContent = 'A guardar as alterações…';
        try {
            var resposta = await fetch(form.action, {
                method: 'POST', body: dados, credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}
            });
            var resultado = await ler(resposta);
            if (!resultado.sucesso) {
                preparar(resultado.html);
                focarErro();
                return;
            }
            modal.close();
            if (resultado.redirect) { window.location.assign(resultado.redirect); return; }
            tabela.dispatchEvent(new CustomEvent('pv:registo-guardado', {detail: resultado}));
        } catch (falha) {
            mensagem(falha.message || 'Erro de ligação. Tente novamente.');
        } finally {
            guardando = false;
            estadoFormulario();
        }
    });
})();
