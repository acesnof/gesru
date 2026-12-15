function iniciarEditorPerfil(editor) {
    iniciarAntiguidadePerfil(editor);
    const situacao = editor.querySelector('#id_situacao_atual');
    const emFormacao = editor.querySelector('[data-em-formacao]');
    if (situacao && emFormacao) {
        const atualizar = () => {
            emFormacao.hidden = situacao.selectedOptions[0]?.textContent.trim() !== 'Ativo';
        };
        window.jQuery(situacao).on('change', atualizar);
        atualizar();
    }
    editor.addEventListener('click', evento => {
        const abrir = evento.target.closest('[data-perfil-apoio]');
        const fechar = evento.target.closest('[data-perfil-fechar-apoio]');
        if (abrir) {
            const painel = editor.querySelector('#' + abrir.dataset.perfilApoio);
            painel.hidden = !painel.hidden;
            if (!painel.hidden) {
                painel.dispatchEvent(new Event('perfil:mostrar'));
                painel.scrollIntoView({block: 'nearest'});
            }
        }
        if (fechar) fechar.closest('section').hidden = true;
    });
}

function iniciarCascatasPerfil(editor, mostrarErro) {
    const dependencias = new Map();
    const dependentes = new Set();
    const pedidos = new WeakMap();
    const iniciais = new Map();
    for (const campo of editor.querySelectorAll('select[data-chainfield]')) {
        const origem = editor.querySelector('#id_' + CSS.escape(campo.dataset.chainfield));
        if (!origem) continue;
        if (!campo.classList.contains('chained-fk')) {
            if (campo.classList.contains('chained')) {
                const {url, value, auto_choose} = campo.dataset;
                window.chainedm2m.init('#' + origem.id, url, '#' + campo.id, JSON.parse(value), auto_choose);
            }
            continue;
        }
        if (!dependencias.has(origem)) dependencias.set(origem, []);
        dependencias.get(origem).push(campo);
        dependentes.add(campo);
        iniciais.set(campo, String(JSON.parse(campo.dataset.value) ?? campo.value));
    }

    function limpar(campo) {
        pedidos.get(campo)?.abort();
        pedidos.delete(campo);
        delete campo.dataset.perfilCascataPendente;
        campo.replaceChildren(new Option(campo.dataset.empty_label || '—', ''));
        dependencias.get(campo)?.forEach(limpar);
    }

    function atualizar(origem, preservar) {
        for (const campo of dependencias.get(origem) || []) carregarDependente(origem, campo, preservar);
    }

    async function carregarDependente(origem, campo, preservar) {
        limpar(campo);
        if (!origem.value) return;
        const pedido = new AbortController();
        pedidos.set(campo, pedido);
        campo.dataset.perfilCascataPendente = '';
        const url = campo.dataset.url.replace(/\/$/, '') + '/' + encodeURIComponent(origem.value) + '/';

        try {
            const resposta = await fetch(url, {signal: pedido.signal});
            if (!resposta.ok || resposta.redirected) throw new Error();
            const opcoes = await resposta.json();
            if (pedidos.get(campo) !== pedido || !editor.isConnected) return;
            for (const {display, value} of opcoes) campo.add(new Option(display, value));
            const anterior = preservar ? iniciais.get(campo) : '';
            if (opcoes.some(opcao => String(opcao.value) === anterior)) {
                campo.value = anterior;
            } else if (opcoes.length === 1 && /^true$/i.test(campo.dataset.auto_choose)) {
                campo.value = opcoes[0].value;
            }
            campo.dispatchEvent(new Event('change', {bubbles: true}));
            atualizar(campo, preservar);
        } catch (erro) {
            if (erro.name !== 'AbortError' && editor.isConnected) {
                mostrarErro('Não foi possível carregar as opções dependentes.');
                return;
            }
        }
        if (pedidos.get(campo) === pedido) delete campo.dataset.perfilCascataPendente;
    }

    for (const origem of dependencias.keys()) {
        origem.addEventListener('change', () => {
            if (!origem.hasAttribute('data-perfil-cascata-pendente')) atualizar(origem, false);
        });
        if (!dependentes.has(origem)) atualizar(origem, true);
    }
}

