document.addEventListener('DOMContentLoaded', function () {
    'use strict';
    const root = document.getElementById('sf-importacao');
    if (!root) return;
    const config = JSON.parse(document.getElementById('sf-config').textContent);
    const $ = window.jQuery;
    const registos = document.getElementById('sf-registos');
    const fonte = document.getElementById('sf-fonte');
    const batchButton = document.getElementById('sf-guardar-todos');
    let bulk = false, pending = 0, analysing = false;
    let curso = null, courseBusy = false, validationWarning = false;
    const excluded = new Set();
    const field = (node, name) => node.querySelector('[name="' + name + '"]');
    const editableRows = () => Array.from(registos.children).filter(row => !row.dataset.ativo);
    function renderCourse() {
        document.getElementById('sf-curso-indicacao').hidden = !curso;
        document.getElementById('sf-curso-titulo').textContent = curso ? curso.titulo + ' · ' + curso.diploma : '';
        Array.from(registos.children).forEach(row => {
            let button = row.querySelector('.sf-curso-toggle');
            if (!curso || !row.dataset.userId) { if (button) button.remove(); return; }
            if (!button) {
                button = document.createElement('button');
                button.type = 'button'; button.className = 'btn btn-sm btn-info sf-curso-toggle';
                row.querySelector('.sf-actions').append(button);
            }
            button.textContent = excluded.has(row.dataset.userId) ? 'Adicionar à Formação' : 'Retirar da Formação';
            button.classList.toggle('btn-danger', !excluded.has(row.dataset.userId));
            button.classList.toggle('btn-info', excluded.has(row.dataset.userId));
            button.disabled = courseBusy || bulk || pending > 0 || analysing;
        });
    }
    function openCourse() {
        if (courseBusy || pending || bulk || analysing) return;
        document.getElementById('sf-curso-escolha').value = curso ? curso.id : '';
        document.getElementById('sf-curso-diploma').value = curso ? curso.diploma : '';
        if ($ && $.fn.select2) $('#sf-curso-escolha, #sf-curso-diploma').trigger('change.select2');
        document.getElementById('sf-curso-erros').textContent = '';
        $('#sf-modal-curso').modal('show');
    }
    async function courseRequest(action, ids, selection) {
        const data = new FormData(); data.set('acao', action);
        ids.forEach(id => data.append('user_ids', id));
        if (action === 'curso_guardar') ids.filter(id => excluded.has(id)).forEach(id => data.append('excluded_ids', id));
        data.set('formacao_em_curso', selection ? selection.id : curso.id);
        data.set('diploma_certificado', selection ? selection.diploma : curso.diploma);
        if (curso) data.set('curso_anterior', curso.id);
        return post(data);
    }
    function mensagem(text, error) {
        const box = document.getElementById('sf-mensagem');
        box.className = 'alert ' + (error ? 'alert-warning' : 'alert-success');
        box.textContent = text;
    }
    function counts() {
        const rows = Array.from(registos.children);
        const novos = rows.filter(row => !row.dataset.userId).length;
        const editable = editableRows();
        document.getElementById('sf-total').textContent = rows.length;
        document.getElementById('sf-conta-existentes').textContent = rows.length - novos;
        document.getElementById('sf-conta-novos').textContent = novos;
        batchButton.disabled = bulk || pending > 0 || analysing || !editable.length;
        batchButton.textContent = bulk ? 'A gravar…' : novos === editable.length && novos > 0 ? 'Inserir todos' : novos === 0 ? 'Atualizar todos' : 'Inserir / atualizar todos';
        document.getElementById('sf-abrir').disabled = bulk || pending > 0 || analysing || courseBusy;
        document.getElementById('sf-adicionar').disabled = bulk || pending > 0 || analysing || courseBusy;
        if (courseBusy) batchButton.disabled = true;
        const ready = rows.length > 0 && novos === 0;
        document.getElementById('sf-associar-curso').hidden = !ready || !!curso;
        ['sf-associar-curso', 'sf-curso-editar', 'sf-curso-apagar'].forEach(id => {
            document.getElementById(id).disabled = !ready || bulk || pending > 0 || analysing || courseBusy;
        });
        renderCourse();
        root.querySelectorAll('.sf-column-select').forEach(select => {
            select.disabled = bulk || pending > 0 || analysing || courseBusy || !editable.length;
        });
    }
    function filters(node, clear) {
        const situacao = field(node, 'situacao_geral'), posto = field(node, 'posto_categoria_civil');
        const ramo = field(node, 'ramo');
        const forma = field(node, 'forma_prestacao_servico');
        if (!posto || !forma || node.dataset.ativo) return;
        const ramoEscolhido = ramo ? ramo.value : 'Exército';
        const postoEscolhido = posto.value;
        const options = [new Option('---------', '')];
        config.postos.forEach(p => {
            const designacao = p.designacoes && p.designacoes[ramoEscolhido];
            if (!designacao || String(p.situacao) !== situacao.value) return;
            options.push(new Option(designacao, String(p.id)));
        });
        // Reconstruir as opções evita manter abreviaturas antigas no select nativo.
        posto.replaceChildren(...options);
        posto.value = options.some(option => option.value === postoEscolhido) ? postoEscolhido : '';
        Array.from(forma.options).forEach(o => {
            const f = config.formas.find(f => String(f.id) === o.value);
            o.hidden = o.disabled = !!o.value && (!f || (ramo?.value !== 'Marinha' && !f.postos.includes(Number(posto.value))));
        });
        if (clear && forma.selectedOptions[0] && forma.selectedOptions[0].disabled) forma.value = '';
    }
    function filterRows() {
        const q = document.getElementById('sf-filtro').value.toLocaleLowerCase();
        Array.from(registos.children).forEach(row => {
            const name = field(row, 'nome'), apelido = field(row, 'apelido_em_uso');
            row.hidden = ![row.dataset.nim, name ? name.value : '', apelido ? apelido.value : ''].join(' ').toLocaleLowerCase().includes(q);
        });
    }
    async function post(data) {
        data.set('csrfmiddlewaretoken', fonte.querySelector('[name=csrfmiddlewaretoken]').value);
        const response = await fetch(root.dataset.url, {method: 'POST', body: data, credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}});
        if (response.redirected) throw new Error('A sessão expirou ou não tem acesso. Atualize a página.');
        let result;
        try { result = await response.json(); } catch (_) {
            throw new Error(response.status >= 500
                ? 'O servidor encontrou um erro ao processar o pedido (HTTP ' + response.status + '). Não foi possível confirmar a gravação.'
                : 'Não foi possível obter a resposta do servidor (HTTP ' + response.status + ').');
        }
        if (!response.ok || !result.ok) throw result;
        return result;
    }
    function errors(node, error, box) {
        node.querySelectorAll('.sf-invalid').forEach(el => el.classList.remove('sf-invalid'));
        const messages = [];
        if (error.errors) Object.entries(error.errors).forEach(([name, values]) => {
            const el = field(node, name);
            if (el) el.classList.add('sf-invalid');
            messages.push(...values);
        });
        box.textContent = messages.join(' ') || error.message || 'Não foi possível gravar. Tente novamente.';
    }
    function dataFrom(row) {
        const data = new FormData();
        row.querySelectorAll('input[name], select[name]').forEach(el => data.set(el.name, el.value));
        data.set('acao', 'guardar');
        if (row.dataset.userId) data.set('user_id', row.dataset.userId);
        return data;
    }
    function validateTable(focus = true) {
        let firstInvalid = null, invalidRows = 0;
        const labels = {nim: 'NIM', nome: 'Nome', apelido_em_uso: 'Apelido', genero: 'Género', ramo: 'Ramo',
            situacao_geral: 'Situação geral', posto_categoria_civil: 'Posto',
            forma_prestacao_servico: 'Regime', data_colocacao_subunidade: 'Data de apresentação',
            situacao_atual: 'Situação atual', unidade_estabelecimento_orgao: 'U/E/O'};
        editableRows().forEach(row => {
            const missing = [];
            row.querySelectorAll('.sf-invalid').forEach(el => el.classList.remove('sf-invalid'));
            Object.entries(labels).forEach(([name, label]) => {
                const el = field(row, name);
                if (!el || !el.value.trim() || (el.selectedOptions && el.selectedOptions[0]?.disabled)) {
                    missing.push(label);
                    if (el) {
                        el.classList.add('sf-invalid');
                        if (!firstInvalid && el.type !== 'hidden') firstInvalid = el;
                    }
                }
            });
            row.querySelector('.sf-erros').textContent = missing.length ? 'Preencha: ' + missing.join(', ') + '.' : '';
            if (missing.length) invalidRows++;
        });
        if (!invalidRows) {
            if (validationWarning) mensagem('');
            validationWarning = false;
            return true;
        }
        validationWarning = true;
        if (!focus) {
            mensagem('Existem campos obrigatórios por preencher em ' + invalidRows + ' linha(s). Corrija os campos assinalados antes de gravar.', true);
            return false;
        }
        document.getElementById('sf-filtro').value = '';
        filterRows();
        mensagem('Existem campos obrigatórios por preencher em ' + invalidRows + ' linha(s). Corrija os campos assinalados antes de gravar.', true);
        if (firstInvalid) { firstInvalid.focus(); firstInvalid.scrollIntoView({block: 'center'}); }
        return false;
    }
    function lock(node) {
        const states = Array.from(node.querySelectorAll('input,select,button')).map(el => [el, el.disabled]);
        states.forEach(([el]) => el.disabled = true);
        return () => states.forEach(([el, disabled]) => el.disabled = disabled);
    }
    async function saveRow(row) {
        if (row.dataset.saving || row.dataset.ativo) return false;
        const data = dataFrom(row);
        row.dataset.saving = '1'; pending++; counts();
        const unlock = lock(row);
        try {
            const result = await post(data);
            const holder = document.createElement('tbody'); holder.innerHTML = result.html;
            const replacement = holder.firstElementChild;
            if (curso && !row.dataset.userId) excluded.add(String(result.id));
            row.replaceWith(replacement);
            filters(replacement, false);
            if (bulk) lock(replacement);
            filterRows();
            return true;
        } catch (error) {
            errors(row, error, row.querySelector('.sf-erros')); return false;
        } finally {
            delete row.dataset.saving; pending--; unlock(); counts();
        }
    }
    function openImport() { if (!pending && !bulk && !analysing && !courseBusy) $('#sf-modal-importar').modal('show'); }
    document.getElementById('sf-abrir').addEventListener('click', openImport);
    document.getElementById('sf-comecar').addEventListener('click', openImport);
    document.getElementById('sf-adicionar').addEventListener('click', () => {
        if (pending || bulk || analysing || courseBusy) return;
        const row = document.getElementById('sf-linha-manual').content.querySelector('tr').cloneNode(true);
        registos.prepend(row);
        filters(row, false);
        document.getElementById('sf-filtro').value = '';
        filterRows();
        document.getElementById('sf-vazio').hidden = true;
        document.getElementById('sf-resultados').hidden = false;
        counts();
        field(row, 'nim').focus();
    });
    fonte.addEventListener('submit', async event => {
        event.preventDefault();
        const button = document.getElementById('sf-analisar');
        if (analysing || pending || bulk) return;
        analysing = true; button.disabled = true; button.textContent = 'A analisar…'; counts();
        const unlock = lock(registos);
        document.getElementById('sf-fonte-erros').textContent = '';
        const data = new FormData(fonte); data.set('acao', 'analisar');
        try {
            const result = await post(data);
            registos.innerHTML = result.registos;
            curso = null; excluded.clear(); validationWarning = false;
            Array.from(registos.children).forEach(row => filters(row, false));
            document.getElementById('sf-vazio').hidden = true;
            document.getElementById('sf-resultados').hidden = false;
            mensagem(result.total + ' militares identificados. ' + (result.avisos.join(' ') || 'Reveja os dados antes de inserir ou atualizar. Os Ativos são apenas de consulta.'), result.avisos.length > 0);
            filterRows(); $('#sf-modal-importar').modal('hide');
        } catch (error) { errors(fonte, error, document.getElementById('sf-fonte-erros')); }
        finally { unlock(); analysing = false; button.disabled = false; button.textContent = 'Analisar lista'; counts(); }
    });
    registos.addEventListener('input', event => {
        if (['nome', 'apelido_em_uso'].includes(event.target.name)) {
            const input = event.target, start = input.selectionStart, end = input.selectionEnd;
            input.value = input.value.toUpperCase();
            input.setSelectionRange(start, end);
        }
        const row = event.target.closest('tr');
        if (row && event.target.name === 'nim') row.dataset.nim = event.target.value;
        if (row && !row.dataset.ativo) row.dataset.dirty = '1';
        if (validationWarning) validateTable(false);
    });
    registos.addEventListener('change', event => {
        const row = event.target.closest('tr');
        if (!row || row.dataset.ativo) return;
        row.dataset.dirty = '1';
        if (['ramo', 'situacao_geral', 'posto_categoria_civil'].includes(event.target.name)) filters(row, true);
        if (validationWarning) validateTable(false);
    });
    registos.addEventListener('click', async event => {
        const button = event.target.closest('button');
        if (!button || bulk || analysing || courseBusy) return;
        const row = button.closest('tr');
        if (row && button.classList.contains('sf-curso-toggle')) {
            if (pending || !curso) return;
            const id = row.dataset.userId, adding = excluded.has(id);
            courseBusy = true; counts();
            const unlock = lock(registos);
            try {
                await courseRequest(adding ? 'curso_adicionar' : 'curso_retirar', [id]);
                if (adding) excluded.delete(id); else excluded.add(id);
                mensagem(adding ? 'Formando adicionado à formação.' : 'Formando retirado da formação.');
            } catch (error) { mensagem(error.message || 'Não foi possível alterar a associação.', true); }
            finally { unlock(); courseBusy = false; counts(); }
            return;
        }
        if (!row || row.dataset.ativo || row.dataset.saving) return;
        if (button.classList.contains('sf-retirar')) { row.remove(); if (validationWarning) validateTable(false); counts(); }
        if (button.classList.contains('sf-guardar')) {
            if (pending || !validateTable()) return;
            const existente = !!row.dataset.userId;
            if (await saveRow(row)) mensagem(existente ? 'Dados do formando atualizados.' : 'Formando inserido. Pode agora atualizar os dados nesta mesma linha.');
        }
    });
    batchButton.addEventListener('click', async () => {
        if (bulk || pending || analysing || courseBusy) return;
        const rows = editableRows();
        if (!rows.length) return;
        if (!validateTable()) return;
        bulk = true; counts(); let inserted = 0, updated = 0, failed = 0;
        const unlock = lock(registos);
        try {
            for (const row of rows) {
                const existente = !!row.dataset.userId;
                if (await saveRow(row)) { if (existente) updated++; else inserted++; }
                else failed++;
            }
        } finally {
            unlock(); bulk = false;
            // As linhas substituídas durante a gravação não pertencem ao snapshot inicial.
            editableRows().forEach(row => row.querySelectorAll('input,select,button').forEach(el => el.disabled = false));
            editableRows().forEach(row => filters(row, false));
            counts();
        }
        mensagem(inserted + ' inseridos e ' + updated + ' atualizados.' + (failed ? ' ' + failed + ' com erro: corrija os campos assinalados.' : ' Gravação concluída.'), failed > 0);
    });
    document.getElementById('sf-filtro').addEventListener('input', filterRows);
    root.querySelectorAll('.sf-column-select').forEach(select => {
        const name = select.dataset.field;
        if (select.type === 'date') {
            select.addEventListener('change', () => {
                if (!select.value || !select.validity.valid || bulk || pending || analysing || courseBusy) return;
                editableRows().forEach(row => {
                    field(row, name).value = select.value;
                    row.dataset.dirty = '1';
                });
                select.value = '';
                if (validationWarning) validateTable(false);
                else mensagem('Data de apresentação aplicada a todos os formandos editáveis. Grave para confirmar.');
            });
            return;
        }
        const source = field(document.getElementById('sf-linha-manual').content, name);
        Array.from(source.options).filter(option => option.value).forEach(option => {
            const copy = option.cloneNode(true);
            copy.selected = false; copy.removeAttribute('selected');
            if (name === 'posto_categoria_civil') {
                const posto = config.postos.find(p => String(p.id) === copy.value);
                const marinha = posto && posto.designacoes && posto.designacoes.Marinha;
                if (marinha && marinha !== copy.textContent.trim()) copy.textContent += ' / ' + marinha + ' (Marinha)';
            }
            select.append(copy);
        });
        select.addEventListener('change', () => {
            if (!select.value || bulk || pending || analysing || courseBusy) return;
            let changed = 0, skipped = 0;
            editableRows().forEach(row => {
                if (name === 'posto_categoria_civil') {
                    const posto = config.postos.find(p => String(p.id) === select.value);
                    field(row, 'situacao_geral').value = String(posto.situacao);
                    filters(row, true);
                }
                const target = field(row, name);
                const option = Array.from(target.options).find(option => option.value === select.value);
                if (!option || option.disabled) { skipped++; return; }
                target.value = select.value;
                filters(row, true);
                row.dataset.dirty = '1'; changed++;
            });
            select.value = '';
            if (validationWarning) validateTable(false);
            else mensagem(changed + ' formando(s) alterados. Grave para confirmar.' + (skipped ? ' ' + skipped + ' sem alteração: o regime não é compatível com o posto.' : ''), skipped > 0);
        });
    });
    if ($ && $.fn.select2) {
        $('#sf-curso-escolha, #sf-curso-diploma').select2({
            width: '100%', dropdownParent: $('#sf-modal-curso'), minimumResultsForSearch: 0,
            language: {noResults: () => 'Sem resultados', searching: () => 'A pesquisar…'}
        });
        $('#sf-modal-curso').on('shown.bs.modal', () => $('#sf-curso-escolha').trigger('change.select2'));
    }
    document.getElementById('sf-associar-curso').addEventListener('click', openCourse);
    document.getElementById('sf-curso-editar').addEventListener('click', openCourse);
    document.getElementById('sf-curso-form').addEventListener('submit', async event => {
        event.preventDefault();
        if (courseBusy || pending || bulk || analysing) return;
        const rows = Array.from(registos.children);
        if (!rows.length || rows.some(row => !row.dataset.userId)) return;
        const selection = {id: document.getElementById('sf-curso-escolha').value, diploma: document.getElementById('sf-curso-diploma').value};
        const ids = rows.map(row => row.dataset.userId);
        courseBusy = true; counts();
        const unlock = lock(registos), unlockForm = lock(event.target);
        try {
            const result = await courseRequest('curso_guardar', ids, selection);
            curso = result.curso;
            $('#sf-modal-curso').modal('hide');
            mensagem('Curso associado aos formandos.');
        } catch (error) { document.getElementById('sf-curso-erros').textContent = error.message || 'Não foi possível associar o curso.'; }
        finally { unlock(); unlockForm(); courseBusy = false; counts(); }
    });
    document.getElementById('sf-curso-apagar').addEventListener('click', async () => {
        if (!curso || courseBusy || pending || bulk || analysing) return;
        courseBusy = true; counts(); const unlock = lock(registos);
        try {
            await courseRequest('curso_apagar', Array.from(registos.children).map(row => row.dataset.userId));
            curso = null; excluded.clear(); mensagem('Associação ao curso retirada dos formandos desta tabela.');
        } catch (error) { mensagem(error.message || 'Não foi possível retirar a associação.', true); }
        finally { unlock(); courseBusy = false; counts(); }
    });
    window.addEventListener('beforeunload', event => {
        if (pending || analysing || courseBusy || registos.querySelector('.sf-candidato, [data-dirty="1"]')) { event.preventDefault(); event.returnValue = ''; }
    });
    counts();
});
