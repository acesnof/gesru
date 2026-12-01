(() => {
    const pesquisa = document.getElementById('merito-dispensa-pesquisa');
    const limpar = document.getElementById('merito-dispensa-limpar');
    const contador = document.getElementById('merito-dispensa-total');
    const tabela = document.getElementById('lista_situacoes_diarias_gestao_dias_merito');
    const semResultados = document.getElementById('merito-dispensa-sem-resultados');

    const normalizar = texto => texto.toLocaleLowerCase('pt').normalize('NFD').replace(/\p{Diacritic}/gu, '');
    const registos = Array.from(tabela.querySelectorAll('tbody tr[data-href]'), linha => ({
        linha,
        texto: normalizar(linha.textContent),
    }));

    function filtrar() {
        const termos = normalizar(pesquisa.value.trim()).split(/\s+/).filter(Boolean);
        let visiveis = 0;
        for (const {linha, texto} of registos) {
            const corresponde = termos.every(termo => texto.includes(termo));
            linha.hidden = !corresponde;
            if (corresponde) visiveis++;
        }
        contador.textContent = `${visiveis} ${visiveis === 1 ? 'registo' : 'registos'}`;
        semResultados.hidden = !registos.length || visiveis > 0;
    }

    pesquisa.addEventListener('input', filtrar);
    limpar.addEventListener('click', () => {
        pesquisa.value = '';
        filtrar();
        pesquisa.focus();
    });
    filtrar();
})();
