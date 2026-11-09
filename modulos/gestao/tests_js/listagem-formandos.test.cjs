const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/listagem_formandos.js'), 'utf8');
test('Pesquisa rapida filtra todas as colunas sem distinguir acentos e atualiza a contagem', () => {
    let filter;
    const events = {};
    const rows = [{textContent: 'ANA SOUSA Curso Alfa Formação CCS Porto'}, {textContent: 'BRUNO Curso Zulu Lisboa'}];
    const input = {value: '', addEventListener: (_event, callback) => { filter = callback; }};
    const elements = {'lg-formandos': {}, 'lg-pesquisa': input, 'lg-visiveis': {}, 'lg-sem-resultados': {}};
    for (const id of ['lg-curso', 'lg-data', 'lg-filter-note', 'lg-nim-form', 'lg-nim', 'lg-nim-resultado', 'lg-nim-buscar']) elements[id] = {value: '', addEventListener() {}};
    vm.runInNewContext(source, {window: {}, document: {
        addEventListener: (event, callback) => { events[event] = callback; if (event === 'DOMContentLoaded') callback(); }, querySelectorAll: () => rows, querySelector: () => null,
        getElementById: id => elements[id],
    }});
    input.value = 'formacao'; filter();
    assert.equal(rows[0].hidden, false);
    assert.equal(rows[1].hidden, true);
    assert.equal(elements['lg-visiveis'].textContent, 1);
    input.value = 'Lisboa'; filter();
    assert.equal(rows[0].hidden, true);
    assert.equal(rows[1].hidden, false);
    input.value = 'inexistente'; filter();
    assert.equal(elements['lg-sem-resultados'].hidden, false);
    input.value = ''; filter();
    assert.ok(rows.every(row => !row.hidden));
    assert.equal(elements['lg-visiveis'].textContent, 2);
    input.value = 'Lisboa'; filter();
    rows.splice(1, 1);
    events['lg:updated']();
    assert.equal(input.value, 'Lisboa');
    assert.equal(elements['lg-visiveis'].textContent, 0);
    assert.equal(elements['lg-sem-resultados'].hidden, false);
});

test('Pesquisa NIM apresenta os avisos e abre o perfil num novo separador', async () => {
    const element = () => ({value: '', events: {}, children: [], dataset: {url: '/lista/'},
        addEventListener(event, callback) { this.events[event] = callback; },
        replaceChildren() { this.children = []; }, append(child) { this.children.push(child); }});
    const elements = {};
    for (const id of ['lg-formandos', 'lg-pesquisa', 'lg-visiveis', 'lg-sem-resultados', 'lg-curso', 'lg-data', 'lg-filter-note', 'lg-nim-form', 'lg-nim', 'lg-nim-resultado', 'lg-nim-buscar']) elements[id] = element();
    let responseData;
    vm.runInNewContext(source, {URL, window: {location: {href: 'https://example.test/lista/'}},
        fetch: async url => {assert.equal(url.searchParams.get('nim'), '141174-J'); return {ok: true, json: async () => responseData};},
        document: {addEventListener: (_, callback) => callback(), querySelectorAll: () => [], querySelector: () => null,
            getElementById: id => elements[id], createElement: element}});
    elements['lg-curso'].value = '1'; elements['lg-curso'].events.change();
    assert.equal(elements['lg-data'].disabled, true);
    elements['lg-nim'].value = '141174-J';
    for (const estado of ['nao_existe', 'sem_perfil', 'com_perfil']) {
        responseData = {ok: true, estado, nome: 'Pessoa', message: estado, url: '/perfil/1/'};
        await elements['lg-nim-form'].events.submit({preventDefault() {}});
        const children = elements['lg-nim-resultado'].children;
        assert.equal(children.length, estado === 'com_perfil' ? 2 : 1);
        if (estado === 'com_perfil') {
            assert.equal(children[1].target, '_blank');
            assert.equal(children[1].href, '/perfil/1/');
        } else assert.ok(children[0].textContent.includes(estado));
        assert.equal(elements['lg-nim-buscar'].disabled, false);
    }
});
