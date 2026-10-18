(function () {
    'use strict';
    var tabela = document.getElementById('pvTabelaPessoasVinculadasRapida');
    if (!tabela) return;
    var corpo = tabela.querySelector('tbody');
    var pesquisa = document.getElementById('pvPesquisaRapida');
    var contador = document.getElementById('pvPesquisaRapidaContador');
    var todas = document.getElementById('pvSelecionarTodas');
    var selecionarResultados = document.getElementById('pvSelecionarResultados');
    var limparSelecao = document.getElementById('pvLimparSelecao');
    var anterior = document.getElementById('pvPaginaAnterior');
    var seguinte = document.getElementById('pvPaginaSeguinte');
    var info = document.getElementById('pvPaginaInfo');
    var resultado = document.getElementById('pvResultadoMassa');
    var filtros = Array.from(document.querySelectorAll('.pv-quick-search input[type="checkbox"]'));
    var selecionadas = new Set();
    var pagina = JSON.parse(document.getElementById('pvPaginacaoInicial').textContent);
    var ordemAntiguidade = pagina.ordem_antiguidade || '';
    var ordenarAsc = document.getElementById('pvOrdenarAntiguidadeAsc');
    var ordenarDesc = document.getElementById('pvOrdenarAntiguidadeDesc');
    var carregando = false;
    var desatualizada = false;
    var ocupada = false;
    var temporizador;
    var controlador;
    var versao = 0;
    var modal = document.getElementById('pvModalSubunidade');
    var form = document.getElementById('pvFormSubunidade');
    var guardar = document.getElementById('pvGuardarMassa');
    var cancelar = document.getElementById('pvCancelarMassa');
    var erro = document.getElementById('pvErroMassa');
    var modo = 'subunidade';
    var selecaoModal = [];
    var botoes = {
        subunidade: document.getElementById('pvAlterarSubunidade'),
        datas: document.getElementById('pvAlterarDataSubunidade'),
        situacao: document.getElementById('pvAlterarSituacao'),
        antiguidade: document.getElementById('pvAlterarAntiguidade')
    };
    var novaSubunidade = document.getElementById('pvNovaSubunidade');
    var novaSituacao = document.getElementById('pvNovaSituacao');
    var novaAntiguidade = document.getElementById('pvNovaAntiguidade');
    var camposDatas = [];

    function parametros() {
        var params = new URLSearchParams();
        params.set('q', pesquisa.value.trim());
        if (ordemAntiguidade) params.set('ordem_antiguidade', ordemAntiguidade);
        filtros.forEach(function (checkbox) {
            if (checkbox.checked) params.append(checkbox.name, checkbox.name === 'situacoes' ? checkbox.value : '1');
        });
        return params;
    }

    function linhas() { return Array.from(corpo.querySelectorAll('tr[data-pv-row]')); }

    function atualizar() {
        var atuais = linhas();
        var marcadas = 0;
        atuais.forEach(function (linha) {
            var checkbox = linha.querySelector('.pv-selecionar-pessoa');
            checkbox.checked = selecionadas.has(checkbox.value);
            linha.classList.toggle('pv-selecionada', checkbox.checked);
            if (checkbox.checked) marcadas++;
        });
        todas.checked = atuais.length > 0 && marcadas === atuais.length;
        todas.indeterminate = marcadas > 0 && marcadas < atuais.length;
        todas.disabled = carregando || ocupada || desatualizada || atuais.length === 0;
        selecionarResultados.disabled = carregando || ocupada || desatualizada || pagina.total_filtrado === 0;
        limparSelecao.disabled = carregando || ocupada || selecionadas.size === 0;
        Object.values(botoes).forEach(function (botao) {
            botao.disabled = carregando || ocupada || selecionadas.size === 0;
        });
        anterior.disabled = carregando || ocupada || pagina.pagina <= 1;
        seguinte.disabled = carregando || ocupada || pagina.pagina >= pagina.paginas;
        ordenarAsc.disabled = ordenarDesc.disabled = ocupada;
        ordenarAsc.setAttribute('aria-pressed', String(ordemAntiguidade === 'asc'));
        ordenarDesc.setAttribute('aria-pressed', String(ordemAntiguidade === 'desc'));
        document.getElementById('pvAntiguidadeCabecalho').setAttribute('aria-sort',
            ordemAntiguidade === 'asc' ? 'ascending' : ordemAntiguidade === 'desc' ? 'descending' : 'none');
        document.getElementById('pvTotalSelecionadas').textContent = selecionadas.size + ' pessoas selecionadas (entre todas as páginas)';
    }

    function atualizarPaginacao() {
        contador.textContent = pagina.inicio + '–' + pagina.fim + ' de ' + pagina.total_filtrado + ' resultados (' + pagina.total + ' pessoas no total).';
        info.textContent = 'Página ' + pagina.pagina + ' de ' + pagina.paginas;
        document.getElementById('pvTotalFiltrado').textContent = pagina.total_filtrado;
        atualizar();
    }

    async function lerResposta(resposta) {
        if (resposta.redirected) throw new Error('A sessão expirou ou não tem permissão. Atualize a página.');
        if (!(resposta.headers.get('Content-Type') || '').includes('application/json')) {
            throw new Error('O servidor não conseguiu concluir o pedido (HTTP ' + resposta.status + '). Atualize a página ou tente novamente.');
        }
        var dados = await resposta.json();
        if (!resposta.ok) throw new Error(dados.erro || 'Não foi possível concluir o pedido.');
        return dados;
    }

    async function carregar(numero) {
        clearTimeout(temporizador);
        if (controlador) controlador.abort();
        controlador = new AbortController();
        var atual = ++versao;
        var params = parametros();
        params.set('page', numero);
        carregando = true;
        desatualizada = true;
        tabela.setAttribute('aria-busy', 'true');
        contador.textContent = 'A carregar…';
        atualizar();
        try {
            var resposta = await fetch(location.pathname + '?' + params, {
                headers: {'X-Requested-With': 'XMLHttpRequest'},
                credentials: 'same-origin', signal: controlador.signal
            });
            var dados = await lerResposta(resposta);
            if (atual !== versao) return;
            corpo.innerHTML = dados.html;
            pagina = dados;
            desatualizada = false;
            atualizarPaginacao();
        } catch (falha) {
            if (atual === versao && falha.name !== 'AbortError') contador.textContent = falha.message;
        } finally {
            if (atual === versao) {
                carregando = false;
                tabela.setAttribute('aria-busy', 'false');
                atualizar();
            }
        }
    }

    function agendar() {
        clearTimeout(temporizador);
        if (controlador) controlador.abort();
        versao++;
        carregando = true;
        desatualizada = true;
        atualizar();
        temporizador = setTimeout(function () { carregar(1); }, 300);
    }

    pesquisa.addEventListener('input', agendar);
    pesquisa.addEventListener('search', agendar);
    filtros.forEach(function (checkbox) { checkbox.addEventListener('change', function () { carregar(1); }); });
    document.getElementById('pvLimparPesquisaRapida').addEventListener('click', function () {
        pesquisa.value = '';
        carregar(1);
        pesquisa.focus();
    });
    anterior.addEventListener('click', function () { carregar(pagina.pagina - 1); });
    seguinte.addEventListener('click', function () { carregar(pagina.pagina + 1); });
    ordenarAsc.addEventListener('click', function () { ordemAntiguidade = 'asc'; carregar(1); });
    ordenarDesc.addEventListener('click', function () { ordemAntiguidade = 'desc'; carregar(1); });

    corpo.addEventListener('click', function (event) {
        if (carregando || ocupada || desatualizada || event.target.closest('input, a, button, select, textarea, label')) return;
        var linha = event.target.closest('tr[data-pv-row]');
        if (!linha) return;
        var id = linha.querySelector('.pv-selecionar-pessoa').value;
        if (selecionadas.has(id)) selecionadas.delete(id); else selecionadas.add(id);
        atualizar();
    });
    corpo.addEventListener('change', function (event) {
        if (!event.target.matches('.pv-selecionar-pessoa')) return;
        if (!carregando && !ocupada && !desatualizada) {
            if (event.target.checked) selecionadas.add(event.target.value); else selecionadas.delete(event.target.value);
        }
        atualizar();
    });
    todas.addEventListener('change', function () {
        linhas().forEach(function (linha) {
            var id = linha.querySelector('.pv-selecionar-pessoa').value;
            if (todas.checked) selecionadas.add(id); else selecionadas.delete(id);
        });
        atualizar();
    });
    limparSelecao.addEventListener('click', function () { selecionadas.clear(); atualizar(); });
    selecionarResultados.addEventListener('click', async function () {
        if (carregando || ocupada || desatualizada) return;
        var params = parametros();
        params.set('selecionar_todos', '1');
        // Abort this request too if the filters change before it finishes.
        if (controlador) controlador.abort();
        controlador = new AbortController();
        var atual = ++versao;
        carregando = true;
        atualizar();
        try {
            var resposta = await fetch(location.pathname + '?' + params, {
                credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}, signal: controlador.signal
            });
            var dados = await lerResposta(resposta);
            if (atual === versao) dados.ids.forEach(function (id) { selecionadas.add(String(id)); });
        } catch (falha) {
            if (atual === versao && falha.name !== 'AbortError') resultado.textContent = falha.message;
        } finally {
            if (atual === versao) { carregando = false; atualizar(); }
        }
    });

    [['unidade', 'Data Unidade'], ['batalhao', 'Data Batalhão'], ['subunidade', 'Data Subunidade']].forEach(function (campo) {
        var grupo = document.createElement('div');
        grupo.style.marginBottom = '12px';
        var label = document.createElement('label');
        label.htmlFor = 'pvAcaoData_' + campo[0];
        label.textContent = campo[1];
        var acao = document.createElement('select');
        acao.id = label.htmlFor;
        acao.name = 'acao_' + campo[0];
        acao.className = 'form-control';
        [['manter', 'Manter'], ['definir', 'Definir data'], ['limpar', 'Limpar']].forEach(function (opcao) {
            acao.add(new Option(opcao[1], opcao[0]));
        });
        var input = document.createElement('input');
        input.type = 'date';
        input.name = 'data_' + campo[0];
        input.className = 'form-control';
        input.setAttribute('aria-label', campo[1]);
        function atualizarCampo() {
            acao.disabled = modo !== 'datas';
            input.hidden = acao.value !== 'definir';
            input.disabled = modo !== 'datas' || acao.value !== 'definir';
            input.required = !input.disabled;
        }
        acao.addEventListener('change', atualizarCampo);
        camposDatas.push(atualizarCampo);
        grupo.append(label, acao, input);
        document.getElementById('pvOpcoesDatas').appendChild(grupo);
        atualizarCampo();
    });

    var titulos = {subunidade: 'Alterar subunidade', datas: 'Alterar datas de colocação', situacao: 'Alterar Situação Atual', antiguidade: 'Alterar Antiguidade Relativa'};
    Object.keys(botoes).forEach(function (tipo) {
        botoes[tipo].addEventListener('click', function () {
            if (ocupada || carregando || selecionadas.size === 0) return;
            modo = tipo;
            selecaoModal = Array.from(selecionadas);
            form.reset();
            form.action = form.dataset['url' + tipo[0].toUpperCase() + tipo.slice(1)];
            document.getElementById('pvCamposSubunidade').hidden = tipo !== 'subunidade';
            document.getElementById('pvCamposDataSubunidade').hidden = tipo !== 'datas';
            document.getElementById('pvCamposSituacao').hidden = tipo !== 'situacao';
            document.getElementById('pvCamposAntiguidade').hidden = tipo !== 'antiguidade';
            novaSubunidade.disabled = tipo !== 'subunidade';
            novaSituacao.disabled = tipo !== 'situacao';
            novaAntiguidade.disabled = tipo !== 'antiguidade';
            camposDatas.forEach(function (atualizarCampo) { atualizarCampo(); });
            document.getElementById('pvModalSubunidadeTitulo').textContent = titulos[tipo];
            document.getElementById('pvResumoSelecao').textContent = 'Aplicar a ' + selecaoModal.length + ' pessoas selecionadas, incluindo as de outras páginas.';
            erro.textContent = '';
            modal.showModal();
        });
    });
    cancelar.addEventListener('click', function () { if (!ocupada) modal.close(); });
    modal.addEventListener('cancel', function (event) { if (ocupada) event.preventDefault(); });

    function garantirFiltroSituacao(dados) {
        var valor = dados.situacao_id === null ? 'sem-situacao' : String(dados.situacao_id);
        if (filtros.some(function (checkbox) { return checkbox.name === 'situacoes' && checkbox.value === valor; })) return;
        var label = document.createElement('label');
        var checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.name = 'situacoes';
        checkbox.value = valor;
        checkbox.addEventListener('change', function () { carregar(1); });
        label.append(checkbox, document.createTextNode(' ' + dados.situacao));
        document.querySelector('[data-pv-opcoes-situacao]').appendChild(label);
        filtros.push(checkbox);
    }
    tabela.addEventListener('pv:registo-guardado', function (event) {
        if (event.detail.apagada_id) selecionadas.delete(String(event.detail.apagada_id));
        else garantirFiltroSituacao(event.detail);
        resultado.textContent = event.detail.mensagem;
        carregar(pagina.pagina);
    });

    form.addEventListener('submit', async function (event) {
        event.preventDefault();
        if (ocupada || !selecaoModal.length) return;
        var dados = new FormData(form);
        dados.set('pessoas_json', JSON.stringify(selecaoModal));
        ocupada = true;
        guardar.disabled = cancelar.disabled = true;
        erro.textContent = '';
        atualizar();
        try {
            var resposta = await fetch(form.action, {
                method: 'POST', body: dados, credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}
            });
            var respostaDados = await lerResposta(resposta);
            selecaoModal.forEach(function (id) { selecionadas.delete(id); });
            if (modo === 'situacao') garantirFiltroSituacao(respostaDados);
            resultado.textContent = 'Alteração concluída em ' + respostaDados.total + ' pessoas.';
            modal.close();
            await carregar(pagina.pagina);
        } catch (falha) {
            erro.textContent = falha.message || 'Erro de ligação. Tente novamente.';
        } finally {
            ocupada = false;
            guardar.disabled = cancelar.disabled = false;
            atualizar();
        }
    });

    var iniciais = new URLSearchParams(location.search);
    pesquisa.value = iniciais.get('q') || '';
    filtros.forEach(function (checkbox) {
        checkbox.checked = checkbox.name === 'situacoes'
            ? iniciais.getAll('situacoes').includes(checkbox.value)
            : iniciais.get(checkbox.name) === '1';
    });
    atualizarPaginacao();
})();
