document.addEventListener('DOMContentLoaded', function () {
    'use strict';
    const root = document.getElementById('sf-importacao');
    if (!root) return;
    const config = JSON.parse(document.getElementById('sf-config').textContent);
    const $ = window.jQuery;
    // Bootstrap 5: abrir/fechar modais sem depender do plugin jQuery
    const modalBs = (seletor, acao) => { const el = document.querySelector(seletor); if (el) bootstrap.Modal.getOrCreateInstance(el)[acao](); };
    const registos = document.getElementById('sf-registos');
    const fonte = document.getElementById('sf-fonte');
    const batchButton = document.getElementById('sf-guardar-todos');
    let bulk = false, pending = 0, analysing = false;
    let curso = null, courseBusy = false, validationWarning = false;
    const excluded = new Set();
    let coursePreview = null, previewVersion = 0;
    let progressRequest = 0;
    const field = (node, name) => node.querySelector('[name="' + name + '"]');
    const editableRows = () => Array.from(registos.children).filter(row => !row.dataset.ativo && !row.dataset.verificarNim);
    function applyCourse(value) {
        curso = value;
        renderCourse();
    }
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
            button.textContent = excluded.has(row.dataset.userId) ? 'Adicionar ao Curso' : 'Retirar do Curso';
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
        modalBs('#sf-modal-curso', 'show');
        refreshCoursePreview();
    }
    function coursePreviewKey() {
        return JSON.stringify([document.getElementById('sf-curso-escolha').value,
            Array.from(registos.children).map(row => row.dataset.userId), Array.from(excluded)]);
    }
    function renderCoursePreview(result) {
        const box = document.getElementById('sf-curso-previa');
        box.replaceChildren();
        [true, false].forEach(inscrito => {
            const pessoas = result.participantes.filter(pessoa => pessoa.inscrito === inscrito);
            const title = document.createElement('h5');
            title.textContent = (inscrito ? 'Já inscritos neste curso' : 'Por associar ao curso') + ' (' + pessoas.length + ')';
            box.append(title);
            if (!pessoas.length) {
                const empty = document.createElement('p'); empty.textContent = 'Nenhum formando.'; box.append(empty); return;
            }
            const table = document.createElement('table'); table.className = 'table table-sm';
            const head = table.createTHead().insertRow();
            ['NIM', 'Posto', 'Nome'].forEach(label => { const th = document.createElement('th'); th.textContent = label; head.append(th); });
            const body = table.createTBody();
            pessoas.forEach(pessoa => {
                const row = body.insertRow();
                [pessoa.nim, pessoa.posto, pessoa.nome].forEach(value => { row.insertCell().textContent = value; });
            });
            box.append(table);
        });
        const note = document.createElement('p');
        const editing = curso && String(curso.id) === document.getElementById('sf-curso-escolha').value;
        note.textContent = editing
            ? 'Ao guardar, serão atualizadas as inscrições deste curso e associados os formandos em falta.'
            : 'Ao guardar, serão associados apenas os formandos em falta. As inscrições existentes serão mantidas.';
        box.append(note);
    }
    async function refreshCoursePreview() {
        const version = ++previewVersion, key = coursePreviewKey();
        coursePreview = null;
        document.getElementById('sf-curso-erros').textContent = '';
        document.getElementById('sf-curso-gravar').disabled = true;
        const box = document.getElementById('sf-curso-previa');
        if (!document.getElementById('sf-curso-escolha').value) { box.textContent = 'Escolha um curso para consultar os formandos.'; return; }
        box.textContent = 'A consultar as inscrições...';
        try {
            const result = await courseRequest('curso_prever', Array.from(registos.children).filter(row => row.dataset.userId).map(row => row.dataset.userId),
                {id: document.getElementById('sf-curso-escolha').value, diploma: ''});
            if (version !== previewVersion || key !== coursePreviewKey()) return;
            coursePreview = {key, duplicados: result.duplicados};
            renderCoursePreview(result);
            document.getElementById('sf-curso-gravar').disabled = courseBusy;
        } catch (error) {
            if (version === previewVersion) box.textContent = error.message || 'Não foi possível consultar as inscrições.';
        }
    }
    async function courseRequest(action, ids, selection) {
        const data = new FormData(); data.set('acao', action);
        ids.forEach(id => data.append('user_ids', id));
        if (['curso_guardar', 'curso_prever'].includes(action)) ids.filter(id => excluded.has(id)).forEach(id => data.append('excluded_ids', id));
        data.set('formacao_em_curso', selection ? selection.id : curso.id);
        data.set('diploma_certificado', selection ? selection.diploma : curso.diploma);
        if (curso) data.set('curso_anterior', curso.id);
        if (action === 'curso_guardar' && coursePreview && coursePreview.key === coursePreviewKey()) {
            coursePreview.duplicados.forEach(id => data.append('duplicados_confirmados', id));
        }
        if (action === 'curso_adicionar') ids.forEach(id => data.append('duplicados_confirmados', id));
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
        document.getElementById('sf-verificar-curso').disabled = bulk || pending > 0 || analysing || courseBusy;
        if (courseBusy) batchButton.disabled = true;
        const ready = rows.length > 0 && novos === 0;
        document.getElementById('sf-associar-curso').hidden = !ready || !!curso;
        ['sf-associar-curso', 'sf-curso-editar', 'sf-curso-apagar'].forEach(id => {
            const available = id === 'sf-associar-curso' ? ready
                : !!curso && rows.some(row => row.dataset.userId);
            document.getElementById(id).disabled = !available || bulk || pending > 0 || analysing || courseBusy;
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
    function showProgress(done, total, label, failed = 0, running = true) {
        const box = document.getElementById('sf-progresso');
        const bar = document.getElementById('sf-progresso-barra');
        const determinate = total !== null;
        box.hidden = false;
        box.setAttribute('aria-busy', String(running));
        document.getElementById('sf-progresso-texto').textContent = label
            + (determinate ? ' ' + done + ' / ' + total + ' (' + Math.round(done / total * 100) + '%)' : '')
            + (failed ? ' · ' + failed + ' com erro' : '');
        bar.style.width = determinate ? Math.round(done / total * 100) + '%' : done + '%';
        bar.className = 'progress-bar' + (running ? ' progress-bar-striped progress-bar-animated' : '')
            + (failed ? ' bg-warning' : ' bg-info');
        if (determinate) bar.setAttribute('aria-valuenow', String(Math.round(done / total * 100)));
        else bar.removeAttribute('aria-valuenow');
    }
    async function post(data) {
        if (bulk) return sendPost(data);
        const version = ++progressRequest;
        let filled = 0;
        showProgress(0, null, 'A processar…');
        const timer = window.setInterval(() => {
            if (version !== progressRequest || bulk) { window.clearInterval(timer); return; }
            filled += (90 - filled) * 0.12;
            showProgress(filled, null, 'A processar…');
        }, 180);
        try {
            const result = await sendPost(data);
            if (version === progressRequest && !bulk) {
                showProgress(1, 1, result.confirmacao_necessaria ? 'A aguardar confirmação.' : 'Operação concluída.', 0, false);
            }
            return result;
        } catch (error) {
            if (version === progressRequest && !bulk) showProgress(filled, null, 'Não foi possível concluir a operação.', 1, false);
            throw error;
        } finally { window.clearInterval(timer); }
    }
    async function sendPost(data) {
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
        const porVerificar = registos.querySelector('[data-verificar-nim]');
        if (porVerificar) {
            mensagem('Verifique o NIM das novas linhas antes de gravar.', true);
            if (focus) field(porVerificar, 'nim').focus();
            return false;
        }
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
    function openImport() { if (!pending && !bulk && !analysing && !courseBusy) modalBs('#sf-modal-importar', 'show'); }
    function prepareNimRow(row) {
        row.dataset.verificarNim = '1';
        row.querySelectorAll('input,select').forEach(input => {
            if (input.name !== 'nim') { input.value = ''; input.disabled = true; input.hidden = true; }
        });
        row.querySelector('.sf-guardar').hidden = true;
        const button = document.createElement('button');
        button.type = 'button'; button.className = 'btn btn-info btn-xs sf-verificar-nim';
        button.textContent = 'Verificar'; button.hidden = true;
        field(row, 'nim').after(button);
    }
    async function verifyNim(row) {
        const campoNim = field(row, 'nim');
        const nim = campoNim.value.trim().toUpperCase();
        campoNim.value = nim; row.dataset.nim = nim;
        if (!nim) {
            row.querySelector('.sf-erros').textContent = 'Indique o NIM.';
            return;
        }
        const duplicate = Array.from(registos.children).some(other => other !== row && other.dataset.nim === nim);
        if (duplicate) { row.querySelector('.sf-erros').textContent = 'Este NIM já está na tabela.'; return; }
        const data = new FormData(); data.set('acao', 'verificar_nim'); data.set('nim', nim);
        if (curso) data.set('formacao_em_curso', curso.id);
        pending++; counts(); const unlock = lock(registos);
        try {
            const result = await post(data);
            const holder = document.createElement('tbody'); holder.innerHTML = result.html;
            const replacement = holder.firstElementChild;
            if (curso && result.existente) {
                if (result.inscrito) excluded.delete(String(result.id)); else excluded.add(String(result.id));
            }
            row.replaceWith(replacement);
            filters(replacement, false); filterRows();
            mensagem(result.existente ? 'Formando encontrado. Dados carregados.' : 'NIM não encontrado. Preencha os dados do novo formando.');
        } catch (error) { row.querySelector('.sf-erros').textContent = error.message || 'Não foi possível verificar o NIM.'; }
        finally { unlock(); pending--; counts(); }
    }
    document.getElementById('sf-abrir').addEventListener('click', openImport);
    document.getElementById('sf-comecar').addEventListener('click', openImport);
    document.getElementById('sf-verificar-curso').addEventListener('click', () => {
        if (pending || bulk || analysing || courseBusy) return;
        document.getElementById('sf-verificar-curso-escolha').value = '';
        $('#sf-verificar-curso-escolha').trigger('change.select2');
        document.getElementById('sf-verificar-curso-erros').textContent = '';
        modalBs('#sf-modal-verificar-curso', 'show');
    });
    async function loadCourse() {
        const select = document.getElementById('sf-verificar-curso-escolha');
        if (!select.value || pending || bulk || analysing || courseBusy) return;
        const data = new FormData(); data.set('acao', 'curso_carregar'); data.set('formacao_em_curso', select.value);
        analysing = true; select.disabled = true; counts(); const unlock = lock(registos);
        document.getElementById('sf-verificar-curso-erros').textContent = '';
        try {
            const result = await post(data);
            registos.innerHTML = result.registos;
            excluded.clear(); coursePreview = null; previewVersion++; validationWarning = false;
            applyCourse(result.curso);
            Array.from(registos.children).forEach(row => filters(row, false));
            document.getElementById('sf-filtro').value = '';
            document.getElementById('sf-vazio').hidden = true;
            document.getElementById('sf-resultados').hidden = false;
            filterRows();
            mensagem(result.total + ' formando(s) do curso carregados. Pode adicionar ou retirar formandos deste curso.');
            modalBs('#sf-modal-verificar-curso', 'hide');
        } catch (error) {
            document.getElementById('sf-verificar-curso-erros').textContent = error.message || 'Não foi possível carregar os formandos do curso.';
        } finally { unlock(); analysing = false; select.disabled = false; counts(); }
    }
    $('#sf-verificar-curso-escolha').on('change', loadCourse);
    document.getElementById('sf-adicionar').addEventListener('click', () => {
        if (pending || bulk || analysing || courseBusy) return;
        const row = document.getElementById('sf-linha-manual').content.querySelector('tr').cloneNode(true);
        prepareNimRow(row);
        registos.prepend(row);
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
            filterRows(); modalBs('#sf-modal-importar', 'hide');
        } catch (error) { errors(fonte, error, document.getElementById('sf-fonte-erros')); }
        finally { unlock(); analysing = false; button.disabled = false; button.textContent = 'Analisar lista'; counts(); }
    });
    registos.addEventListener('input', event => {
        if (['nim', 'nome', 'apelido_em_uso'].includes(event.target.name)) {
            const input = event.target, start = input.selectionStart, end = input.selectionEnd;
            input.value = input.value.toUpperCase();
            input.setSelectionRange(start, end);
        }
        const row = event.target.closest('tr');
        if (row && event.target.name === 'nim') {
            row.dataset.nim = event.target.value;
            const verificar = row.querySelector('.sf-verificar-nim');
            if (verificar) verificar.hidden = !event.target.value.trim();
        }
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
                const result = await courseRequest(adding ? 'curso_adicionar' : 'curso_retirar', [id]);
                if (!result) return;
                if (adding) excluded.delete(id); else excluded.add(id);
                mensagem(adding ? 'Formando adicionado à formação.' : 'Formando retirado da formação.');
            } catch (error) { mensagem(error.message || 'Não foi possível alterar a associação.', true); }
            finally { unlock(); courseBusy = false; counts(); }
            return;
        }
        if (!row || row.dataset.saving || pending) return;
        if (button.classList.contains('sf-verificar-nim')) { await verifyNim(row); return; }
        if (button.classList.contains('sf-retirar')) {
            excluded.delete(row.dataset.userId);
            row.remove();
            if (validationWarning) validateTable(false);
            counts();
            return;
        }
        if (row.dataset.ativo) return;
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
        showProgress(0, rows.length, 'A guardar registos:');
        const unlock = lock(registos);
        try {
            for (const row of rows) {
                const existente = !!row.dataset.userId;
                if (await saveRow(row)) { if (existente) updated++; else inserted++; }
                else failed++;
                showProgress(inserted + updated + failed, rows.length, 'A guardar registos:', failed);
            }
        } finally {
            unlock(); bulk = false;
            // As linhas substituídas durante a gravação não pertencem ao snapshot inicial.
            editableRows().forEach(row => row.querySelectorAll('input,select,button').forEach(el => el.disabled = false));
            editableRows().forEach(row => filters(row, false));
            counts();
            showProgress(inserted + updated + failed, rows.length, 'Processamento terminado:', failed, false);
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
        $('#sf-verificar-curso-escolha').select2({
            width: '100%', dropdownParent: $('#sf-modal-verificar-curso'), minimumResultsForSearch: 0,
            language: {noResults: () => 'Sem resultados', searching: () => 'A pesquisar…'}
        });
        $('#sf-curso-escolha, #sf-curso-diploma').select2({
            width: '100%', dropdownParent: $('#sf-modal-curso'), minimumResultsForSearch: 0,
            language: {noResults: () => 'Sem resultados', searching: () => 'A pesquisar…'}
        });
        $('#sf-modal-curso').on('shown.bs.modal', () => $('#sf-curso-escolha').trigger('change.select2'));
    }
    document.getElementById('sf-associar-curso').addEventListener('click', openCourse);
    document.getElementById('sf-curso-editar').addEventListener('click', openCourse);
    $('#sf-curso-escolha').on('change', refreshCoursePreview);
    document.getElementById('sf-curso-form').addEventListener('submit', async event => {
        event.preventDefault();
        if (courseBusy || pending || bulk || analysing) return;
        const rows = Array.from(registos.children).filter(row => row.dataset.userId);
        if (!rows.length) return;
        if (!coursePreview || coursePreview.key !== coursePreviewKey()) { await refreshCoursePreview(); return; }
        const selection = {id: document.getElementById('sf-curso-escolha').value, diploma: document.getElementById('sf-curso-diploma').value};
        const ids = rows.map(row => row.dataset.userId);
        courseBusy = true; counts();
        const unlock = lock(registos), unlockForm = lock(event.target);
        try {
            const result = await courseRequest('curso_guardar', ids, selection);
            if (!result) return;
            if (result.confirmacao_necessaria) {
                await refreshCoursePreview();
                document.getElementById('sf-curso-erros').textContent = 'As inscrições foram alteradas entretanto. Reveja a lista e volte a guardar.';
                return;
            }
            applyCourse(result.curso);
            modalBs('#sf-modal-curso', 'hide');
            mensagem('Curso associado aos formandos.');
        } catch (error) { document.getElementById('sf-curso-erros').textContent = error.message || 'Não foi possível associar o curso.'; }
        finally { unlock(); unlockForm(); courseBusy = false; counts(); }
    });
    document.getElementById('sf-curso-apagar').addEventListener('click', async () => {
        if (!curso || courseBusy || pending || bulk || analysing) return;
        courseBusy = true; counts(); const unlock = lock(registos);
        try {
            await courseRequest('curso_apagar', Array.from(registos.children).filter(row => row.dataset.userId).map(row => row.dataset.userId));
            applyCourse(null); excluded.clear(); mensagem('Associação ao curso retirada dos formandos desta tabela.');
        } catch (error) { mensagem(error.message || 'Não foi possível retirar a associação.', true); }
        finally { unlock(); courseBusy = false; counts(); }
    });
    window.addEventListener('beforeunload', event => {
        if (pending || analysing || courseBusy || registos.querySelector('.sf-candidato, [data-dirty="1"]')) { event.preventDefault(); event.returnValue = ''; }
    });
    counts();
});
