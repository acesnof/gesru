document.addEventListener('DOMContentLoaded', () => {
    const layout = document.querySelector('.infoboard-layout');
    if (!layout) return;

    document.addEventListener('click', event => {
        const button = event.target.closest('[data-escolher-ficheiro]');
        button?.closest('.infoboard-ficheiro').querySelector('input[type="file"]').click();
    });
    document.addEventListener('change', event => {
        const input = event.target.closest('.infoboard-ficheiro input[type="file"]');
        if (!input) return;
        const nome = input.closest('.infoboard-ficheiro').querySelector('[data-nome-ficheiro]');
        nome.textContent = input.files[0]?.name || nome.dataset.vazio;
    });

    for (const link of layout.querySelectorAll('a:is(.collapse-link, .close-link):not([href])')) {
        link.setAttribute('role', 'button');
        link.tabIndex = 0;
        if (!link.textContent.trim()) {
            link.setAttribute('aria-label', link.classList.contains('close-link') ? 'Fechar painel' : 'Expandir ou recolher painel');
        }
        link.addEventListener('keydown', event => {
            if (event.key !== 'Enter' && event.key !== ' ') return;
            event.preventDefault();
            link.click();
        });
    }

    for (const field of layout.querySelectorAll('input[type="text"]:not([readonly]):not([disabled])')) {
        if (field._flatpickr || field.name === 'dataTables_filter') continue;
        const isDate = /^data(?:_|$)/.test(field.name);
        if (!isDate || !window.flatpickr) continue;
        const hasTime = /^data_hora(?:_|$)/.test(field.name);
        const format = hasTime ? 'd/m/Y H:i' : 'd/m/Y';
        const initial = field.value;
        flatpickr(field, {
            allowInput: true,
            dateFormat: format,
            enableTime: hasTime,
            time_24hr: true,
            parseDate(value, dateFormat) {
                if (/^\d{4}-\d{2}-\d{2}/.test(value)) {
                    const [date, time] = value.split(/[ T]/);
                    return flatpickr.parseDate(date + (hasTime && time ? ' ' + time.slice(0, 5) : ''), hasTime && time ? 'Y-m-d H:i' : 'Y-m-d');
                }
                return flatpickr.parseDate(value, dateFormat);
            },
        });
        if (initial && !field._flatpickr.selectedDates.length) field.value = initial;
    }

    for (const toolbar of layout.querySelectorAll('[data-infoboard-pesquisa]')) {
        const table = document.getElementById(toolbar.dataset.infoboardPesquisa);
        const body = table?.tBodies[0];
        if (!body) continue;
        const field = toolbar.querySelector('input');
        const count = toolbar.querySelector('output');
        const normalize = value => value.trim().normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase();
        function update() {
            const query = normalize(field.value);
            let visible = 0;
            for (const row of body.rows) {
                row.hidden = !normalize(row.textContent).includes(query);
                if (!row.hidden) visible++;
            }
            count.textContent = `${visible} ${visible === 1 ? 'registo' : 'registos'}`;
        }
        field.addEventListener('input', update);
        toolbar.querySelector('[data-limpar]').addEventListener('click', () => {
            field.value = '';
            update();
            field.focus();
        });
        new MutationObserver(update).observe(body, {childList: true, subtree: true});
        update();
    }
});
