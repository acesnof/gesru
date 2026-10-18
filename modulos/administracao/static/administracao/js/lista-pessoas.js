(function () {
    'use strict';
    var tabela = document.getElementById('pvTabelaPessoasVinculadasRapida');
    if (!tabela || !tabela.classList.contains('pv-lista-normal')) return;
    var pesquisa = document.getElementById('pvPesquisaRapida');
    var contador = document.getElementById('pvPesquisaRapidaContador');
    var temporizador, controlador;
    var versao = 0;

    async function carregar() {
        clearTimeout(temporizador);
        if (controlador) controlador.abort();
        controlador = new AbortController();
        var atual = ++versao;
        var params = new URLSearchParams({q: pesquisa.value.trim()});
        tabela.setAttribute('aria-busy', 'true');
        contador.textContent = 'A carregar…';
        try {
            var resposta = await fetch(location.pathname + '?' + params, {
                credentials: 'same-origin', signal: controlador.signal,
                headers: {'X-Requested-With': 'XMLHttpRequest'}
            });
            if (resposta.redirected) throw new Error('A sessão expirou ou não tem permissão. Atualize a página.');
            if (!resposta.ok || !(resposta.headers.get('Content-Type') || '').includes('application/json')) {
                throw new Error('Não foi possível carregar a lista. Tente novamente.');
            }
            var dados = await resposta.json();
            if (atual !== versao) return;
            tabela.querySelector('tbody').innerHTML = dados.html;
            document.getElementById('pvTotalFiltrado').textContent = dados.total_filtrado;
            document.getElementById('pvTotalPessoas').textContent = dados.total;
            contador.textContent = dados.total_filtrado + ' resultados (' + dados.total + ' pessoas no total).';
        } catch (falha) {
            if (atual === versao && falha.name !== 'AbortError') contador.textContent = falha.message;
        } finally {
            if (atual === versao) tabela.setAttribute('aria-busy', 'false');
        }
    }

    function agendar() {
        clearTimeout(temporizador);
        if (controlador) controlador.abort();
        versao++;
        tabela.setAttribute('aria-busy', 'true');
        temporizador = setTimeout(carregar, 300);
    }
    pesquisa.addEventListener('input', agendar);
    pesquisa.addEventListener('search', agendar);
    document.getElementById('pvLimparPesquisaRapida').addEventListener('click', function () {
        pesquisa.value = ''; carregar(); pesquisa.focus();
    });
    tabela.addEventListener('pv:registo-guardado', function (event) {
        document.getElementById('pvResultadoLista').textContent = event.detail.mensagem;
        carregar();
    });
    contador.textContent = document.getElementById('pvTotalFiltrado').textContent.trim() + ' resultados.';
})();
