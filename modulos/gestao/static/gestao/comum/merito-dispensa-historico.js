(() => {
    const form = document.getElementById('merito-dispensa-historico-pesquisa');
    const pesquisa = form.elements.q;
    const partes = [
        '#lista_situacoes_diarias_gestao_dias_merito tbody',
        '#merito-dispensa-historico-total',
        '#merito-dispensa-historico-paginacao',
    ];
    let temporizador;
    let pedido;

    pesquisa.addEventListener('input', () => {
        window.clearTimeout(temporizador);
        pedido?.abort();
        temporizador = window.setTimeout(async () => {
            const url = new URL(form.action);
            url.search = '';
            const termo = pesquisa.value.trim();
            if (termo) url.searchParams.set('q', termo);

            const consulta = new AbortController();
            pedido = consulta;
            try {
                const resposta = await fetch(url, {signal: consulta.signal});
                if (!resposta.ok || resposta.redirected) return;
                const pagina = new DOMParser().parseFromString(await resposta.text(), 'text/html');
                const fragmentos = partes.map(seletor => pagina.querySelector(seletor));
                if (consulta.signal.aborted || fragmentos.some(fragmento => !fragmento)) return;
                partes.forEach((seletor, indice) => document.querySelector(seletor).replaceWith(fragmentos[indice]));
                window.history.replaceState(null, '', url);
            } catch {
                // A pesquisa continua disponível com o botão Pesquisar.
            }
        }, 350);
    });
})();
