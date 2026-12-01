function prepararTabelaComando(seletor, {columnDefs = [], order = [[0, 'asc']], buttons = [], pageLength = 200, barraPesquisa} = {}) {
    const tabela = document.querySelector(seletor);
    if (!tabela?.tBodies.length || !tabela.tHead?.rows.length) return;

    const corpo = tabela.tBodies[0];
    const linhas = Array.from(corpo.rows);
    const cabecalhos = Array.from(tabela.tHead.rows[tabela.tHead.rows.length - 1].cells);
    const propriedades = cabecalhos.map((_, indice) => columnDefs.reduce((dados, definicao) =>
        [definicao.targets].flat().includes(indice) ? {...dados, ...definicao} : dados, {}));

    const barra = barraPesquisa ? document.querySelector(barraPesquisa) : document.createElement('div');
    if (!barraPesquisa) {
        barra.className = 'unidade-barra-pesquisa d-flex flex-wrap align-items-center gap-2 py-3';
        barra.innerHTML = '<div class="input-group input-group-sm unidade-campo-pesquisa">' +
            '<span class="input-group-text"><i class="ti ti-search" aria-hidden="true"></i></span>' +
            '<input type="search" class="form-control" placeholder="Pesquisar na tabela" aria-label="Pesquisa rápida"></div>' +
            '<button type="button" class="btn btn-light btn-sm" data-limpar-tabela><i class="ti ti-eraser me-1" aria-hidden="true"></i>Limpar filtros</button>' +
            '<output class="badge bg-light text-body" role="status"></output>';
        (tabela.closest('.table-responsive') || tabela).before(barra);
    }
    const pesquisa = barra.querySelector('.unidade-campo-pesquisa input');
    const total = barra.querySelector('output');
    const paginacao = document.createElement('div');
    paginacao.className = 'd-flex align-items-center justify-content-end gap-2 py-2 px-3';
    paginacao.innerHTML = '<button type="button" class="btn btn-light btn-sm">Anterior</button>' +
        '<span class="small text-body-secondary"></span>' +
        '<button type="button" class="btn btn-light btn-sm">Seguinte</button>';
    (tabela.closest('.table-responsive') || tabela).after(paginacao);
    const [anterior, seguinte] = paginacao.querySelectorAll('button');
    let pagina = 0;
    let resultados = linhas;
    const normalizar = texto => texto.trim().normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
    const comparar = new Intl.Collator('pt', {numeric: true});
    let [coluna, direcao] = order[0] || [];
    const texto = (linha, i) => linha.cells[i]?.textContent.trim() || '';
    function ordenavel(linha, i) {
        const valor = texto(linha, i);
        const data = propriedades[i]?.type?.startsWith('de_') && valor.match(/^(\d{2})\/(\d{2})\/(\d{4})(.*)/);
        return data ? data[3] + data[2] + data[1] + data[4] : valor;
    }
    function atualizar() {
        const termo = normalizar(pesquisa.value);
        resultados = Array.from(corpo.rows).filter(linha =>
            Array.from(linha.cells).some((celula, i) =>
                propriedades[i]?.visible !== false && propriedades[i]?.searchable !== false &&
                normalizar(celula.textContent).includes(termo)));
        const paginas = Math.max(1, Math.ceil(resultados.length / pageLength));
        pagina = Math.min(pagina, paginas - 1);
        const visiveis = new Set(resultados.slice(pagina * pageLength, (pagina + 1) * pageLength));
        linhas.forEach(linha => { linha.hidden = !visiveis.has(linha); });
        total.textContent = resultados.length + (resultados.length === 1 ? ' registo' : ' registos');
        paginacao.classList.toggle('d-none', paginas === 1);
        paginacao.querySelector('span').textContent = (pagina + 1) + ' / ' + paginas;
        anterior.disabled = pagina === 0;
        seguinte.disabled = pagina === paginas - 1;
    }
    function ordenar() {
        if (coluna === undefined) return;
        const fator = direcao === 'desc' ? -1 : 1;
        corpo.append(...Array.from(corpo.rows).sort((a, b) => fator * comparar.compare(ordenavel(a, coluna), ordenavel(b, coluna))));
        cabecalhos.forEach((th, i) => {
            if (i === coluna && propriedades[i].visible !== false) th.setAttribute('aria-sort', fator === -1 ? 'descending' : 'ascending');
            else th.removeAttribute('aria-sort');
        });
    }
    cabecalhos.forEach((th, i) => {
        if (propriedades[i].visible === false) {
            th.hidden = true;
            linhas.forEach(linha => { if (linha.cells[i]) linha.cells[i].hidden = true; });
        } else if (propriedades[i].orderable !== false && th.textContent.trim()) {
            const botao = document.createElement('button');
            botao.type = 'button';
            botao.className = 'btn btn-link p-0 text-reset text-start fw-semibold';
            botao.textContent = th.textContent.trim();
            th.replaceChildren(botao);
            botao.addEventListener('click', () => {
                direcao = coluna === i && direcao === 'asc' ? 'desc' : 'asc';
                coluna = i;
                ordenar();
                pagina = 0;
                atualizar();
            });
        }
    });
    function pesquisar() {
        pagina = 0;
        atualizar();
    }
    pesquisa.addEventListener('input', pesquisar);
    anterior.addEventListener('click', () => { pagina--; atualizar(); });
    seguinte.addEventListener('click', () => { pagina++; atualizar(); });
    barra.querySelector('[data-limpar-tabela]').addEventListener('click', () => {
        pesquisa.value = '';
        pesquisar();
        pesquisa.focus();
    });
    ordenar();
    atualizar();

    if (!buttons.length) return;
    const acoes = document.createElement('div');
    acoes.className = 'd-flex flex-wrap gap-2 ms-lg-auto';
    barra.append(acoes);
    for (const exportacao of buttons) {
        const pdf = exportacao.extend === 'pdfHtml5';
        const botao = document.createElement('button');
        botao.type = 'button';
        botao.className = 'btn btn-soft-primary btn-sm';
        botao.innerHTML = pdf ? '<i class="ti ti-file-type-pdf me-1" aria-hidden="true"></i>Exportar PDF' :
            '<i class="ti ti-file-spreadsheet me-1" aria-hidden="true"></i>Exportar Excel';
        acoes.append(botao);
        botao.addEventListener('click', () => {
            const colunas = exportacao.exportOptions?.columns || cabecalhos.map((_, i) => i);
            const formato = exportacao.exportOptions?.format?.body;
            const titulos = colunas.map(i => cabecalhos[i]?.textContent.trim() || '');
            const dados = resultados.map((linha, indice) =>
                colunas.map(i => formato && linha.cells[i] ? formato(linha.cells[i].innerHTML, indice, i, linha.cells[i]) : texto(linha, i)));
            const titulo = exportacao.title || 'Listagem';
            if (pdf) {
                const doc = {
                    pageOrientation: exportacao.orientation || 'portrait',
                    defaultStyle: {fontSize: 9},
                    styles: {title: {fontSize: 12}, tableHeader: {bold: true}},
                    content: [
                        {text: titulo, style: 'title', margin: [0, 0, 0, 10]},
                        {table: {headerRows: 1, body: [titulos.map(text => ({text, style: 'tableHeader'})), ...dados]}},
                    ],
                };
                exportacao.customize?.(doc);
                pdfMake.createPdf(doc).download(titulo.replace(/[<>:"/\\|?*]/g, '-').trim() + '.pdf');
            } else {
                const livro = XLSX.utils.book_new();
                XLSX.utils.book_append_sheet(livro, XLSX.utils.aoa_to_sheet([titulos, ...dados]), 'Listagem');
                XLSX.writeFile(livro, titulo.replace(/[<>:"/\\|?*]/g, '-').trim() + '.xlsx');
            }
        });
    }
}
