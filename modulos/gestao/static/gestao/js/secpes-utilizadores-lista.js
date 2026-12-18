var pessoasSelecionadas = [];
(function () {
    'use strict';
    var tabela = document.getElementById('secpesTabela');
    if (!tabela) return;
    var pesquisa = document.getElementById('secpesPesquisa');
    var todas = document.getElementById('secpesSelecionarTodas');
    var limpar = document.getElementById('secpesLimparSelecao');
    var contador = document.getElementById('secpesContador');
    var paginacao = document.getElementById('secpesPaginacao');
    var botoes = ['btn-editar-situacao-atual', 'btn-editar-colocacao', 'btn-apagar-utilizadores'].map(function (id) {
        return document.getElementById(id);
    }).filter(Boolean);
    var selecionadas = new Set();
    var filtrosGrupo = Array.from(document.querySelectorAll('.js-filtro-grupo'));
    var ativo = (filtrosGrupo.find(function (b) { return b.getAttribute('aria-pressed') === 'true'; }) || {dataset: {}}).dataset.grupo || '';
    var ocupado = false, versao = 0, controlador, temporizador;

    function linhas() { return Array.from(tabela.querySelectorAll('tr[data-pessoa-id]')); }
    function atualizar() {
        var atuais = linhas();
        var marcadas = 0;
        atuais.forEach(function (linha) {
            var checkbox = linha.querySelector('.secpes-selecionar');
            checkbox.checked = selecionadas.has(checkbox.value);
            checkbox.disabled = ocupado;
            linha.classList.toggle('linha-selecionada', checkbox.checked);
            if (checkbox.checked) marcadas++;
        });
        pessoasSelecionadas.splice(0, pessoasSelecionadas.length, ...selecionadas);
        todas.checked = atuais.length > 0 && marcadas === atuais.length;
        todas.indeterminate = marcadas > 0 && marcadas < atuais.length;
        todas.disabled = ocupado || atuais.length === 0;
        limpar.disabled = ocupado || selecionadas.size === 0;
        botoes.forEach(function (botao) { botao.disabled = ocupado || selecionadas.size === 0; });
        document.getElementById('total-selecionados').textContent = selecionadas.size;
    }
    tabela.addEventListener('click', function (event) {
        if (ocupado || event.target.closest('a, button, input, select, textarea, label')) return;
        var linha = event.target.closest('tr[data-pessoa-id]');
        if (!linha) return;
        var id = linha.dataset.pessoaId;
        if (selecionadas.has(id)) selecionadas.delete(id); else selecionadas.add(id);
        atualizar();
    });
    tabela.addEventListener('change', function (event) {
        if (!event.target.matches('.secpes-selecionar') || ocupado) return;
        if (event.target.checked) selecionadas.add(event.target.value); else selecionadas.delete(event.target.value);
        atualizar();
    });
    todas.addEventListener('change', function () {
        if (ocupado) return;
        linhas().forEach(function (linha) {
            var id = linha.dataset.pessoaId;
            if (todas.checked) selecionadas.add(id); else selecionadas.delete(id);
        });
        atualizar();
    });
    limpar.addEventListener('click', function () { selecionadas.clear(); atualizar(); });

    async function carregar(page) {
        clearTimeout(temporizador);
        if (controlador) controlador.abort();
        controlador = new AbortController();
        var atual = ++versao;
        ocupado = true; atualizar();
        tabela.setAttribute('aria-busy', 'true');
        contador.textContent = 'A carregar…';
        var params = new URLSearchParams({q: pesquisa.value.trim(), page: page, grupo: ativo});
        try {
            var response = await fetch(location.pathname + '?' + params, {
                credentials: 'same-origin', signal: controlador.signal, headers: {'X-Requested-With': 'XMLHttpRequest'}
            });
            if (response.redirected || !response.ok || !(response.headers.get('Content-Type') || '').includes('application/json')) {
                throw new Error('Não foi possível carregar a lista. Atualize a página ou tente novamente.');
            }
            var dados = await response.json();
            if (atual !== versao) return;
            tabela.querySelector('tbody').innerHTML = dados.html;
            paginacao.innerHTML = dados.paginacao;
            document.getElementById('secpesTotal').textContent = dados.total;
            contador.textContent = dados.total + ' resultados.';
            ocupado = false;
        } catch (falha) {
            if (atual === versao && falha.name !== 'AbortError') contador.textContent = falha.message;
        } finally {
            if (atual === versao) { tabela.setAttribute('aria-busy', 'false'); atualizar(); }
        }
    }
    function marcar(grupo) {
        filtrosGrupo.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.grupo === grupo ? 'true' : 'false'); });
        return grupo;
    }
    filtrosGrupo.forEach(function (botao) {
        botao.addEventListener('click', function () {
            ativo = marcar(ativo === botao.dataset.grupo ? '' : botao.dataset.grupo);
            selecionadas.clear();
            carregar(1);
        });
    });
    function agendar() {
        clearTimeout(temporizador);
        if (controlador) controlador.abort();
        versao++; ocupado = true; atualizar();
        temporizador = setTimeout(function () { carregar(1); }, 300);
    }
    pesquisa.addEventListener('input', agendar);
    pesquisa.addEventListener('search', agendar);
    document.getElementById('secpesLimparPesquisa').addEventListener('click', function () {
        pesquisa.value = ''; ativo = marcar('');
        carregar(1); pesquisa.focus();
    });
    paginacao.addEventListener('click', function (event) {
        var link = event.target.closest('a');
        if (!link) return;
        event.preventDefault();
        carregar(new URL(link.href, location.href).searchParams.get('page') || 1);
    });
    atualizar();
    contador.textContent = document.getElementById('secpesTotal').textContent.trim() + ' resultados.';
})();
