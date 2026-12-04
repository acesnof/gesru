document.addEventListener('DOMContentLoaded', () => {
    const pagina = document.getElementById('admissoes');
    const linhas = [...pagina.querySelectorAll('[data-admissao-id]')];
    const porId = new Map(linhas.map(linha => [linha.dataset.admissaoId, linha]));
    const termo = document.getElementById('admissoes-termo');
    const contador = document.getElementById('admissoes-contador');
    const vazio = document.getElementById('admissoes-vazio');
    const todos = document.getElementById('admissoes-selecionar-todos');
    const lote = document.getElementById('admissoes-lote');
    const filtroEstado = document.getElementById('admissoes-filtro-estado');
    const normalizar = texto => texto.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLocaleLowerCase('pt');
    const textoPorLinha = new Map(linhas.map(linha => [
        linha, normalizar([...linha.querySelectorAll('[data-admissao-pesquisa]')].map(celula => celula.textContent).join(' ')),
    ]));
    const selecionadas = () => linhas.filter(linha => !linha.hidden && linha.querySelector('.admissoes-selecionar')?.checked);

    function atualizarSelecao() {
        if (!lote) return;
        const total = selecionadas().length;
        const visiveis = linhas.filter(linha => !linha.hidden).length;
        lote.disabled = total === 0;
        lote.querySelector('span').textContent = total;
        todos.checked = visiveis > 0 && total === visiveis;
        todos.indeterminate = total > 0 && total < visiveis;
        todos.disabled = visiveis === 0;
    }

    function filtrar() {
        const palavras = normalizar(termo.value.trim()).split(/\s+/u);
        let total = 0;
        for (const linha of linhas) {
            const completo = [...linha.querySelectorAll('[data-verificacao]')].every(item => item.dataset.confirmada === '1');
            const estadoAplicado = filtroEstado.dataset.estadoAplicado;
            const corresponde = estadoAplicado === 'todos' || completo === (estadoAplicado === 'completos');
            linha.hidden = !corresponde || !palavras.every(palavra => textoPorLinha.get(linha).includes(palavra));
            const caixa = linha.querySelector('.admissoes-selecionar');
            if (linha.hidden && caixa) caixa.checked = false;
            if (!linha.hidden) total++;
        }
        contador.textContent = total === 1 ? '1 registo' : `${total} registos`;
        vazio.hidden = total !== 0;
        atualizarSelecao();
    }

    termo.addEventListener('input', filtrar);
    filtroEstado.addEventListener('change', () => filtroEstado.form.requestSubmit());
    filtrar();
    if (!lote) return;

    todos.addEventListener('change', () => {
        for (const linha of linhas) {
            if (!linha.hidden) linha.querySelector('.admissoes-selecionar').checked = todos.checked;
        }
        atualizarSelecao();
    });
    pagina.addEventListener('change', evento => {
        if (evento.target.matches('.admissoes-selecionar')) atualizarSelecao();
    });

    const painel = document.getElementById('admissoes-modal');
    const modal = bootstrap.Modal.getOrCreateInstance(painel);
    const conteudo = document.getElementById('admissoes-modal-conteudo');
    const estado = document.getElementById('admissoes-modal-estado');
    const titulo = document.getElementById('admissoes-modal-titulo');
    const guardar = document.getElementById('admissoes-guardar');
    const confirmacao = document.getElementById('admissoes-confirmacao');
    let pedido;
    let aGuardar = false;

    function mostrarEstado(texto, erro = false) {
        estado.textContent = texto;
        estado.hidden = !texto;
        estado.classList.toggle('text-danger', erro);
    }

    function abrir(texto) {
        pedido?.abort();
        conteudo.replaceChildren();
        guardar.disabled = true;
        titulo.textContent = texto;
        mostrarEstado('');
        modal.show();
    }

    pagina.addEventListener('click', async evento => {
        const botao = evento.target.closest('[data-admissao-editar]');
        if (!botao) return;
        abrir('Editar verificações');
        mostrarEstado('A carregar…');
        const atual = new AbortController();
        pedido = atual;
        try {
            const resposta = await fetch(botao.dataset.admissaoEditar, {signal: atual.signal, cache: 'no-store'});
            if (!resposta.ok || resposta.redirected) throw new Error();
            const html = await resposta.text();
            if (atual.signal.aborted) return;
            conteudo.innerHTML = html;
            guardar.disabled = false;
            mostrarEstado('');
        } catch {
            if (!atual.signal.aborted) mostrarEstado('Não foi possível carregar as verificações.', true);
        }
    });

    lote.addEventListener('click', () => {
        const pessoas = selecionadas();
        if (!pessoas.length) return;
        abrir('Editar verificações em lote');
        const modelo = document.getElementById('admissoes-form-lote');
        conteudo.append(modelo.content.cloneNode(true));
        const form = conteudo.querySelector('form');
        form.querySelector('[data-admissoes-lote-total]').textContent = pessoas.length;
        for (const linha of pessoas) {
            const campo = document.createElement('input');
            campo.type = 'hidden';
            campo.name = 'pessoas';
            campo.value = linha.dataset.admissaoId;
            form.append(campo);
        }
        guardar.disabled = false;
    });

    guardar.addEventListener('click', () => conteudo.querySelector('form')?.requestSubmit());
    conteudo.addEventListener('submit', async evento => {
        evento.preventDefault();
        if (aGuardar) return;
        aGuardar = guardar.disabled = true;
        mostrarEstado('A guardar…');
        try {
            const form = evento.target;
            const resposta = await fetch(form.action, {method: 'POST', body: new FormData(form)});
            if (resposta.redirected) throw new Error();
            const dados = await resposta.json();
            if (!resposta.ok) {
                mostrarEstado(Object.values(dados.erros || {}).flat().join(' ') || 'Não foi possível guardar as verificações.', true);
                return;
            }
            for (const [id, estados] of Object.entries(dados.estados)) {
                for (const indicador of porId.get(id).querySelectorAll('[data-verificacao]')) {
                    const confirmado = estados[indicador.dataset.verificacao];
                    indicador.dataset.confirmada = confirmado ? '1' : '0';
                    indicador.setAttribute('aria-label', confirmado ? 'Sim' : 'Não');
                    indicador.classList.toggle('bg-success-subtle', confirmado);
                    indicador.classList.toggle('text-success', confirmado);
                    indicador.classList.toggle('bg-danger-subtle', !confirmado);
                    indicador.classList.toggle('text-danger', !confirmado);
                    indicador.firstElementChild.className = confirmado ? 'ti ti-check' : 'ti ti-x';
                }
            }
            filtrar();
            atualizaConfirmacao(Object.keys(dados.estados).length);
            aGuardar = false;
            modal.hide();
        } catch {
            mostrarEstado('Não foi possível guardar as verificações.', true);
        } finally {
            aGuardar = guardar.disabled = false;
        }
    });

    function atualizaConfirmacao(total) {
        confirmacao.hidden = false;
        confirmacao.textContent = total === 1 ? 'Verificações guardadas.' : `Verificações atualizadas em ${total} pessoas.`;
    }

    painel.addEventListener('hide.bs.modal', evento => {
        if (aGuardar) evento.preventDefault();
        else pedido?.abort();
    });
});
