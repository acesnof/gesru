const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('normal list searches all results and refreshes after modal edits without bulk controls', async () => {
    const elements = new Map();
    const element = id => {
        if (!elements.has(id)) elements.set(id, {
            textContent: '2', value: '', dataset: {}, listeners: {}, attributes: {},
            addEventListener(name, fn) { this.listeners[name] = fn; },
            setAttribute(name, value) { this.attributes[name] = value; }, focus() {}
        });
        return elements.get(id);
    };
    const table = element('pvTabelaPessoasVinculadasRapida');
    const body = {};
    table.classList = {contains: () => true};
    table.querySelector = () => body;
    const requests = [];
    vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../static/administracao/js/lista-pessoas.js'), 'utf8'), {
        document: {getElementById: element}, location: {pathname: '/lista/'}, AbortController,
        URLSearchParams, setTimeout, clearTimeout,
        fetch: async url => {
            requests.push(url);
            return {ok: true, headers: {get: () => 'application/json'}, json: async () => ({
                html: 'all rows', total: 150, total_filtrado: 150, ordem_antiguidade: 'asc'
            })};
        }
    });
    element('pvPesquisaRapida').value = 'Pessoa';
    table.listeners['pv:registo-guardado']({detail: {mensagem: 'Guardado'}});
    await new Promise(resolve => setImmediate(resolve));
    assert.match(requests[0], /q=Pessoa/);
    assert.equal(new URL(requests[0], 'http://localhost').searchParams.has('ordem_antiguidade'), false);
    assert.equal(new URL(requests[0], 'http://localhost').searchParams.has('page'), false);
    assert.equal(body.innerHTML, 'all rows');
    assert.equal(element('pvTotalFiltrado').textContent, 150);
    table.listeners['pv:registo-guardado']({detail: {mensagem: 'Guardado'}});
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(requests.length, 2);
    assert.equal(element('pvResultadoLista').textContent, 'Guardado');
    assert.equal(elements.has('pvSelecionarTodas'), false);
});
