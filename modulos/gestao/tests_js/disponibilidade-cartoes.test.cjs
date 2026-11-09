const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/disponibilidade_cartoes.js'), 'utf8');
test('Disponibilidade carrega ao expandir, recolhe e pagina sem submeter o formulario', async () => {
    let click, calls = [];
    const content = {hidden: true};
    const root = {dataset: {url: '/lista/'}, isConnected: true, querySelector: selector => selector.includes('content') ? content : toggle};
    const toggle = {dataset: {}, closest: () => root, setAttribute: (name, value) => {toggle[name] = value;}};
    vm.runInNewContext(source, {URL, window: {location: {href: 'https://example.test/perfil/1/'}},
        document: {addEventListener: (event, callback) => {if (event === 'DOMContentLoaded') callback(); else click = callback;}},
        fetch: async url => {calls.push(url); return {ok: true, json: async () => ({html: '<div>grelha</div>'})};}});
    assert.equal(calls.length, 0);
    await click({target: {closest: () => toggle}});
    assert.equal(content.hidden, false);
    assert.equal(toggle['aria-expanded'], 'true');
    assert.equal(content.innerHTML, '<div>grelha</div>');
    assert.equal(calls[0].searchParams.get('compacto'), '1');
    await click({target: {closest: () => toggle}});
    assert.equal(content.hidden, true);
    assert.equal(calls.length, 1);
    await click({target: {closest: () => toggle}});
    assert.equal(calls.length, 2);
    const page = {dataset: {pagina: '2'}, closest: () => root};
    await click({target: {closest: () => page}});
    assert.equal(calls[2].searchParams.get('pagina'), '2');
});
