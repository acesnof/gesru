/* Exporta uma fotografia do estado atual da lista, sem recalcular os filtros. */
function criarPdfListaNominal({titulo, descricao, cabecalhos, linhas, pessoas = [], colunas = cabecalhos.map((_, i) => i)}) {
    if (!colunas.length) throw new Error('Selecione pelo menos uma coluna.');
    const margem = 72 / 2.54; // 1 cm em pontos PDF.
    const corpo = linhas.map(linha => linha.map(celula => typeof celula === 'string' ? {text: celula} : {...celula}));
    // Unir apenas funções visíveis e consecutivas da mesma pessoa.
    for (let inicio = 0; inicio < corpo.length;) {
        let fim = inicio + 1;
        while (pessoas[inicio] != null && fim < corpo.length && pessoas[fim] === pessoas[inicio]) fim++;
        if (fim - inicio > 1) {
            for (let coluna = 0; coluna < 4; coluna++) {
                corpo[inicio][coluna].rowSpan = fim - inicio;
                for (let linha = inicio + 1; linha < fim; linha++) corpo[linha][coluna] = {};
            }
        }
        inicio = fim;
    }
    const corpoSelecionado = corpo.map(linha => colunas.map(indice => linha[indice]));
    if (!corpoSelecionado.length) corpoSelecionado.push([
        {text: 'Nenhuma pessoa corresponde aos filtros.', colSpan: colunas.length},
        ...Array.from({length: colunas.length - 1}, () => ({})),
    ]);
    return {
        pageSize: 'A3',
        pageOrientation: 'landscape',
        pageMargins: [margem, margem, margem, margem],
        info: {title: titulo},
        defaultStyle: {font: 'Roboto', fontSize: 7},
        content: [
            {text: titulo, fontSize: 14, bold: true, color: '#245c4e', margin: [0, 0, 0, 6]},
            {text: descricao, fontSize: 8, margin: [0, 0, 0, 10]},
            {
                table: {
                    headerRows: 1,
                    dontBreakRows: true,
                    widths: colunas.map(indice => indice === 5 ? '*' : 'auto'),
                    body: [colunas.map(index => ({
                        text: cabecalhos[index], bold: true, color: '#ffffff',
                        fillColor: index < 4 ? '#168773' : '#bd4050',
                    })), ...corpoSelecionado],
                },
                layout: {
                    hLineWidth: () => 0.4, vLineWidth: () => 0.4,
                    hLineColor: () => '#cddbd5', vLineColor: () => '#cddbd5',
                    paddingLeft: () => 4, paddingRight: () => 4,
                    paddingTop: () => 4, paddingBottom: () => 4,
                },
            },
        ],
    };
}

if (typeof module !== 'undefined') module.exports = {criarPdfListaNominal};