function posicionarCalendarioPerfil(instancia, ancora = instancia.altInput) {
    const margem = 8;
    const intervalo = 6;
    const campo = ancora.getBoundingClientRect();
    const calendario = instancia.calendarContainer;
    const acima = campo.top - margem - intervalo;
    const abaixo = window.innerHeight - campo.bottom - margem - intervalo;
    calendario.style.maxHeight = '';
    const altura = calendario.offsetHeight;
    const abrirAcima = altura > abaixo && acima > abaixo;
    const disponivel = Math.max(0, abrirAcima ? acima : abaixo);
    calendario.style.maxHeight = disponivel + 'px';
    calendario.style.overflowY = altura > disponivel ? 'auto' : '';
    const topo = abrirAcima ? campo.top - intervalo - calendario.offsetHeight : campo.bottom + intervalo;
    const esquerda = Math.max(margem, Math.min(campo.left, window.innerWidth - calendario.offsetWidth - margem));

    calendario.style.top = Math.max(margem, topo) + 'px';
    calendario.style.left = esquerda + 'px';
    calendario.style.right = 'auto';
    calendario.classList.toggle('arrowTop', !abrirAcima);
    calendario.classList.toggle('arrowBottom', abrirAcima);
}

document.addEventListener('DOMContentLoaded', () => {
    const administracao = document.querySelector('[data-perfil-administracao]');
    if (administracao) iniciarEditorPerfil(administracao);

    const modal = document.getElementById('perfil-modal-edicao');
    const ficha = document.getElementById('perfil-detalhe-conteudo');
    // Aviso deixado antes de recarregar a página (ex.: modais da Justiça e Disciplina)
    try {
        const pendente = sessionStorage.getItem('perfilMensagemSucesso');
        const caixa = document.getElementById('perfil-mensagem');
        if (pendente && caixa) {
            sessionStorage.removeItem('perfilMensagemSucesso');
            caixa.querySelector('[data-perfil-mensagem-texto]').textContent = pendente;
            caixa.hidden = false;
            caixa.querySelector('[data-perfil-mensagem-fechar]')?.addEventListener('click', () => { caixa.hidden = true; });
            setTimeout(() => { caixa.hidden = true; }, 6000);
        }
    } catch (erro) { /* sessionStorage indisponível */ }

    if (!modal || !ficha || !window.bootstrap?.Modal) return;

    const dialogo = bootstrap.Modal.getOrCreateInstance(modal);
    const caixa = modal.querySelector('.modal-dialog');
    const corpo = modal.querySelector('.modal-body');
    const editor = modal.querySelector('[data-perfil-conteudo]');
    const titulo = modal.querySelector('#perfil-modal-titulo');
    const estado = modal.querySelector('[data-perfil-estado]');
    const guardar = modal.querySelector('[data-perfil-guardar]');
    const cancelar = modal.querySelector('[data-perfil-cancelar]');
    // Painel de apoio a abrir logo que o formulário carregue (ex.: ?apoio=antiguidade vindo da Verificação Geral)
    let apoioPendente = null;
    const textoCancelar = cancelar.querySelector('span');
    const cabecalhos = {'X-Perfil-Modal': '1', 'X-Perfil-Mensagens': '1', 'X-Requested-With': 'XMLHttpRequest'};
    let origem;
    let blocoId;
    let tituloOriginal;
    let pedido;
    let aGuardar = false;
    let listaUrl;

    // O mesmo modal mostra formulários e confirmações de apagar: o modelo de modais
    // (unidade/js/modais.js) só formata ao abrir, por isso o estilo acompanha aqui o conteúdo.
    function aplicarModeloConfirmacao(apagar) {
        modal.classList.toggle('pa-confirm-modal', apagar);
        modal.classList.toggle('qop-modal', !apagar);
        modal.querySelector('.modal-header')?.classList.toggle('pa-modal-header', apagar);
        modal.querySelector('.modal-footer')?.classList.toggle('pa-modal-footer', apagar);
        const cabecalho = modal.querySelector('.pa-request-heading, .pa-modal-heading');
        cabecalho?.classList.toggle('pa-modal-heading', apagar);
        cabecalho?.classList.toggle('pa-request-heading', !apagar);
        const insignia = modal.querySelector('.pa-request-icon, .pa-modal-icon');
        if (insignia) {
            insignia.classList.toggle('pa-modal-icon', apagar);
            insignia.classList.toggle('pa-request-icon', !apagar);
            const icone = insignia.querySelector('i');
            if (icone) icone.className = apagar ? 'ti ti-trash' : 'ti ti-file-pencil';
        }
    }

    function mostrarEstado(mensagem) {
        estado.textContent = mensagem;
        estado.hidden = !mensagem;
    }

    function limparEditor() {
        editor.querySelectorAll('input').forEach(campo => campo._flatpickr?.destroy());
        editor.replaceChildren();
        guardar.classList.add('d-none');
    }

    function apresentar(html) {
        const fragmento = document.createElement('template');
        fragmento.innerHTML = html;
        if (!fragmento.content.querySelector('[data-perfil-fragmento]')) throw new Error();
        limparEditor();
        editor.replaceChildren(fragmento.content);
        const formulario = editor.querySelector('form');
        const painel = formulario || editor.querySelector('[data-perfil-titulo]');
        titulo.textContent = painel?.dataset.perfilTitulo || tituloOriginal;
        const apagar = painel?.dataset.perfilAcao === 'apagar';
        guardar.classList.toggle('btn-danger', apagar);
        guardar.classList.toggle('btn-primary', !apagar);
        guardar.querySelector('span').textContent = apagar ? 'Apagar' : 'Guardar';
        guardar.querySelector('i').className = apagar ? 'ti ti-trash me-1' : 'ti ti-device-floppy me-1';
        aplicarModeloConfirmacao(apagar);
        guardar.classList.toggle('d-none', !formulario);
        const campos = editor.querySelectorAll('input:not([type="hidden"]), select, textarea').length;
        const fotografias = formulario?.hasAttribute('data-perfil-fotografia');
        caixa.classList.toggle('perfil-dialogo-documentos', Boolean(formulario?.hasAttribute('data-perfil-documentos')));
        const larguraMaior = fotografias || campos >= 10 || !!editor.querySelector('table');
        caixa.classList.toggle('modal-lg', (campos >= 4 || formulario?.hasAttribute('data-perfil-fotografia')) && !larguraMaior);
        caixa.classList.toggle('modal-xl', larguraMaior);
        textoCancelar.textContent = formulario ? (listaUrl ? 'Voltar à lista' : 'Cancelar') : 'Fechar';
        cancelar.toggleAttribute('data-bs-dismiss', !formulario || !listaUrl);
        if (cancelar.hasAttribute('data-bs-dismiss')) cancelar.setAttribute('data-bs-dismiss', 'modal');

        formulario?.querySelectorAll('button[type="submit"], input[type="submit"]').forEach(botao => {
            botao.closest('[data-perfil-acoes]')?.classList.add('d-none');
            botao.classList.add('d-none');
        });
        const fragmentoInserido = editor.querySelector('[data-perfil-fragmento]');
        guardar.disabled = false;
        if (fotografias) editorFotosPessoal.iniciar(formulario, guardar);
        iniciarEditorPerfil(fragmentoInserido);
        iniciarCascatasPerfil(fragmentoInserido, erro => mostrarEstado(erro));
        if (apoioPendente) {
            const botaoApoio = fragmentoInserido.querySelector(`[data-perfil-apoio="${CSS.escape(apoioPendente)}"]`);
            apoioPendente = null;
            if (botaoApoio) setTimeout(() => botaoApoio.click(), 150);
        }
        const datas = fragmentoInserido.querySelectorAll(
            'input[type="date"], input[type="datetime-local"], input[data-gesrud-data-portugues]'
        );
        if (datas.length) {
            window.GesruCalendario?.inicializar(datas, {position: posicionarCalendarioPerfil});
        }
        mostrarEstado('');
        corpo.scrollTop = 0;
        dialogo.handleUpdate();
        editor.querySelector('.is-invalid')?.focus();
    }

    async function carregar(url) {
        pedido?.abort();
        const atual = new AbortController();
        pedido = atual;
        limparEditor();
        mostrarEstado('A carregar…');
        try {
            const resposta = await fetch(url, {headers: cabecalhos, signal: atual.signal, cache: 'no-store'});
            if (!resposta.ok || resposta.redirected) throw new Error();
            const html = await resposta.text();
            if (pedido !== atual) return;
            apresentar(html);
            if (!editor.querySelector('form')) listaUrl = url;
        } catch (erro) {
            if (erro.name !== 'AbortError') mostrarEstado('Não foi possível abrir esta edição.');
        }
    }

    function abrir(url, link) {
        origem = link;
        blocoId = link?.closest('.detalhe-bloco')?.id;
        tituloOriginal = link ? 'Editar ' + link.dataset.editarPerfil : 'Editar ficha';
        titulo.textContent = tituloOriginal;
        dialogo.show();
        carregar(url);
    }

    corpo.addEventListener('scroll', () => {
        for (const campo of editor.querySelectorAll('input')) {
            if (campo._flatpickr?.isOpen) posicionarCalendarioPerfil(campo._flatpickr);
        }
    }, {passive: true});

    ficha.addEventListener('click', evento => {
        const link = evento.target.closest('a[data-editar-perfil]');
        if (!link || evento.button !== 0 || evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
        evento.preventDefault();
        abrir(link.href, link);
    });

    editor.addEventListener('click', evento => {
        const botao = evento.target.closest('[data-perfil-url]');
        if (!botao || aGuardar) return;
        evento.preventDefault();
        carregar(botao.href || botao.dataset.perfilUrl);
    });
    cancelar.addEventListener('click', () => {
        if (!cancelar.hasAttribute('data-bs-dismiss') && listaUrl && !aGuardar) carregar(listaUrl);
    });
    guardar.addEventListener('click', () => editor.querySelector('form')?.requestSubmit());

    // Aviso de sucesso por cima da ficha (desaparece sozinho)
    const aviso = document.getElementById('perfil-mensagem');
    let temporizadorAviso;
    function mostrarSucesso(texto) {
        if (!aviso) return;
        aviso.querySelector('[data-perfil-mensagem-texto]').textContent = texto;
        aviso.hidden = false;
        clearTimeout(temporizadorAviso);
        temporizadorAviso = setTimeout(() => { aviso.hidden = true; }, 6000);
    }
    aviso?.querySelector('[data-perfil-mensagem-fechar]')?.addEventListener('click', () => { aviso.hidden = true; });

    async function atualizarDetalhe() {
        const url = new URL(window.location.href);
        url.searchParams.delete('editar');
        const resposta = await fetch(url, {cache: 'no-store'});
        if (!resposta.ok || resposta.redirected) throw new Error();
        const html = new DOMParser().parseFromString(await resposta.text(), 'text/html');
        const atualizado = html.getElementById(ficha.id);
        if (!atualizado) throw new Error();

        const topo = document.getElementById(blocoId)?.getBoundingClientRect().top;
        ficha.replaceChildren(...atualizado.childNodes);
        for (const avatar of document.querySelectorAll('[data-foto-utilizador]')) {
            const novoAvatar = html.querySelector(`[data-foto-utilizador="${avatar.dataset.fotoUtilizador}"]`);
            if (novoAvatar) avatar.setAttribute('src', novoAvatar.getAttribute('src'));
        }
        const bloco = document.getElementById(blocoId);
        if (topo !== undefined && bloco) window.scrollBy(0, bloco.getBoundingClientRect().top - topo);
        origem = bloco?.querySelector('[data-editar-perfil]');
    }

    editor.addEventListener('submit', async evento => {
        evento.preventDefault();
        if (aGuardar) return;
        const form = evento.target;
        const fotografias = form.hasAttribute('data-perfil-fotografia');
        if (fotografias && form.querySelector('[data-foto-fundo-pendente]')) return;
        if (editor.querySelector('[data-perfil-cascata-pendente]')) {
            mostrarEstado('Aguarde pelo carregamento das opções dependentes.');
            return;
        }
        aGuardar = true;
        guardar.disabled = true;
        if (fotografias) form.inert = true;
        mostrarEstado('A guardar…');
        let gravado = false;
        try {
            const dados = fotografias ? await editorFotosPessoal.preparar(form) : new FormData(form);
            const resposta = await fetch(form.action, {
                method: 'POST', headers: cabecalhos, body: dados,
            });
            if (fotografias && resposta.status === 400 && resposta.headers.get('Content-Type')?.includes('application/json')) {
                const {erros} = await resposta.json();
                for (const painel of form.querySelectorAll('[data-foto-editor]')) {
                    painel.querySelector('[data-foto-erro]').textContent = (erros?.[painel.dataset.campo] || []).join(' ');
                }
                mostrarEstado((erros?.__all__ || []).join(' '));
                return;
            }
            if (!resposta.ok || resposta.redirected) throw new Error();
            if (resposta.status !== 204) {
                apresentar(await resposta.text());
                return;
            }

            gravado = true;
            const apagou = modal.classList.contains('pa-confirm-modal');
            limparEditor();
            await atualizarDetalhe();
            const mensagem = resposta.headers.get('X-Perfil-Mensagem');
            mostrarSucesso(mensagem ? decodeURIComponent(mensagem)
                : (apagou ? 'Registo apagado com sucesso.' : 'Dados guardados com sucesso.'));
            aGuardar = false;
            if (listaUrl) carregar(listaUrl);
            else dialogo.hide();
        } catch {
            mostrarEstado(gravado
                ? 'A alteração foi guardada. Atualize a página para ver os dados.'
                : 'Não foi possível guardar a alteração.');
        } finally {
            aGuardar = false;
            guardar.disabled = false;
            if (fotografias) form.inert = false;
        }
    });

    modal.addEventListener('hide.bs.modal', evento => {
        if (aGuardar) evento.preventDefault();
    });
    modal.addEventListener('hidden.bs.modal', () => {
        pedido?.abort();
        pedido = null;
        listaUrl = null;
        limparEditor();
        cancelar.setAttribute('data-bs-dismiss', 'modal');
        textoCancelar.textContent = 'Fechar';
        origem?.focus({preventScroll: true});
    });

    const pagina = new URL(window.location.href);
    const edicao = pagina.searchParams.get('editar');
    const base = pagina.pathname.replace(/detalhe\/$/, 'edicao/');
    const destino = edicao && URL.canParse(edicao, pagina) ? new URL(edicao, pagina) : null;
    if (destino?.origin === pagina.origin && destino.pathname.startsWith(base)) {
        apoioPendente = pagina.searchParams.get('apoio');
        pagina.searchParams.delete('editar');
        pagina.searchParams.delete('apoio');
        history.replaceState(null, '', pagina);
        abrir(destino, [...ficha.querySelectorAll('[data-editar-perfil]')]
            .find(link => new URL(link.href).pathname === destino.pathname));
    }
});
