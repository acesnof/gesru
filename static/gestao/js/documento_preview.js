// Pré-visualizações de documentos da Secção de Formação.
// A barra (título, filtros, imprimir, fechar) é a do modelo: templates/impressao/_barra.html.
// Aqui fica só o ajuste das folhas de grelha fixa (Mapa CI 1): a grelha completa tem de caber em cada página.
document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    if (!document.body.dataset.fitPages) return;
    document.querySelectorAll('div.landscape').forEach(sheet => {
        const content = document.createElement('div');
        content.className = 'document-fit-content';
        while (sheet.firstChild) content.append(sheet.firstChild);
        sheet.append(content);
        sheet.classList.add('document-fixed-sheet');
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
    window.addEventListener('load', fit);
    window.addEventListener('beforeprint', fit);
    if (document.fonts) document.fonts.ready.then(fit);
});
