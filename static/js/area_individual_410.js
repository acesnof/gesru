document.addEventListener('DOMContentLoaded', () => {
    const content = document.querySelector('main.area-individual');
    if (!content || !window.flatpickr) return;

    for (const input of content.querySelectorAll('[data-ai-calendario], [data-ai-campo-data-hora] input[type="text"]')) {
        if (input._flatpickr) continue;
        const comHora = input.dataset.aiCalendario !== 'date';
        flatpickr(input, {
            dateFormat: comHora ? 'd/m/Y H:i' : 'd/m/Y',
            enableTime: comHora,
            allowInput: !input.readOnly,
            clickOpens: !input.readOnly,
            minuteIncrement: 30
        });
    }
});
