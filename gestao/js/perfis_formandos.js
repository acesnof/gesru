document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const root = document.getElementById('cf-gestao');
    if (!root) return;
    const $ = window.jQuery, course = document.getElementById('cf-curso'), body = document.getElementById('cf-linhas');
    let current = '', busy = false;
    const rows = () => Array.from(body.children);
    function message(text, error = false) {
        const box = document.getElementById('cf-mensagem');
        box.textContent = text;
        box.className = text ? 'alert ' + (error ? 'alert-warning' : 'alert-success') : '';
    }
    function counts() {
        document.getElementById('cf-pendentes').textContent = rows().filter(row => row.dataset.dirty).length;
        course.disabled = busy;
        const batch = document.getElementById('cf-guardar-todos');
        batch.disabled = busy || !rows().some(row => !row.dataset.bloqueado);
        batch.textContent = busy ? 'A guardar…' : 'Guardar todos';
        document.getElementById('cf-cancelar').disabled = busy || !body.children.length;
        rows().forEach(row => row.querySelectorAll('input,select,button').forEach(el => el.disabled = busy || !!row.dataset.bloqueado));
        root.querySelectorAll('.cf-massa').forEach(el => el.disabled = busy || !rows().some(row => !row.dataset.bloqueado));
    }
    function dirty(row, refresh = true) {
        if (busy || row.dataset.bloqueado) return;
        row.dataset.dirty = '1'; row.querySelector('.cf-estado').textContent = 'Por guardar';
        if (refresh) counts();
    }
    function populateBulkChoices() {
        root.querySelectorAll('.cf-massa').forEach(control => {
            control.replaceChildren(new Option('Aplicar a todos…', ''));
            const source = body.querySelector('[name="' + control.dataset.field + '"]');
            if (source) Array.from(source.options).filter(option => option.value).forEach(option => {
                control.add(new Option(option.textContent, option.value));
            });
        });
    }
    async function request(url, options) {
        const response = await fetch(url, {credentials: 'same-origin', ...options});
        if (response.redirected) throw new Error('A sessão expirou ou não tem acesso. Atualize a página.');
        let result;
        try { result = await response.json(); }
        catch (_) { throw new Error('Não foi possível obter a resposta do servidor (HTTP ' + response.status + ').'); }
        if (!response.ok || !result.ok) throw result;
        return result;
    }
    function filterRows() {
        const query = document.getElementById('cf-pesquisa').value.trim().toLocaleLowerCase();
        rows().forEach(row => row.hidden = !row.querySelector('.cf-identificacao').textContent.toLocaleLowerCase().includes(query));
    }
    const load = async (_event, discard = false) => {
        if (busy || (course.value === current && !discard)) return;
        const selected = course.value;
        if (!discard && body.querySelector('[data-dirty]') && !window.confirm('Existem alterações por guardar. Pretende mudar de curso e descartá-las?')) {
            course.value = current;
            if ($ && $.fn.select2) $(course).trigger('change.select2');
            return;
        }
        if (!selected) {
            body.replaceChildren(); current = '';
            document.getElementById('cf-resultados').hidden = true;
            document.getElementById('cf-vazio').hidden = false;
            message(''); counts(); return;
        }
        const search = discard ? document.getElementById('cf-pesquisa').value : '';
        busy = true; counts(); message('A carregar perfis…');
        try {
            const url = new URL(root.dataset.url, window.location.href);
            url.searchParams.set('curso', selected); url.searchParams.set('formato', 'json');
            const result = await request(url);
            if ($ && $.fn.select2) $(body).find('.select2-hidden-accessible').select2('destroy');
            body.innerHTML = result.html; current = selected;
            populateBulkChoices();
            document.getElementById('cf-titulo').textContent = result.titulo;
            document.getElementById('cf-total').textContent = result.total;
            document.getElementById('cf-pesquisa').value = search;
            filterRows();
            document.getElementById('cf-resultados').hidden = false;
            document.getElementById('cf-vazio').hidden = true;
            if ($ && $.fn.select2) $(body).find('select:not([name=tipo_formacao])').select2({width: '100%', minimumResultsForSearch: 0, language: {noResults: () => 'Sem resultados'}});
            message(discard ? 'Alterações não guardadas canceladas.' : result.total ? '' : 'Este curso ainda não tem formandos associados.');
        } catch (error) {
            course.value = current;
            if ($ && $.fn.select2) $(course).trigger('change.select2');
            message(error.message || 'Não foi possível carregar os perfis.', true);
        } finally { busy = false; counts(); }
    };
    const changed = event => { const row = event.target.closest('tr'); if (row) dirty(row); };
    body.addEventListener('input', changed);
    if ($) $(body).on('change', 'input,select', changed);
    else body.addEventListener('change', changed);
    async function save(selected, all = false) {
        if (busy || !selected.length) return;
        const invalidRow = selected.find(row => Array.from(row.querySelectorAll('input,select')).some(el => !el.checkValidity()));
        const invalid = invalidRow && Array.from(invalidRow.querySelectorAll('input,select')).find(el => !el.checkValidity());
        if (invalid) {
            document.getElementById('cf-pesquisa').value = '';
            rows().forEach(row => row.hidden = false);
            invalid.classList.add('cf-invalid');
            invalidRow.querySelector('.cf-erros').textContent = 'Preencha corretamente: ' + (invalid.getAttribute('aria-label') || invalid.name) + '.';
            message('Corrija os campos assinalados antes de guardar.', true);
            if ($ && $.fn.select2 && invalid.classList.contains('select2-hidden-accessible')) $(invalid).select2('open');
            else invalid.reportValidity();
            return;
        }
        const linhas = selected.map(row => {
            const dados = {};
            row.querySelectorAll('[name]').forEach(el => dados[el.name] = el.value);
            row.querySelectorAll('.cf-invalid').forEach(el => el.classList.remove('cf-invalid'));
            row.querySelector('.cf-erros').textContent = '';
            return {inscricao: row.dataset.id, dados};
        });
        busy = true; counts();
        try {
            const result = await request(root.dataset.url, {method: 'POST', headers: {
                'Content-Type': 'application/json', 'X-CSRFToken': document.querySelector('#cf-csrf [name=csrfmiddlewaretoken]').value,
                'X-Requested-With': 'XMLHttpRequest'
            }, body: JSON.stringify(all ? {curso: current, linhas} : {curso: current, ...linhas[0]})});
            selected.forEach(row => { delete row.dataset.dirty; row.querySelector('.cf-estado').textContent = 'Atualizado'; });
            const blocked = all ? rows().filter(row => row.dataset.bloqueado).length : 0;
            message(result.message + (blocked ? ' ' + blocked + ' perfil(is) bloqueado(s) não foram alterados.' : ''));
        } catch (error) {
            const errors = all ? error.errors || {} : {[selected[0].dataset.id]: error.errors || {}};
            Object.entries(errors).forEach(([id, fields]) => {
                const row = selected.find(row => row.dataset.id === id);
                if (!row) return;
                const messages = [];
                Object.entries(fields).forEach(([name, values]) => {
                    const field = row.querySelector('[name="' + name + '"]');
                    if (field) field.classList.add('cf-invalid');
                    messages.push(...values);
                });
                row.querySelector('.cf-erros').textContent = messages.join(' ') || error.message || 'Não foi possível atualizar o perfil.';
            });
            document.getElementById('cf-pesquisa').value = '';
            rows().forEach(row => row.hidden = false);
            message(error.message || 'Não foi possível atualizar os perfis. As alterações continuam na tabela.', true);
        } finally { busy = false; counts(); }
    }
    body.addEventListener('click', event => {
        const row = event.target.closest('.cf-guardar')?.closest('tr');
        if (row && !row.dataset.bloqueado) save([row]);
    });
    document.getElementById('cf-guardar-todos').addEventListener('click', () => save(rows().filter(row => !row.dataset.bloqueado), true));
    document.getElementById('cf-cancelar').addEventListener('click', () => load(null, true));
    document.getElementById('cf-pesquisa').addEventListener('input', filterRows);
    root.querySelectorAll('.cf-massa').forEach(control => control.addEventListener('change', () => {
        if (busy || !control.value) return;
        let changed = 0;
        rows().filter(row => !row.dataset.bloqueado).forEach(row => {
            const field = row.querySelector('[name="' + control.dataset.field + '"]');
            if (!field || !Array.from(field.options).some(option => option.value === control.value && !option.disabled)) return;
            field.value = control.value;
            if ($ && $.fn.select2) $(field).trigger('change.select2');
            dirty(row, false); changed++;
        });
        control.value = ''; counts();
        message('Escolha aplicada a ' + changed + ' formando(s), incluindo os ocultos pela pesquisa. Clique em Guardar todos para confirmar.');
    }));
    if ($) $(course).on('change', load); else course.addEventListener('change', load);
    if ($ && $.fn.select2) $(course).select2({width: '100%', minimumResultsForSearch: 0, language: {noResults: () => 'Sem resultados'}});
    window.addEventListener('beforeunload', event => {
        if (busy || body.querySelector('[data-dirty]')) { event.preventDefault(); event.returnValue = ''; }
    });
    counts();
});
