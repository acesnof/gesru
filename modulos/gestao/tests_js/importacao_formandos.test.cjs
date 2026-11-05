const assert = require('node:assert/strict');
const {test} = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

// Executar o filtro real com a interface mínima de um select nativo, sem
// inicializar o resto da página nem depender de bibliotecas de navegador.
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/importacao_formandos.js'), 'utf8');
const start = source.indexOf('    function filters(node, clear) {');
const end = source.indexOf('    function filterRows()', start);
assert.ok(start >= 0 && end > start);
class Option {
    constructor(text, value) { this.textContent = text; this.value = value; this.disabled = false; }
}
function select(value, options = []) {
    return {value, options, replaceChildren(...items) { this.options = items; this.value = ''; },
        get selectedOptions() { return this.options.filter(option => option.value === this.value); }};
}
const config = {postos: [
    {id: 1, situacao: 1, designacoes: {'Exército': 'Cap', Marinha: '1TEN'}},
    {id: 2, situacao: 1, designacoes: {'Exército': 'Sold', Marinha: ''}},
    {id: 3, situacao: 2, designacoes: {'Exército': 'AssTec', Marinha: ''}},
], formas: [{id: 1, postos: [1]}, {id: 2, postos: [2]}]};
const filters = vm.runInNewContext('(' + source.slice(start, end).trim() + ')', {
    config, Option, field: (row, name) => row.fields[name],
});
function row(ramo, posto) {
    return {dataset: {}, fields: {
        ramo: select(ramo), situacao_geral: select('1'),
        posto_categoria_civil: select(posto, [new Option('---------', ''), new Option('Cap', '1'), new Option('Sold', '2')]),
        forma_prestacao_servico: select('1', [new Option('---------', ''), new Option('QP', '1'), new Option('RC', '2')]),
    }};
}
test('Marinha substitui abreviaturas e remove postos sem equivalencia', () => {
    const r = row('Marinha', '1'); filters(r, true);
    assert.deepEqual(Array.from(r.fields.posto_categoria_civil.options, o => o.textContent), ['---------', '1TEN']);
    assert.equal(r.fields.posto_categoria_civil.value, '1');
    assert.ok(r.fields.forma_prestacao_servico.options.every(o => !o.disabled));
});
test('Posto sem equivalencia fica por escolher e voltar ao Exercito restaura opcoes', () => {
    const r = row('Marinha', '2'); filters(r, true);
    assert.equal(r.fields.posto_categoria_civil.value, '');
    r.fields.ramo.value = 'Exército'; filters(r, true);
    assert.deepEqual(Array.from(r.fields.posto_categoria_civil.options, o => o.textContent), ['---------', 'Cap', 'Sold']);
});
test('Troca de ramo mantem posto equivalente e volta a restringir regime no Exercito', () => {
    const r = row('Marinha', '2'); filters(r, true);
    r.fields.ramo.value = 'Exército'; r.fields.posto_categoria_civil.value = '2'; filters(r, true);
    assert.equal(r.fields.forma_prestacao_servico.value, '');
    assert.equal(r.fields.forma_prestacao_servico.options[1].disabled, true);
});
test('Linhas de ramos diferentes e Ativos nao sao alteradas em conjunto', () => {
    const navy = row('Marinha', '1'), army = row('Exército', '1'), active = row('Marinha', '1');
    active.dataset.ativo = '1';
    const original = active.fields.posto_categoria_civil.options;
    [navy, army, active].forEach(r => filters(r, true));
    assert.equal(navy.fields.posto_categoria_civil.options[1].textContent, '1TEN');
    assert.equal(army.fields.posto_categoria_civil.options[1].textContent, 'Cap');
    assert.equal(active.fields.posto_categoria_civil.options, original);
});