if (typeof document !== 'undefined') {
    const modal = document.getElementById('nominal-pdf-modal');
    const formulario = document.getElementById('nominal-pdf-form');
    const campoTitulo = document.getElementById('nominal-pdf-titulo');
    const opcoes = document.getElementById('nominal-pdf-colunas');
    const erroColunas = document.getElementById('nominal-pdf-erro');
    function tituloPorDefeito() {
        const selecionados = [...document.querySelectorAll('#nominal-filtros input:checked')]
            .map(input => input.parentElement.textContent.trim());
        return 'Lista Nominal' + (selecionados.length ? ' - ' + selecionados.join(' / ') : ' - Efetivo ativo');
    }
    document.getElementById('nominal-exportar-pdf').addEventListener('click', () => {
        campoTitulo.value = tituloPorDefeito();
        opcoes.replaceChildren();
        document.querySelectorAll('#nominal-tabela thead th').forEach((th, indice) => {
            const label = document.createElement('label');
            label.className = 'd-flex align-items-center';
            label.style.gap = '8px';
            const input = document.createElement('input');
            input.type = 'checkbox'; input.name = 'coluna'; input.value = indice; input.checked = true;
            input.className = 'form-check-input mt-0';
            label.append(input, document.createTextNode(th.textContent.trim() || 'Fotografia'));
            opcoes.append(label);
        });
        erroColunas.hidden = true;
        bootstrap.Modal.getOrCreateInstance(modal).show();
    });
    modal.addEventListener('shown.bs.modal', () => campoTitulo.focus());
    opcoes.addEventListener('change', () => { erroColunas.hidden = true; });
    formulario.addEventListener('submit', async function (event) {
        event.preventDefault();
        const colunas = [...opcoes.querySelectorAll('input:checked')].map(input => Number(input.value));
        if (!colunas.length) {
            erroColunas.hidden = false;
            opcoes.querySelector('input').focus();
            return;
        }
        const botao = document.getElementById('nominal-pdf-confirmar');
        const original = botao.innerHTML;
        botao.disabled = true;
        botao.textContent = 'A gerar PDF…';
        try {
            const tabela = document.getElementById('nominal-tabela');
            const visiveis = [...tabela.querySelectorAll('tbody tr[data-pessoa]')].filter(linha => !linha.hidden);
            const titulo = campoTitulo.value.trim() || tituloPorDefeito();
            const descricao = document.getElementById('nominal-alerta-ativo').textContent.replace(/^Filtro atual:\s*/, '');
            const cabecalhos = [...tabela.querySelectorAll('thead th')].map(th => th.textContent.trim() || 'Foto');
            // Capturar o texto antes de aguardar pelas imagens mantém a exportação coerente.
            const linhas = visiveis.map(linha => [...linha.cells].map(celula => {
                const foto = celula.querySelector('img');
                if (foto) return colunas.includes(0) ? {foto: foto.src} : {};
                const copia = celula.cloneNode(true);
                copia.querySelectorAll('.nominal-referencia, .nominal-acumulacao-organica').forEach(el => el.append('\n'));
                return {text: copia.textContent.split('\n').map(t => t.replace(/\s+/g, ' ').trim()).filter(Boolean).join('\n')};
            }));
            const imagens = new Map();
            function carregarFoto(src) {
                if (!imagens.has(src)) imagens.set(src, new Promise(resolve => {
                    const foto = new Image();
                    const timeout = setTimeout(() => resolve({text: '-', color: '#777777'}), 10000);
                    const terminar = valor => {clearTimeout(timeout); resolve(valor);};
                    foto.onload = () => {
                        try {
                            const canvas = document.createElement('canvas');
                            canvas.width = 84; canvas.height = 108;
                            const contexto = canvas.getContext('2d');
                            const escala = Math.max(84 / foto.naturalWidth, 108 / foto.naturalHeight);
                            const largura = foto.naturalWidth * escala, altura = foto.naturalHeight * escala;
                            contexto.drawImage(foto, (84 - largura) / 2, (108 - altura) / 2, largura, altura);
                            terminar({image: canvas.toDataURL('image/png'), width: 28, height: 36});
                        } catch (erro) { terminar({text: '-', color: '#777777'}); }
                    };
                    foto.onerror = () => terminar({text: '-', color: '#777777'});
                    foto.src = src;
                }));
                return imagens.get(src);
            }
            const corpo = await Promise.all(linhas.map(async linha => Promise.all(linha.map(celula => celula.foto ? carregarFoto(celula.foto) : celula))));
            const definicao = criarPdfListaNominal({titulo, descricao, cabecalhos, linhas: corpo,
                pessoas: visiveis.map(linha => linha.dataset.pessoa), colunas});
            const agora = new Date();
            const dataExportacao = new Intl.DateTimeFormat('pt-PT', {
                timeZone: 'Europe/Lisbon', day: '2-digit', month: '2-digit', year: 'numeric',
            }).formatToParts(agora);
            const parteData = tipo => dataExportacao.find(parte => parte.type === tipo).value;
            const nomeFicheiro = `qop_lista_nominal_${parteData('day')}_${parteData('month')}_${parteData('year')}.pdf`;
            await new Promise((resolve, reject) => {
                try { window.pdfMake.createPdf(definicao).download(nomeFicheiro, resolve); }
                catch (erro) { reject(erro); }
            });
            bootstrap.Modal.getOrCreateInstance(modal).hide();
        } catch (erro) {
            console.error('Erro ao exportar a lista nominal:', erro);
            window.alert('Não foi possível gerar o PDF. Tente novamente.');
        } finally {
            botao.disabled = false;
            botao.innerHTML = original;
        }
    });
}
