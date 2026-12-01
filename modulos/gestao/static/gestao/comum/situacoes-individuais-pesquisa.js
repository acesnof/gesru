(() => {
    const pesquisa = document.getElementById('situacoes-individuais-pesquisa');
    const limpar = document.getElementById('situacoes-individuais-limpar');
    const total = document.getElementById('situacoes-individuais-total');
    const vazio = document.getElementById('situacoes-individuais-vazio');
    const normalizar = texto => texto.toLocaleLowerCase('pt').normalize('NFD').replace(/\p{Diacritic}/gu, '');
    const registos = Array.from(document.querySelectorAll('tr[data-situacao-registo]'), linha => ({
        linha,
        texto: normalizar(linha.textContent + ' ' + linha.dataset.situacaoRegisto),
    }));

    function filtrar() {
        const termos = normalizar(pesquisa.value.trim()).split(/\s+/).filter(Boolean);
        let visiveis = 0;
        for (const {linha, texto} of registos) {
            const corresponde = termos.every(termo => texto.includes(termo));
            linha.hidden = !corresponde;
            if (corresponde) visiveis++;
        }
        total.textContent = `${visiveis} ${visiveis === 1 ? 'registo' : 'registos'}`;
        vazio.hidden = visiveis !== 0;
    }

    pesquisa.addEventListener('input', filtrar);
    limpar.addEventListener('click', () => {
        pesquisa.value = '';
        filtrar();
        pesquisa.focus();
    });
    filtrar();
})();
