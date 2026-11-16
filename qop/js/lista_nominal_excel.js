function criarExcelListaNominal(XLSX, cabecalhos, entradas) {
    const dados = [cabecalhos];
    const merges = [];
    let pessoaAtual = null;
    let inicioPessoa = 1;
    function unir(inicio, fim, colunas) {
        if (fim <= inicio) return;
        colunas.forEach(coluna => {
            merges.push({s: {r: inicio, c: coluna}, e: {r: fim, c: coluna}});
            for (let linha = inicio + 1; linha <= fim; linha++) dados[linha][coluna] = '';
        });
    }
    entradas.forEach(entrada => {
        const inicio = dados.length;
        if (entrada.pessoa !== pessoaAtual) {
            unir(inicioPessoa, inicio - 1, [0, 1, 2]);
            inicioPessoa = inicio;
            pessoaAtual = entrada.pessoa;
        }
        const referencias = entrada.referencias.length ? entrada.referencias : ['—'];
        referencias.forEach(referencia => {
            const linha = [...entrada.valores];
            linha[4] = referencia;
            dados.push(linha);
        });
        // QOP, número de ordem, cargo e tipo pertencem à função.
        unir(inicio, dados.length - 1, [3, 5, 6, 7]);
    });
    unir(inicioPessoa, dados.length - 1, [0, 1, 2]);
    const folha = XLSX.utils.aoa_to_sheet(dados);
    folha['!merges'] = merges;
    folha['!cols'] = cabecalhos.map((_, coluna) => ({
        wch: Math.min(coluna === 4 ? 90 : 60, Math.max(12,
            ...dados.map(linha => String(linha[coluna] || '').length + 2))),
    }));
    const livro = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(livro, folha, 'Lista Nominal');
    return livro;
}

function alinharExcelVerticalmente(XLSX, JSZip, livro) {
    const zip = new JSZip(XLSX.write(livro, {bookType: 'xlsx', type: 'array'}));
    const estilos = zip.file('xl/styles.xml').asText();
    // A versão local do SheetJS não grava alinhamentos definidos em cell.s.
    // Aplicar o alinhamento aos estilos do ficheiro também cobre células unidas.
    const centrados = estilos.replace(/<cellXfs\b[^>]*>[\s\S]*?<\/cellXfs>/, bloco =>
        bloco.replace(/<xf\b([^>]*?)(?:\/>|>([\s\S]*?)<\/xf>)/g, (_, atributos, conteudo = '') => {
            atributos = atributos.replace(/\sapplyAlignment="[^"]*"/g, '');
            conteudo = conteudo.replace(/<alignment\b[^>]*(?:\/>|>[\s\S]*?<\/alignment>)/g, '');
            return `<xf${atributos} applyAlignment="1">${conteudo}<alignment vertical="center"/></xf>`;
        })
    );
    zip.file('xl/styles.xml', centrados);
    return zip.generate({type: 'blob', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'});
}

if (typeof module !== 'undefined') module.exports = {criarExcelListaNominal, alinharExcelVerticalmente};

if (typeof document !== 'undefined') {
    document.getElementById('nominal-exportar-excel').addEventListener('click', function () {
        this.disabled = true;
        try {
            const tabela = document.getElementById('nominal-tabela');
            const texto = elemento => elemento.textContent.replace(/\s+/g, ' ').trim();
            const cabecalhos = [...tabela.querySelectorAll('thead th')].slice(1).map(texto);
            const entradas = [...tabela.querySelectorAll('tbody tr[data-pessoa]')]
                .filter(linha => !linha.hidden).map(linha => ({
                    pessoa: linha.dataset.pessoa,
                    valores: [...linha.cells].slice(1).map(texto),
                    referencias: [...linha.cells[5].querySelectorAll('.nominal-referencia')].map(texto),
                }));
            const livro = criarExcelListaNominal(window.XLSX, cabecalhos, entradas);
            const partes = new Intl.DateTimeFormat('pt-PT', {
                timeZone: 'Europe/Lisbon', day: '2-digit', month: '2-digit', year: 'numeric',
            }).formatToParts(new Date());
            const parte = tipo => partes.find(p => p.type === tipo).value;
            const blob = alinharExcelVerticalmente(window.XLSX, window.JSZip, livro);
            const url = URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `qop_lista_nominal_${parte('day')}_${parte('month')}_${parte('year')}.xlsx`;
            document.body.append(link);
            link.click();
            link.remove();
            setTimeout(() => URL.revokeObjectURL(url), 1000);
        } catch (erro) {
            console.error('Erro ao exportar a lista nominal:', erro);
            window.alert('Não foi possível gerar o Excel. Tente novamente.');
        } finally {
            this.disabled = false;
        }
    });
}
