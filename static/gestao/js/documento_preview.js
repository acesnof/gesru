document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const bar = document.createElement('header'); bar.className = 'document-top-bar';
    const title = document.createElement('strong'); title.textContent = document.title;
    const actions = document.createElement('div'); actions.className = 'document-top-actions';
    const close = document.createElement('button'); close.type = 'button'; close.className = 'document-close'; close.innerHTML = '<i class="fa fa-times" aria-hidden="true"></i> Fechar';
    close.addEventListener('click', () => window.close());
    const print = document.createElement('button'); print.type = 'button'; print.innerHTML = '<i class="fa fa-print" aria-hidden="true"></i> Imprimir';
    print.addEventListener('click', async () => {
        if (document.fonts) await document.fonts.ready;
        await Promise.all(Array.from(document.images).map(img => img.decode().catch(() => {})));
        window.print();
    });
    actions.append(close, print); bar.append(title, actions); document.body.prepend(bar);
    if (document.body.dataset.wordExport) {
        const word = document.createElement('button'); word.type = 'button';
        word.innerHTML = '<i class="fa fa-file-word" aria-hidden="true"></i> Exportar Word';
        word.addEventListener('click', () => {
            const url = new URL(window.location.href);
            url.searchParams.set('export', 'docx');
            window.location.assign(url.href);
        });
        actions.append(word);
    }
    const legacy = document.querySelector('div.landscape_tit');
    if (legacy) {
        const extraActions = [];
        legacy.querySelectorAll('button').forEach(button => {
            if (button.closest('form')) return;
            const action = button.getAttribute('onclick') || '';
            if (/window\.(print|close)/.test(action)) button.hidden = true;
            else { button.className = 'document-export'; extraActions.push(button); }
        });
        actions.prepend(...extraActions);
        if (legacy.dataset.reportControls || legacy.dataset.filterControls) {
            bar.classList.add(legacy.dataset.reportControls ? 'document-report-bar' : 'document-filter-bar');
            bar.append(legacy.querySelector('form'));
            legacy.hidden = true;
            const space = () => document.body.style.paddingTop = (bar.offsetHeight + 20) + 'px';
            space();
            if (window.ResizeObserver) new ResizeObserver(space).observe(bar);
            else window.addEventListener('resize', space);
        } else if (!legacy.querySelector('form')) {
            const details = legacy.querySelector('h3, h4');
            if (details && !title.textContent.includes(details.textContent.trim())) title.textContent += ' — ' + details.textContent.trim().replace(/\s+/g, ' ');
            legacy.hidden = true;
        }
    }
    // CI 1 has a fixed official grid per page. Fit the complete grid as for certificates.
    if (document.body.dataset.fitPages) {
        document.querySelectorAll('div.landscape').forEach(sheet => {
            const content = document.createElement('div'); content.className = 'document-fit-content';
            while (sheet.firstChild) content.append(sheet.firstChild);
            sheet.append(content); sheet.classList.add('document-fixed-sheet');
        });
        const fit = () => {
            const measure = document.createElement('div');
            measure.style.cssText = 'position:absolute;visibility:hidden;height:calc(var(--document-height) - 24mm);width:calc(var(--document-width) - 24mm)';
            document.body.append(measure);
            document.querySelectorAll('.document-fit-content').forEach(content => {
                content.style.width = measure.clientWidth + 'px';
                content.style.marginLeft = '0';
                content.style.transform = 'none';
                const scale = Math.min(1, measure.clientWidth / content.scrollWidth, measure.clientHeight / content.scrollHeight);
                content.style.transform = 'scale(' + scale + ')';
                content.style.marginLeft = Math.max(0, (measure.clientWidth - content.scrollWidth * scale) / 2) + 'px';
            });
            measure.remove();
        };
        window.addEventListener('load', fit); window.addEventListener('beforeprint', fit);
        if (document.fonts) document.fonts.ready.then(fit);
    }
});
