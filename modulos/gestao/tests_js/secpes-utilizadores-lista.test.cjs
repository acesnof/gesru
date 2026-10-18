const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('SecPes selection survives AJAX search and ignores action links', async () => {
    const elements = new Map();
    const element = id => {
        if (!elements.has(id)) elements.set(id, {
            listeners: {}, value: '', textContent: '', attributes: {},
            addEventListener(name, handler) { this.listeners[name] = handler; },
            setAttribute(name, value) { this.attributes[name] = value; }, focus() {}
        });
        return elements.get(id);
    };
    function row(id) {
        const checkbox = {value: id, checked: false};
        return {dataset: {pessoaId: id}, querySelector: () => checkbox, checkbox,
            classList: {toggle(name, value) { checkbox.highlighted = value; }}};
    }
    let rows = [row('1'), row('2')];
    const table = element('secpesTabela');
    table.querySelectorAll = () => rows;
    const body = {};
    Object.defineProperty(body, 'innerHTML', {set(value) { rows = value === 'filtered' ? [row('3')] : [row('1'), row('2')]; }});
    table.querySelector = () => body;
    const requests = [];
    let scheduled;
    const context = vm.createContext({
        document: {getElementById: element}, URL, URLSearchParams, AbortController,
        location: {pathname: '/lista/global/', href: 'http://localhost/lista/global/'},
        clearTimeout() {}, setTimeout(callback) { scheduled = callback; },
        fetch: async url => {
            requests.push(url);
            const filtered = new URL(url, 'http://localhost').searchParams.get('q');
            return {ok: true, headers: {get: () => 'application/json'}, json: async () => ({
                html: filtered ? 'filtered' : 'all', total: filtered ? 1 : 2, paginacao: ''
            })};
        }
    });
    vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/gestao/js/secpes-utilizadores-lista.js'), 'utf8'), context);
    const clickRow = item => table.listeners.click({target: {closest: selector => selector === 'tr[data-pessoa-id]' ? item : null}});
    clickRow(rows[0]);
    assert.deepEqual(Array.from(context.pessoasSelecionadas), ['1']);
    assert.equal(rows[0].checkbox.highlighted, true);
    table.listeners.click({target: {closest: () => ({})}});
    assert.equal(context.pessoasSelecionadas.length, 1);
    element('secpesSelecionarTodas').checked = true;
    element('secpesSelecionarTodas').listeners.change();
    assert.deepEqual(Array.from(context.pessoasSelecionadas), ['1', '2']);
    element('secpesPesquisa').value = 'RCE';
    element('secpesPesquisa').listeners.input();
    await scheduled();
    await new Promise(resolve => setImmediate(resolve));
    assert.match(requests[0], /q=RCE/);
    assert.equal(rows[0].checkbox.checked, false);
    clickRow(rows[0]);
    assert.deepEqual(Array.from(context.pessoasSelecionadas), ['1', '2', '3']);
    element('secpesLimparPesquisa').listeners.click();
    await new Promise(resolve => setImmediate(resolve));
    assert.ok(rows.every(item => item.checkbox.checked));
    element('secpesSelecionarTodas').checked = false;
    element('secpesSelecionarTodas').listeners.change();
    assert.deepEqual(Array.from(context.pessoasSelecionadas), ['3']);
    element('secpesLimparSelecao').listeners.click();
    assert.equal(context.pessoasSelecionadas.length, 0);
    assert.equal(element('btn-editar-colocacao').disabled, true);
});
