(() => {
    const modal = document.getElementById('modal-atribuicao-varios');
    if (!modal) return;

    const corpo = modal.querySelector('[data-atribuicao-corpo]');
    const gravar = modal.querySelector('[data-atribuicao-gravar]');
    const url = new URL(window.location.href);
    url.searchParams.set('atribuicao_varios', '1');
    let formulario;
    let ocupado = false;

    function ligarFormulario(form) {
        const linhas = [...form.querySelectorAll('[data-atribuicao-pessoa]')].map(linha => ({
            linha,
            caixa: linha.querySelector('input'),
            nome: linha.querySelector('label').textContent.trim().replace(/\s+/g, ' '),
        }));
        const pesquisa = form.querySelector('#atribuicao-pesquisa');
        const todos = form.querySelector('[data-atribuicao-todos]');
        const limpar = form.querySelector('[data-atribuicao-limpar]');
        const lista = form.querySelector('[data-atribuicao-selecao]');
        const vazio = form.querySelector('[data-atribuicao-vazio]');
        const total = form.querySelector('[data-atribuicao-total]');
        const semResultados = form.querySelector('[data-atribuicao-sem-resultados]');
        const erro = form.querySelector('[data-atribuicao-erro]');
        const tipo = form.elements.namedItem('tipo');
        const grupos = [...form.querySelectorAll('[data-atribuicao-grupo]')];
        const normalizar = valor => valor.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();

        function atualizar() {
            const selecionadas = linhas.filter(item => item.caixa.checked);
            const temCivil = selecionadas.some(item => item.linha.dataset.civil === '1');
            const grupo = form.elements.namedItem('grupo_situacao').value;
            const grupoVisivel = grupos.find(elemento => elemento.dataset.atribuicaoGrupo === grupo);
            tipo.value = grupoVisivel
                ? (grupoVisivel.querySelector('[data-atribuicao-subtipo]')?.value ?? grupoVisivel.querySelector('fieldset').dataset.atribuicaoTipo)
                : '';

            for (const item of linhas) item.linha.classList.toggle('atribuicao-marcada', item.caixa.checked);
            todos.checked = linhas.length > 0 && selecionadas.length === linhas.length;
            todos.indeterminate = selecionadas.length > 0 && selecionadas.length < linhas.length;
            lista.replaceChildren(...selecionadas.map(item => {
                const elemento = document.createElement('li');
                elemento.textContent = item.nome;
                elemento.title = item.nome;
                return elemento;
            }));
            lista.hidden = !selecionadas.length;
            vazio.hidden = Boolean(selecionadas.length);
            total.textContent = `${selecionadas.length} ${selecionadas.length === 1 ? 'selecionada' : 'selecionadas'}`;

            for (const elemento of grupos) {
                elemento.hidden = elemento !== grupoVisivel;
                for (const painel of elemento.querySelectorAll('[data-atribuicao-tipo]')) {
                    painel.disabled = painel.hidden = painel.dataset.atribuicaoTipo !== tipo.value;
                    const civil = painel.querySelector('[data-atribuicao-civil]');
                    civil.hidden = !temCivil;
                    civil.querySelector('select').disabled = !temCivil;

                    const formacao = painel.querySelector('[data-atribuicao-formacao]');
                    if (formacao) {
                        const secform = painel.querySelector('[name$="-secform"]');
                        formacao.hidden = !secform.checked;
                        formacao.querySelector('select').disabled = !secform.checked;
                    }
                }
            }
            gravar.disabled = ocupado || !tipo.value || !selecionadas.length;
            limpar.disabled = ocupado;
        }

        pesquisa.addEventListener('input', () => {
            const termos = normalizar(pesquisa.value.trim()).split(/\s+/);
            for (const item of linhas) {
                item.linha.hidden = !termos.every(termo => normalizar(item.nome).includes(termo));
            }
            semResultados.hidden = linhas.some(item => !item.linha.hidden);
        });
        pesquisa.addEventListener('keydown', evento => {
            if (evento.key === 'Enter') evento.preventDefault();
        });
        todos.addEventListener('change', () => {
            for (const item of linhas) item.caixa.checked = todos.checked;
        });
        limpar.addEventListener('click', () => {
            form.reset();
            erro.hidden = true;
            pesquisa.dispatchEvent(new Event('input'));
            atualizar();
            pesquisa.focus();
        });

        form.addEventListener('click', evento => {
            const linha = evento.target.closest('[data-atribuicao-pessoa]');
            if (linha && !evento.target.closest('input, label')) linha.querySelector('input').click();
        });
        form.addEventListener('change', atualizar);
        form.addEventListener('submit', async evento => {
            evento.preventDefault();
            if (ocupado || gravar.disabled) return;
            ocupado = true;
            erro.hidden = true;
            atualizar();

            try {
                const resposta = await fetch(url, {method: 'POST', body: new FormData(form)});
                const resultado = await resposta.json();
                if (resposta.ok && resultado.ok) {
                    window.location.reload();
                    return;
                }
                throw new Error(resultado.erro || 'Não foi possível guardar a atribuição.');
            } catch (falha) {
                erro.textContent = falha instanceof SyntaxError || falha instanceof TypeError
                    ? 'Não foi possível guardar a atribuição. Tente novamente.'
                    : falha.message;
                erro.hidden = false;
                erro.focus();
                ocupado = false;
                atualizar();
            }
        });
        atualizar();
    }

    modal.addEventListener('shown.bs.modal', async () => {
        if (formulario) {
            formulario.querySelector('#atribuicao-pesquisa').focus();
            return;
        }

        const estado = modal.querySelector('[data-atribuicao-estado]');
        estado.className = 'text-body-secondary';
        estado.textContent = 'A carregar pessoal…';
        try {
            const resposta = await fetch(url, {cache: 'no-store'});
            if (!resposta.ok || resposta.redirected) throw new Error();
            const fragmento = new DOMParser().parseFromString(await resposta.text(), 'text/html');
            const form = fragmento.querySelector('[data-atribuicao-form]');
            if (!form) throw new Error();
            corpo.replaceChildren(form);
            ligarFormulario(form);
            formulario = form;
            if (modal.classList.contains('show')) form.querySelector('#atribuicao-pesquisa').focus();
        } catch {
            estado.className = 'alert alert-danger mb-0';
            estado.textContent = 'Não foi possível carregar o pessoal. Feche o modal e tente novamente.';
            corpo.replaceChildren(estado);
        }
    });
})();
