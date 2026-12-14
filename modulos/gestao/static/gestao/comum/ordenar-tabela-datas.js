// Ordenação por data em tabelas: cabeçalhos com [data-ordenar-data].
// 1.º clique: mais antigo → mais recente; 2.º clique: inverso. Linhas sem data ficam no fim.
// A data é lida de td[data-data] (AAAAMMDDHHMM) ou do texto «dd/mm/aaaa [HH:MM]».
(function () {
    function valorData(celula) {
        if (!celula) return null;
        if (celula.dataset.data) return Number(celula.dataset.data);
        const m = celula.textContent.match(/(\d{2})\/(\d{2})\/(\d{4})(?:\s+(\d{2}):(\d{2}))?/);
        if (!m) return null;
        return Number(m[3] + m[2] + m[1] + (m[4] || '00') + (m[5] || '00'));
    }

    function iniciar(tabela) {
        const cabecalhos = tabela.querySelectorAll('thead th[data-ordenar-data]');
        if (!cabecalhos.length) return;
        let atual = null;
        let ascendente = true;

        cabecalhos.forEach(th => {
            th.style.cursor = 'pointer';
            if (!th.querySelector('[data-seta]')) {
                th.insertAdjacentHTML('beforeend', ' <span class="text-navy" data-seta>▲▼</span>');
            }
            th.addEventListener('click', () => {
                const indice = th.cellIndex;
                ascendente = atual === th ? !ascendente : true;
                atual = th;

                const tbody = tabela.tBodies[0];
                const linhas = Array.from(tbody.rows).filter(linha => linha.cells.length > indice);
                linhas.sort((a, b) => {
                    const va = valorData(a.cells[indice]);
                    const vb = valorData(b.cells[indice]);
                    if (va === null && vb === null) return 0;
                    if (va === null) return 1;
                    if (vb === null) return -1;
                    return ascendente ? va - vb : vb - va;
                });
                linhas.forEach(linha => tbody.appendChild(linha));

                cabecalhos.forEach(outro => {
                    outro.querySelector('[data-seta]').textContent =
                        outro === th ? (ascendente ? '▲' : '▼') : '▲▼';
                });
            });
        });
    }

    function iniciarTodas() {
        document.querySelectorAll('table').forEach(tabela => {
            if (tabela.querySelector('thead th[data-ordenar-data]')) iniciar(tabela);
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', iniciarTodas);
    } else {
        iniciarTodas();
    }
})();
