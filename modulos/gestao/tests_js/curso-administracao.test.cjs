const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/curso_administracao.js'), 'utf8');
const start = source.indexOf('    async function load(');
const end = source.indexOf("    document.querySelectorAll('.cf-admin-abrir')", start);
function setup(fetch) {
    const notifications = [];
    const controls = [{disabled: false}, {disabled: true}];
    const context = {busy: false, fetch, modal: {querySelectorAll: () => controls},
        content: {innerHTML: 'dados preenchidos', querySelector: () => null},
        notify: (text, error) => notifications.push({text, error})};
    const load = vm.runInNewContext('(' + source.slice(start, end).trim() + ')', context);
    return {context, controls, notifications, load};
}
test('Validacao AJAX mostra o formulario com erros e restaura os controlos', async () => {
    const {context, controls, notifications, load} = setup(async (url, options) => {
        assert.equal(options.credentials, 'same-origin');
        assert.equal(options.headers.Accept, 'application/json');
        return {ok: false, status: 400, json: async () => ({ok: false, html: 'formulario com erros'})};
    });
    await load('/ueos/?formato=modal', {method: 'POST'});
    assert.equal(context.content.innerHTML, 'formulario com erros');
    assert.equal(notifications.at(-1).error, true);
    assert.equal(context.busy, false);
    assert.equal(controls[0].disabled, false);
    assert.equal(controls[1].disabled, true);
});
test('Falha de rede preserva os dados do formulario e permite tentar novamente', async () => {
    const {context, notifications, load} = setup(async () => { throw new Error('Falha de rede'); });
    await load('/entidades/?formato=modal', {method: 'POST'});
    assert.equal(context.content.innerHTML, 'dados preenchidos');
    assert.equal(context.busy, false);
    assert.equal(notifications.at(-1).text, 'Falha de rede');
    assert.equal(notifications.at(-1).error, true);
});
