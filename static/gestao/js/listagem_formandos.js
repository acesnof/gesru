document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const root = document.getElementById('lg-formandos');
    if (!root) return;
    let rows = Array.from(document.querySelectorAll('#lg-linhas tr'));
    const normalize = text => text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLocaleLowerCase();
    let searchable = rows.map(row => ({row, text: normalize(row.textContent)}));
    const input = document.getElementById('lg-pesquisa');
    function filterRows() {
        const query = normalize(input.value.trim());
        let visible = 0;
        searchable.forEach(({row, text}) => {
            row.hidden = !text.includes(query);
            if (!row.hidden) visible++;
        });
        document.getElementById('lg-visiveis').textContent = visible;
        document.getElementById('lg-sem-resultados').hidden = visible > 0;
    }
    input.addEventListener('input', filterRows);
    document.addEventListener('lg:updated', () => {
        rows = Array.from(document.querySelectorAll('#lg-linhas tr'));
        searchable = rows.map(row => ({row, text: normalize(row.textContent)}));
        filterRows();
    });
    const $ = window.jQuery;
    const course = document.getElementById('lg-curso');
    function updateCourseMode() {
        const pending = !!document.querySelector('#lg-filtros [name=pendentes]');
        const specific = !!course.value || pending;
        document.getElementById('lg-data').disabled = specific;
        document.getElementById('lg-filter-note').textContent = pending ? 'Requisições por regularizar de formações terminadas. A data não se aplica a este filtro.' : specific
            ? 'Curso selecionado: todas as inscrições, independentemente das datas da formação.'
            : 'A data aplica-se apenas à opção de formações em curso.';
    }
    if ($) $(course).on('change', updateCourseMode);
    else course.addEventListener('change', updateCourseMode);
    updateCourseMode();
    if ($ && $.fn.select2) $('#lg-curso').select2({width: '100%', minimumResultsForSearch: 0,
        language: {noResults: () => 'Sem resultados', searching: () => 'A pesquisar…'}});
    const nimForm = document.getElementById('lg-nim-form');
    const nimInput = document.getElementById('lg-nim');
    const nimResult = document.getElementById('lg-nim-resultado');
    const nimButton = document.getElementById('lg-nim-buscar');
    let nimVersion = 0;
    const resetButton = () => {
        nimButton.disabled = false;
        nimButton.innerHTML = '<i class="ti ti-search me-1" aria-hidden="true"></i>Pesquisar';
    };
    nimInput.addEventListener('input', () => {
        nimVersion++; nimResult.replaceChildren(); nimResult.className = ''; resetButton();
    });
    nimForm.addEventListener('submit', async event => {
        event.preventDefault();
        const nim = nimInput.value.trim();
        if (!nim) { nimInput.focus(); return; }
        const version = ++nimVersion;
        nimButton.disabled = true;
        nimButton.innerHTML = '<span class="spinner-border spinner-border-sm me-1" aria-hidden="true"></span>A pesquisar…';
        nimResult.textContent = 'A procurar o perfil…'; nimResult.className = '';
        try {
            const url = new URL(nimForm.dataset.url, window.location.href);
            url.searchParams.set('acao', 'procurar_nim'); url.searchParams.set('nim', nim);
            const response = await fetch(url, {credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}});
            if (response.redirected) throw new Error('Sem acesso ou sessão expirada. Atualize a página.');
            let data;
            try { data = await response.json(); } catch (_) { throw new Error('Não foi possível consultar o perfil.'); }
            if (!response.ok || !data.ok) throw new Error(data.message || 'Não foi possível consultar o perfil.');
            if (version !== nimVersion) return;
            nimResult.replaceChildren();
            const label = document.createElement('span');
            label.textContent = data.estado === 'com_perfil' ? data.nome : [data.nome, data.message].filter(Boolean).join(' — ');
            nimResult.append(label);
            nimResult.className = data.estado === 'com_perfil' ? 'lg-nim-found' : 'lg-nim-warning';
            if (data.estado === 'com_perfil') {
                const link = document.createElement('a');
                link.href = data.url; link.target = '_blank'; link.rel = 'noopener'; link.className = 'btn btn-soft-info btn-sm';
                link.innerHTML = '<i class="ti ti-user me-1" aria-hidden="true"></i>Perfil';
                nimResult.append(link);
            }
        } catch (error) {
            if (version === nimVersion) { nimResult.textContent = error.message; nimResult.className = 'lg-nim-warning'; }
        } finally { if (version === nimVersion) resetButton(); }
    });
});
