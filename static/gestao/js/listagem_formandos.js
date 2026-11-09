document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const root = document.getElementById('lg-formandos');
    if (!root) return;
    const rows = Array.from(document.querySelectorAll('#lg-linhas tr'));
    const normalize = text => text.normalize('NFD').replace(/[̀-ͯ]/g, '').toLocaleLowerCase();
    const searchable = rows.map(row => ({row, text: normalize(row.textContent)}));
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
    const $ = window.jQuery;
    if ($ && $.fn.select2) $('#lg-curso').select2({width: '100%', minimumResultsForSearch: 0,
        language: {noResults: () => 'Sem resultados', searching: () => 'A pesquisar…'}});
});
