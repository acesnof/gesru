(() => {
    const $id = id => document.getElementById(id);
    const folhas = $id('lt-folhas');
    const documento = JSON.parse($id('lt-documento').textContent);
    const editor = $id('lt-editor');
    const campos = $id('lt-editor-campos');
    const estado = $id('lt-estado');
    const camposTelefone = [['nome', 'Entidade', 160], ['movel', 'M\u00f3vel', 80], ['fixo', 'Fixo', 80], ['militar', 'Militar', 80]];
    const elementosGrupo = new Map();
    let revisao = Number(folhas.dataset.revisao);
    let alterado = false;
    let aGuardar = false;
    let excede = false;
    let ordenadores = [];
    let aplicarEdicao;
    let editorAlterado;

    const pdf = $id('lt-publicar-pdf');
    const escolherPdf = $id('lt-publicar-escolher');
    const nomePdf = $id('lt-publicar-ficheiro');
    const semPdf = nomePdf.textContent;
    escolherPdf.addEventListener('click', () => pdf.click());
    pdf.addEventListener('change', () => {
        nomePdf.textContent = pdf.files[0]?.name || semPdf;
        nomePdf.classList.toggle('text-body-secondary', !pdf.files.length);
    });
    pdf.addEventListener('invalid', evento => {
        evento.preventDefault();
        nomePdf.textContent = 'Selecione um ficheiro PDF.';
        escolherPdf.focus();
    });
    pdf.classList.add('visually-hidden');
    pdf.tabIndex = -1;
    $id('lt-publicar-seletor').classList.replace('d-none', 'd-flex');

    function elemento(tag, classe, texto) {
        const no = document.createElement(tag);
        if (classe) no.className = classe;
        if (texto) no.textContent = texto;
        return no;
    }

    function botao(texto, classe, acao) {
        const no = elemento('button', classe, texto);
        no.type = 'button';
        if (acao) no.addEventListener('click', acao);
        return no;
    }

    function acaoGrupo(rotulo, icone, acao, classe = '') {
        const no = botao('', 'lt-acao ' + classe, acao);
        no.title = rotulo;
        no.setAttribute('aria-label', rotulo);
        no.append(elemento('i', 'ti ti-' + icone));
        return no;
    }

    function mostrarEstado(mensagem, erro = false) {
        estado.textContent = mensagem;
        estado.classList.toggle('text-danger', erro);
    }

    function atualizarAlteracoes(porGravar) {
        alterado = porGravar;
        $id('lt-por-gravar').classList.toggle('d-none', !alterado);
    }

    function marcarAlterado() {
        atualizarAlteracoes(true);
        mostrarEstado('');
    }

    function tabela(contactos) {
        const no = elemento('table', 'lt-contactos');
        const colunas = camposTelefone.filter(([chave]) =>
            chave === 'nome' || contactos.some(contacto => contacto[chave]?.trim())
        );
        const cabecalho = no.createTHead().insertRow();
        for (const [chave, nome] of colunas) {
            const th = elemento('th', '', nome);
            th.scope = 'col';
            if (chave !== 'nome') th.classList.add('lt-coluna-telefone');
            cabecalho.append(th);
        }
        const corpo = no.createTBody();
        for (const contacto of contactos) {
            const linha = corpo.insertRow();
            for (const [chave] of colunas) {
                const celula = linha.insertCell();
                if (chave === 'nome') {
                    celula.textContent = contacto[chave];
                } else {
                    for (const numero of (contacto[chave] || '').split(/[\/;,\n]+/).map(valor => valor.trim()).filter(Boolean)) {
                        celula.append(elemento('span', 'lt-telefone', numero));
                    }
                }
            }
        }
        return no;
    }

    function ajustarTelefones(grupo) {
        for (const numero of grupo.querySelectorAll('.lt-telefone')) {
            const celula = numero.parentElement;
            const estilo = getComputedStyle(celula);
            const largura = celula.clientWidth - parseFloat(estilo.paddingLeft) - parseFloat(estilo.paddingRight);
            const larguraNumero = numero.getBoundingClientRect().width;
            if (largura > 0 && larguraNumero > largura) {
                numero.style.zoom = largura / larguraNumero;
            }
        }
    }

    const eOperador = grupo => grupo?.tipo === 'operador';

    function desenharGrupo(grupo) {
        const no = elemento('section', 'lt-grupo lt-movel' + (eOperador(grupo) ? ' lt-grupo-operador' : ''));
        const topo = elemento('header');
        topo.append(elemento('span', 'lt-titulo', grupo.nome));
        topo.append(acaoGrupo('Arrastar ' + grupo.nome, 'grip-vertical', null, 'lt-arrastar'));
        topo.append(acaoGrupo('Editar ' + grupo.nome, 'edit', () => abrirEditor(grupo)));
        no.append(topo);
        if (eOperador(grupo)) {
            no.append(elemento('div', 'lt-operador', grupo.numero));
        } else {
            if (grupo.contactos.length) no.append(tabela(grupo.contactos));
            for (const subgrupo of grupo.subgrupos) {
                no.append(elemento('h3', '', subgrupo.nome));
                if (subgrupo.contactos.length) no.append(tabela(subgrupo.contactos));
            }
        }
        elementosGrupo.set(no, grupo);
        return no;
    }

    function novaFolha() {
        const folha = $id('lt-modelo-folha').content.firstElementChild.cloneNode(true);
        folhas.append(folha);
        return folha;
    }

    function coluna(folha, indice) {
        return folha.querySelector('.lt-colunas').children[indice];
    }

    function cabe(painel) {
        return painel.scrollHeight <= painel.clientHeight + 1;
    }

    function guardarPosicoes() {
        const grupos = [];
        [...folhas.children].forEach((folha, indice) => {
            [...folha.querySelectorAll('.lt-coluna')].forEach((painel, numero) => {
                for (const no of painel.children) {
                    const grupo = elementosGrupo.get(no);
                    if (!grupo) continue;
                    Object.assign(grupo, {folha: indice, coluna: numero});
                    grupos.push(grupo);
                }
            });
        });
        documento.grupos = grupos;
    }

    function instalarArrasto() {
        if (!window.Sortable) return;
        ordenadores = [...folhas.querySelectorAll('.lt-coluna')].map(painel => new Sortable(painel, {
            group: 'lista-telefonica',
            draggable: '.lt-movel',
            handle: '.lt-arrastar',
            animation: 130,
            ghostClass: 'lt-ordenacao',
            chosenClass: 'lt-destino',
            onEnd: evento => {
                if (evento.from === evento.to && evento.oldIndex === evento.newIndex) return;
                guardarPosicoes();
                marcarAlterado();
                desenhar();
            },
        }));
    }

    function desenhar() {
        ordenadores.forEach(ordenador => ordenador.destroy());
        elementosGrupo.clear();
        folhas.replaceChildren();
        excede = false;
        novaFolha();
        const ultimas = [0, 0, 0];
        for (const grupo of documento.grupos) {
            let indice = Math.max(grupo.folha, ultimas[grupo.coluna]);
            while (folhas.children.length <= indice) novaFolha();
            const no = desenharGrupo(grupo);
            let painel = coluna(folhas.children[indice], grupo.coluna);
            const tinhaGrupos = painel.children.length > 0;
            painel.append(no);
            ajustarTelefones(no);
            if (!cabe(painel) && tinhaGrupos) {
                indice++;
                const folha = folhas.children[indice] || novaFolha();
                painel = coluna(folha, grupo.coluna);
                painel.append(no);
            }
            if (!cabe(painel)) excede = true;
            ultimas[grupo.coluna] = indice;
        }
        // folhas acrescentadas (ainda sem grupos): a assinatura vai sempre para a última folha
        const necessarias = folhas.children.length;
        while (folhas.children.length < (documento.folhas || 1)) novaFolha();
        let ultima = folhas.lastElementChild;
        const rodape = $id('lt-modelo-rodape').content.firstElementChild.cloneNode(true);
        ultima.querySelector('.lt-numero-folha').before(rodape);
        if ([...ultima.querySelectorAll('.lt-coluna')].some(painel => !cabe(painel))) {
            ultima = novaFolha();
            ultima.querySelector('.lt-numero-folha').before(rodape);
        }
        ultima.classList.add('lt-ultima');
        documento.folhas = folhas.children.length;
        [...folhas.children].forEach((folha, indice) => {
            folha.querySelector('.lt-numero-folha').textContent = `${indice + 1} / ${folhas.children.length}`;
            if (excede) folha.classList.add('lt-excede');
            // Apagar: só folhas sem grupos que não sejam precisas para os grupos/assinatura
            const vazia = ![...folha.querySelectorAll('.lt-coluna')].some(painel => painel.children.length);
            if (vazia && folhas.children.length > Math.max(1, necessarias)) {
                const apagar = botao('Apagar', 'btn btn-soft-danger btn-sm lt-acao lt-apagar-folha', () => apagarFolha(indice));
                apagar.prepend(elemento('i', 'ti ti-trash me-1'));
                apagar.title = 'Apagar esta folha (não tem grupos)';
                folha.append(apagar);
            }
        });
        guardarPosicoes();
        instalarArrasto();
        $id('lt-imprimir').disabled = excede;
        $id('lt-gravar').disabled = excede || aGuardar;
        if (excede) mostrarEstado('Um grupo excede a altura útil de uma folha. Reduza-o ou distribua os contactos por dois grupos para gravar ou imprimir.', true);
    }

    function apagarFolha(indice) {
        if (documento.grupos.some(grupo => grupo.folha === indice)) return;
        documento.grupos.forEach(grupo => { if (grupo.folha > indice) grupo.folha -= 1; });
        documento.folhas = Math.max(1, (documento.folhas || 1) - 1);
        marcarAlterado();
        desenhar();
    }

    function campo(rotulo, valor, limite, atualizar, obrigatorio = false) {
        const label = elemento('label', 'd-block');
        label.append(elemento('span', 'form-label d-block mb-1', rotulo));
        const input = elemento('input', 'form-control form-control-sm');
        input.value = valor;
        input.maxLength = limite;
        input.required = obrigatorio;
        if (rotulo !== 'Entidade' && camposTelefone.some(([, nome]) => nome === rotulo)) input.inputMode = 'tel';
        input.addEventListener('input', () => atualizar(input.value));
        label.append(input);
        return label;
    }

    function editorContactos(grupo, destino, redesenhar) {
        for (const [indice, contacto] of grupo.contactos.entries()) {
            const linha = elemento('div', 'lt-contacto-editor');
            for (const [chave, rotulo, limite] of camposTelefone) {
                linha.append(campo(rotulo, contacto[chave], limite, valor => { contacto[chave] = valor; }, chave === 'nome'));
            }
            linha.append(botao('Remover', 'btn btn-soft-danger btn-sm', () => {
                grupo.contactos.splice(indice, 1);
                redesenhar();
            }));
            destino.append(linha);
        }
        destino.append(botao('Adicionar entidade', 'btn btn-soft-primary btn-sm justify-self-start', () => {
            grupo.contactos.push({nome: '', militar: '', fixo: '', movel: ''});
            redesenhar();
        }));
    }

    function abrirEditor(original = null) {
        const novo = !original;
        const operador = eOperador(original);
        // novo grupo: na última folha (mesmo que seja uma folha acrescentada, ainda vazia)
        const ultimaComGrupos = folhas.children.length - 1;
        const paineis = [...folhas.children[ultimaComGrupos].querySelectorAll('.lt-coluna')];
        const colunaLivre = paineis.reduce((melhor, painel, indice) =>
            painel.children.length < paineis[melhor].children.length ? indice : melhor, 0);
        const grupo = original ? structuredClone(original) : {
            nome: '', contactos: [], subgrupos: [], folha: ultimaComGrupos, coluna: colunaLivre,
        };

        function redesenhar() {
            campos.replaceChildren();
            campos.append(campo(operador ? 'Nome' : 'Nome do grupo', grupo.nome, operador ? 40 : 120, valor => { grupo.nome = valor; }, true));
            if (operador) campos.append(campo('Número do operador', grupo.numero, 40, valor => { grupo.numero = valor; }, true));
            {
                const posicao = elemento('div', 'd-flex flex-wrap gap-3');
                for (const [chave, nome, limite] of [['folha', 'Folha', 100], ['coluna', 'Coluna', 3]]) {
                    const label = elemento('label', 'd-block', nome);
                    const input = elemento('input', 'form-control form-control-sm');
                    input.type = 'number';
                    input.min = 1;
                    input.max = limite;
                    input.required = true;
                    input.value = grupo[chave] + 1;
                    input.addEventListener('input', () => { grupo[chave] = Number(input.value) - 1; });
                    label.append(input);
                    posicao.append(label);
                }
                campos.append(posicao);
            }
            if (operador) { acoesOrdem(); return; }
            const contactos = elemento('div', 'd-grid gap-2');
            contactos.append(elemento('h5', 'mb-0', 'Entidades do grupo'));
            editorContactos(grupo, contactos, redesenhar);
            campos.append(contactos);
            for (const [indice, sub] of grupo.subgrupos.entries()) {
                const card = elemento('section', 'card mb-0');
                const corpo = elemento('div', 'card-body d-grid gap-2');
                corpo.append(campo('Nome do subgrupo', sub.nome, 120, valor => { sub.nome = valor; }, true));
                editorContactos(sub, corpo, redesenhar);
                corpo.append(botao('Remover subgrupo', 'btn btn-soft-danger btn-sm', () => {
                    if (!sub.contactos.length || window.confirm('Remover o subgrupo e as entidades associadas?')) {
                        grupo.subgrupos.splice(indice, 1);
                        redesenhar();
                    }
                }));
                card.append(corpo);
                campos.append(card);
            }
            campos.append(botao('Adicionar subgrupo', 'btn btn-light btn-sm', () => {
                grupo.subgrupos.push({nome: '', contactos: []});
                redesenhar();
            }));
            acoesOrdem();
        }

        function acoesOrdem() {
            if (!novo) {
                const acoes = elemento('div', 'd-flex flex-wrap gap-2');
                for (const [passo, nome] of [[-1, 'Subir grupo'], [1, 'Descer grupo']]) {
                    const botaoOrdem = botao(nome, 'btn btn-light btn-sm', () => {
                        const vizinhos = documento.grupos.filter(item => item.folha === original.folha && item.coluna === original.coluna);
                        const vizinho = vizinhos[vizinhos.indexOf(original) + passo];
                        if (!vizinho) return;
                        const i = documento.grupos.indexOf(original);
                        const j = documento.grupos.indexOf(vizinho);
                        [documento.grupos[i], documento.grupos[j]] = [documento.grupos[j], documento.grupos[i]];
                        marcarAlterado();
                        desenhar();
                    });
                    acoes.append(botaoOrdem);
                }
                if (!operador) acoes.append(botao('Apagar grupo', 'btn btn-soft-danger btn-sm ms-auto', () => {
                    if (!window.confirm('Apagar o grupo, os subgrupos e as entidades associadas?')) return;
                    documento.grupos = documento.grupos.filter(item => item !== original);
                    bootstrap.Modal.getOrCreateInstance(editor).hide();
                    marcarAlterado();
                    desenhar();
                }));
                campos.append(acoes);
            }
        }

        const inicioEdicao = JSON.stringify(grupo);
        editorAlterado = () => JSON.stringify(grupo) !== inicioEdicao;
        $id('lt-editor-titulo').textContent = novo ? 'Adicionar grupo' : 'Editar ' + grupo.nome;
        aplicarEdicao = () => {
            if (novo) documento.grupos.push(grupo);
            else Object.assign(original, grupo);
            bootstrap.Modal.getOrCreateInstance(editor).hide();
            marcarAlterado();
            desenhar();
        };
        redesenhar();
        bootstrap.Modal.getOrCreateInstance(editor).show();
    }

    $id('lt-form').addEventListener('submit', evento => {
        evento.preventDefault();
        aplicarEdicao();
    });
    editor.addEventListener('hidden.bs.modal', () => { editorAlterado = null; });
    $id('lt-adicionar').addEventListener('click', () => abrirEditor());
    $id('lt-folha').addEventListener('click', () => {
        documento.folhas = folhas.children.length + 1;
        marcarAlterado();
        desenhar();
        folhas.lastElementChild.scrollIntoView({block: 'start'});
    });
    $id('lt-imprimir').addEventListener('click', () => window.print());
    $id('lt-gravar').addEventListener('click', async () => {
        aGuardar = true;
        $id('lt-gravar').disabled = true;
        mostrarEstado('A gravar a lista…');
        const corpo = JSON.stringify({revisao, documento});
        try {
            const resposta = await fetch(folhas.dataset.url, {
                method: 'POST',
                headers: {'Content-Type': 'application/json', 'X-CSRFToken': $id('lt-form').elements.csrfmiddlewaretoken.value},
                body: corpo,
            });
            if (resposta.redirected) throw new Error('A sessão terminou ou deixou de ter acesso à gestão.');
            const dados = await resposta.json();
            if (!resposta.ok) throw new Error(dados.erro);
            atualizarAlteracoes(corpo !== JSON.stringify({revisao, documento}));
            revisao = dados.revisao;
            mostrarEstado(alterado ? '' : 'Lista gravada.');
        } catch (erro) {
            mostrarEstado(erro.message || 'Não foi possível gravar a lista.', true);
        } finally {
            aGuardar = false;
            $id('lt-gravar').disabled = excede;
        }
    });
    window.addEventListener('beforeunload', evento => {
        if (alterado || editorAlterado?.()) {
            evento.preventDefault();
            evento.returnValue = true;
        }
    });

    desenhar();
    Promise.all([...document.querySelectorAll('#lt-modelo-rodape, #lt-modelo-folha')].map(modelo => {
        const img = new Image();
        img.src = modelo.content.querySelector('img').src;
        return img.decode().catch(() => {});
    })).then(() => desenhar());
})();
