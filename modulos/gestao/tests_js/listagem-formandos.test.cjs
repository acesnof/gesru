const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/listagem_formandos.js'), 'utf8');
test('Pesquisa rapida filtra todas as colunas sem distinguir acentos e atualiza a contagem', () => {
    let filter;
    const rows = [{textContent: 'ANA SOUSA Curso Alfa Formação CCS Porto'}, {textContent: 'BRUNO Curso Zulu Lisboa'}];
    const input = {value: '', addEventListener: (_event, callback) => { filter = callback; }};
    const elements = {'lg-formandos': {}, 'lg-pesquisa': input, 'lg-visiveis': {}, 'lg-sem-resultados': {}};
    vm.runInNewContext(source, {window: {}, document: {
        addEventListener: (_event, callback) => callback(), querySelectorAll: () => rows,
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
});
