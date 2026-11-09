const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/perfil_individual_formando.js'), 'utf8');
test('Cartoes mostram apenas os campos aplicaveis e tornam obrigatorias as datas corretas', () => {
    let update;
    const names = ['cartao_acesso','cartao_parqueamento','ca_devolvido','cp_devolvido','numero_cartao',
        'ca_data_entrega','ca_data_devolvido','cp_data_entrega','cp_data_devolvido','marca_modelo','matricula'];
    const fields = Object.fromEntries(names.map(name => [name, {checked: false, required: false}]));
    const sections = ['cartao_acesso','cartao_parqueamento','ca_devolvido','cp_devolvido'].map(name => ({dataset: {if: name}}));
    const form = {querySelector: selector => fields[selector.match(/name="([^"]+)"/)[1]],
        querySelectorAll: () => sections, addEventListener: (event, callback) => { if (event === 'change') update = callback; }};
    vm.runInNewContext(source, {document: {addEventListener: (_event, callback) => callback(),
        getElementById: id => id === 'pi-formando' ? {} : form}});
    assert.ok(sections.every(s => s.hidden));
    fields.cartao_acesso.checked = true; update();
    assert.equal(sections[0].hidden, false);
    assert.equal(fields.numero_cartao.required, true);
    assert.equal(fields.ca_data_entrega.required, true);
    assert.equal(fields.ca_data_devolvido.required, false);
    fields.ca_devolvido.checked = true; update();
    assert.equal(fields.ca_data_devolvido.required, true);
    fields.cartao_parqueamento.checked = true; update();
    assert.equal(fields.marca_modelo.required, true);
    assert.equal(fields.matricula.required, true);
    fields.cartao_acesso.checked = false; update();
    assert.equal(fields.numero_cartao.required, false);
    assert.equal(fields.ca_data_devolvido.required, false);
});
