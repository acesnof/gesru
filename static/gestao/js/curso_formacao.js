document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const root = document.getElementById('cf-gestao');
    if (!root) return;
    const $ = window.jQuery, course = document.getElementById('cf-curso');
    const body = document.getElementById('cf-linhas'), batch = document.getElementById('cf-guardar-todos');
    const guide = document.getElementById('cf-guia-form');
    const documents = document.getElementById('cf-documentos');
    function documentLinks() {
        documents.querySelectorAll('.cf-documento').forEach(link => {
            const url = new URL(link.href, window.location.href);
            url.searchParams.delete('data'); url.searchParams.set('por_curso', '1');
            link.href = url.toString(); link.target = '_blank'; link.rel = 'noopener';
        });
    }
    let current = '', busy = false, guideRow = null;
    const rows = () => Array.from(body.children);
    const field = (node, name) => node.querySelector('[name="' + name + '"]');
    function message(text, error = false) {
        const box = document.getElementById('cf-mensagem');
        box.textContent = text; box.className = text ? 'alert ' + (error ? 'alert-warning' : 'alert-success') : '';
    }
    function counts() {
        document.getElementById('cf-pendentes').textContent = rows().filter(row => row.dataset.dirty).length;
        batch.disabled = busy || !body.children.length;
        document.getElementById('cf-cancelar').disabled = busy || !body.children.length;
        course.disabled = busy;
        documents.querySelectorAll('a,button').forEach(el => {
            if (el.tagName === 'BUTTON') el.disabled = busy;
            el.classList.toggle('disabled', busy);
            el.setAttribute('aria-disabled', String(busy));
        });
        root.querySelectorAll('.cf-massa').forEach(el => el.disabled = busy || !body.children.length);
        body.querySelectorAll('input,select,button').forEach(el => el.disabled = busy);
    }
    function dirty(row, refresh = true) {
        row.dataset.dirty = '1'; row.querySelector('.cf-estado').textContent = 'Por guardar';
        body.querySelectorAll('.cf-melhor-certificado').forEach(link => { link.hidden = true; link.removeAttribute('href'); });
        const link = row.querySelector('.cf-certificado');
        if (link) { link.removeAttribute('href'); link.classList.add('disabled'); link.setAttribute('aria-disabled', 'true'); link.title = 'Guarde as alterações antes de abrir o certificado.'; }
        if (refresh) counts();
    }
    function filter() {
        const q = document.getElementById('cf-pesquisa').value.trim().toLocaleLowerCase();
        rows().forEach(row => row.hidden = !row.querySelector('.cf-identificacao').textContent.toLocaleLowerCase().includes(q));
    }
    async function request(url, options) {
        const response = await fetch(url, {credentials: 'same-origin', ...options});
        if (response.redirected) throw new Error('A sessão expirou ou não tem acesso. Atualize a página.');
        let data;
        try { data = await response.json(); }
        catch (_) { throw new Error('Não foi possível obter a resposta do servidor (HTTP ' + response.status + ').'); }
        if (!response.ok || !data.ok) throw data;
        return data;
    }
    const loadCourse = async (_event, discard = false) => {
        if (busy) return;
        const selection = course.value;
        if (selection === current && !discard) return;
        if (!discard && body.querySelector('[data-dirty]') && !window.confirm('Existem alterações por guardar. Pretende mudar de curso e descartá-las?')) {
            course.value = current;
            if ($ && $.fn.select2) $(course).trigger('change.select2');
            return;
        }
        if (!selection) {
            current = ''; body.replaceChildren();
            documents.replaceChildren(); document.getElementById('cf-documentos-area').hidden = true;
            document.getElementById('cf-resultados').hidden = true;
            document.getElementById('cf-vazio').hidden = false;
            message(''); counts(); return;
        }
        const search = discard ? document.getElementById('cf-pesquisa').value : '';
        busy = true; counts(); message('A carregar formandos…');
        try {
            const url = new URL(root.dataset.url, window.location.href);
            url.searchParams.set('curso', selection); url.searchParams.set('formato', 'json');
            const result = await request(url);
            body.innerHTML = result.html; current = selection;
            documents.innerHTML = result.documentos;
            documentLinks(); document.getElementById('cf-documentos-area').hidden = false;
            document.getElementById('cf-titulo').textContent = result.titulo;
            document.getElementById('cf-total').textContent = result.total;
            document.getElementById('cf-resultados').hidden = false;
            document.getElementById('cf-vazio').hidden = true;
            document.getElementById('cf-pesquisa').value = search;
            filter();
            root.querySelectorAll('.cf-massa').forEach(control => control.value = '');
            guideRow = null; guide.reset();
            document.getElementById('cf-guia-erros').textContent = '';
            message(discard ? 'Alterações não guardadas canceladas.' : result.total ? '' : 'Este curso ainda não tem formandos associados.');
        } catch (error) {
            course.value = current;
            if ($ && $.fn.select2) $(course).trigger('change.select2');
            message(error.message || 'Não foi possível carregar os formandos.', true);
        } finally { busy = false; counts(); }
    };
    function dataFrom(row) {
        const data = {id: row.dataset.id};
        row.querySelectorAll('[name]').forEach(el => data[el.name] = el.value);
        return data;
    }
    async function save(selected) {
        if (busy || !current || !selected.length) return;
        for (const row of selected) {
            const invalid = Array.from(row.querySelectorAll('input,select')).find(el => !el.checkValidity());
            if (invalid) {
                document.getElementById('cf-pesquisa').value = ''; filter();
                invalid.reportValidity(); invalid.classList.add('cf-invalid');
                message('Corrija os campos assinalados antes de guardar.', true); return;
            }
        }
        const payload = {curso: current, linhas: selected.map(dataFrom)};
        selected.forEach(row => {
            row.querySelector('.cf-erros').textContent = '';
            row.querySelectorAll('.cf-invalid').forEach(el => el.classList.remove('cf-invalid'));
        });
        busy = true; counts();
        try {
            const result = await request(root.dataset.url, {method: 'POST', headers: {
                'Content-Type': 'application/json', 'X-CSRFToken': document.querySelector('#cf-csrf [name=csrfmiddlewaretoken]').value,
                'X-Requested-With': 'XMLHttpRequest'
            }, body: JSON.stringify(payload)});
            selected.forEach(row => {
                delete row.dataset.dirty; row.querySelector('.cf-estado').textContent = 'Guardado';
                const state = result.certificados?.[row.dataset.id], link = row.querySelector('.cf-certificado');
                if (state && link) {
                    link.dataset.url = state.url;
                    if (state.url) link.href = state.url; else link.removeAttribute('href');
                    link.classList.toggle('disabled', !state.url); link.setAttribute('aria-disabled', String(!state.url));
                    link.title = state.erro || 'Abrir certificado';
                }
            });
            const unsaved = !!body.querySelector('[data-dirty]');
            rows().forEach(row => {
                const link = row.querySelector('.cf-melhor-certificado'), url = result.certificados?.[row.dataset.id]?.melhor_url;
                if (!link) return;
                link.hidden = unsaved || !url;
                if (!unsaved && url) link.href = url; else link.removeAttribute('href');
            });
            message(result.message);
        } catch (error) {
            if (error.errors) {
                document.getElementById('cf-pesquisa').value = ''; filter();
                Object.entries(error.errors).forEach(([id, fields]) => {
                    const row = rows().find(row => row.dataset.id === id);
                    if (!row) return;
                    row.querySelector('.cf-erros').textContent = Object.entries(fields).map(([name, values]) => {
                        const el = field(row, name); if (el) el.classList.add('cf-invalid');
                        return (el?.getAttribute('aria-label') || name) + ': ' + values.join(' ');
                    }).join(' ');
                });
            }
            message(error.message || 'Não foi possível guardar. As alterações continuam na tabela.', true);
        } finally { busy = false; counts(); }
    }
    body.addEventListener('input', event => { const row = event.target.closest('tr'); if (row && !busy) dirty(row); });
    body.addEventListener('change', event => { const row = event.target.closest('tr'); if (row && !busy) dirty(row); });
    body.addEventListener('click', event => {
        if (busy) return;
        const button = event.target.closest('button'), row = button?.closest('tr');
        if (!row) return;
        if (button.classList.contains('cf-guardar')) save([row]);
        if (button.classList.contains('cf-guia')) {
            guideRow = row;
            document.getElementById('cf-guia-pessoa').textContent = row.querySelector('.cf-identificacao').textContent;
            guide.querySelectorAll('[name]').forEach(el => el.value = field(row, el.name).value);
            document.getElementById('cf-guia-erros').textContent = '';
            bootstrap.Modal.getOrCreateInstance(document.querySelector('#cf-modal-guia')).show();
        }
    });
    guide.addEventListener('submit', event => {
        event.preventDefault(); if (!guideRow || busy) return;
        document.getElementById('cf-guia-erros').textContent = '';
        const start = field(guide, 'data_apresentacao').value, end = field(guide, 'data_fecho').value;
        if (start && end && end < start) {
            document.getElementById('cf-guia-erros').textContent = 'A data de fecho não pode ser anterior à apresentação.'; return;
        }
        guide.querySelectorAll('[name]').forEach(el => field(guideRow, el.name).value = el.value);
        guideRow.querySelector('.cf-guia-resumo').textContent = field(guide, 'nr_guia_marcha').value || 'Sem número';
        dirty(guideRow); bootstrap.Modal.getOrCreateInstance(document.querySelector('#cf-modal-guia')).hide(); guideRow = null;
    });
    root.querySelectorAll('.cf-massa').forEach(control => control.addEventListener('change', () => {
        if (busy || !control.value || !control.checkValidity()) return;
        rows().forEach(row => { field(row, control.dataset.field).value = control.value; dirty(row, false); });
        counts();
        control.value = ''; message('Alteração aplicada a toda a lista. Grave para confirmar.');
    }));
    batch.addEventListener('click', () => save(rows()));
    document.getElementById('cf-cancelar').addEventListener('click', () => loadCourse(null, true));
    document.getElementById('cf-pesquisa').addEventListener('input', filter);
    if ($) $(course).on('change', loadCourse);
    else course.addEventListener('change', loadCourse);
    if ($ && $.fn.select2) $(course).select2({width: '100%', minimumResultsForSearch: 0, language: {noResults: () => 'Sem resultados'}});
    window.addEventListener('beforeunload', event => {
        if (busy || body.querySelector('[data-dirty]')) { event.preventDefault(); event.returnValue = ''; }
    });
    counts();
});
