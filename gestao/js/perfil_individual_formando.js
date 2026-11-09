document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const root = document.getElementById('pi-formando');
    if (!root) return;
    const form = document.getElementById('pi-formacao-form');
    if (!form) return;
    const field = name => form.querySelector('[name="' + name + '"]');
    function updateMaterial() {
        form.querySelectorAll('[data-if]').forEach(section => {
            const input = field(section.dataset.if);
            section.hidden = !input || !input.checked;
        });
        const required = {
            numero_cartao: field('cartao_acesso').checked,
            ca_data_entrega: field('cartao_acesso').checked,
            ca_data_devolvido: field('cartao_acesso').checked && field('ca_devolvido').checked,
            cp_data_entrega: field('cartao_parqueamento').checked,
            cp_data_devolvido: field('cartao_parqueamento').checked && field('cp_devolvido').checked,
            marca_modelo: field('cartao_parqueamento').checked,
            matricula: field('cartao_parqueamento').checked,
        };
        Object.entries(required).forEach(([name, value]) => { field(name).required = value; });
    }
    form.addEventListener('change', updateMaterial);
    form.addEventListener('input', event => {
        const input = event.target;
        if (!['marca_modelo', 'matricula'].includes(input.name)) return;
        const start = input.selectionStart, end = input.selectionEnd;
        input.value = input.value.toUpperCase();
        if (start !== null) input.setSelectionRange(start, end);
    });
    updateMaterial();
});
