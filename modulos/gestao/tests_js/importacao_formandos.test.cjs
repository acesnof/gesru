const assert = require('node:assert/strict');
const {test} = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

// Executar o filtro real com a interface mínima de um select nativo, sem
// inicializar o resto da página nem depender de bibliotecas de navegador.
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/importacao_formandos.js'), 'utf8');
function extractFunction(from, to, context) {
    const start = source.indexOf(from), end = source.indexOf(to, start);
    assert.ok(start >= 0 && end > start);
    return vm.runInNewContext('(' + source.slice(start, end).trim() + ')', context);
}
test('Operacao individual enche gradualmente e completa apenas apos a resposta', async () => {
    let tick, resolve, cleared = false;
    const updates = [];
    const request = extractFunction('    async function post(data)', '    async function sendPost(data)', {
        bulk: false, progressRequest: 0, showProgress: (...args) => updates.push(args),
        sendPost: () => new Promise(done => { resolve = done; }),
        window: {setInterval: callback => { tick = callback; return 1; }, clearInterval: () => { cleared = true; }},
    });
    const pending = request({});
    assert.equal(updates[0][0], 0);
    tick(); tick();
    assert.ok(updates[1][0] > 0);
    assert.ok(updates[2][0] > updates[1][0] && updates[2][0] < 90);
    assert.equal(updates[2][1], null);
    resolve({ok: true});
    await pending;
    assert.deepEqual(updates.at(-1).slice(0, 2), [1, 1]);
    assert.equal(updates.at(-1)[4], false);
    assert.equal(cleared, true);
});
test('Progresso mostra percentagem real, erros e termina a animacao', () => {
    const element = () => ({style: {}, attrs: {}, setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; }});
    const elements = {'sf-progresso': element(), 'sf-progresso-barra': element(), 'sf-progresso-texto': element()};
    const show = extractFunction('    function showProgress(', '    async function post(', {
        document: {getElementById: id => elements[id]},
    });
    show(2, 4, 'A guardar:', 1);
    assert.equal(elements['sf-progresso'].hidden, false);
    assert.equal(elements['sf-progresso-barra'].style.width, '50%');
    assert.equal(elements['sf-progresso-barra'].attrs['aria-valuenow'], '50');
    assert.ok(elements['sf-progresso-texto'].textContent.includes('2 / 4 (50%)'));
    assert.ok(elements['sf-progresso-texto'].textContent.includes('1 com erro'));
    show(4, 4, 'Terminado:', 1, false);
    assert.equal(elements['sf-progresso'].attrs['aria-busy'], 'false');
    assert.ok(!elements['sf-progresso-barra'].className.includes('animated'));
    show(0, null, 'A processar…');
    assert.equal(elements['sf-progresso-barra'].attrs['aria-valuenow'], undefined);
});
test('Verificar por Curso carrega os inscritos e ativa o curso na tabela', async () => {
    const elements = {
        'sf-verificar-curso-escolha': {value: '42'}, 'sf-verificar-curso-erros': {},
        'sf-filtro': {value: 'pesquisa antiga'}, 'sf-vazio': {}, 'sf-resultados': {},
    };
    let request, selectedCourse;
    const context = {FormData, pending: 0, bulk: false, analysing: false, courseBusy: false,
        coursePreview: {}, previewVersion: 0, validationWarning: true, excluded: new Set(['3']),
        registos: {innerHTML: 'anterior', children: []}, document: {getElementById: id => elements[id]},
        counts() {}, lock: () => () => {}, filters() {}, filterRows() {}, mensagem() {},
        applyCourse: course => { selectedCourse = course; }, $: () => ({modal() {}}),
        post: async data => { request = data; return {ok: true, registos: '<tr>inscrito</tr>', total: 1,
            curso: {id: 42, titulo: 'Curso de teste', diploma: 'Frequência'}}; }};
    const load = extractFunction('    async function loadCourse()', "    $('#sf-verificar-curso-escolha').on", context);
    await load();
    assert.equal(request.get('acao'), 'curso_carregar');
    assert.equal(request.get('formacao_em_curso'), '42');
    assert.equal(context.registos.innerHTML, '<tr>inscrito</tr>');
    assert.equal(selectedCourse.id, 42);
    assert.equal(context.excluded.size, 0);
    assert.equal(elements['sf-filtro'].value, '');
    assert.equal(elements['sf-resultados'].hidden, false);
    assert.equal(elements['sf-verificar-curso-escolha'].disabled, false);
    assert.equal(context.analysing, false);
});
test('Adicionar deixa apenas o NIM disponivel e prepara o botao Verificar', () => {
    const inputs = ['nim', 'nome', 'genero', 'ramo'].map(name => ({name, value: 'valor', disabled: false, hidden: false}));
    let button;
    inputs[0].after = value => { button = value; };
    const save = {hidden: false};
    const row = {dataset: {}, querySelectorAll: () => inputs, querySelector: () => save};
    const prepare = extractFunction('    function prepareNimRow(', '    async function verifyNim(', {
        field: () => inputs[0], document: {createElement: () => ({})},
    });
    prepare(row);
    assert.equal(row.dataset.verificarNim, '1');
    assert.equal(inputs[0].disabled, false);
    assert.ok(inputs.slice(1).every(input => input.disabled && input.hidden && input.value === ''));
    assert.equal(save.hidden, true);
    assert.equal(button.textContent, 'Verificar');
    assert.equal(button.hidden, true);
});
test('Curso associado mostra o titulo e permite retirar cada inscrito, incluindo Ativos', () => {
    const elements = {'sf-curso-indicacao': {}, 'sf-curso-titulo': {}};
    const rows = [{dataset: {userId: '1', ativo: '1'}}, {dataset: {userId: '2'}}, {dataset: {}}];
    rows.forEach(row => {
        row.querySelector = selector => selector === '.sf-actions'
            ? {append: button => { row.button = button; }} : row.button;
    });
    const context = {curso: {id: 10, titulo: 'Curso TESTE', diploma: 'Frequência'},
        excluded: new Set(['2']), courseBusy: false, bulk: false, pending: 0, analysing: false,
        registos: {children: rows}, document: {getElementById: id => elements[id],
            createElement: () => ({classList: {toggle() {}}})}};
    const render = extractFunction('    function renderCourse()', '    function openCourse()', context);
    render();
    assert.equal(elements['sf-curso-indicacao'].hidden, false);
    assert.ok(elements['sf-curso-titulo'].textContent.includes('Curso TESTE'));
    assert.equal(rows[0].button.textContent, 'Retirar do Curso');
    assert.equal(rows[0].button.disabled, false);
    assert.equal(rows[1].button.textContent, 'Adicionar ao Curso');
    assert.equal(rows[2].button, undefined);
    context.curso = null;
    rows.forEach(row => { if (row.button) row.button.remove = () => { delete row.button; }; });
    render();
    assert.equal(elements['sf-curso-indicacao'].hidden, true);
    assert.ok(rows.every(row => !row.button));
});
const requestStart = source.indexOf('    async function courseRequest(');
const requestEnd = source.indexOf('    function mensagem(', requestStart);
function courseClient() {
    const calls = [];
    const context = {
        FormData, excluded: new Set(['2']), curso: {id: 10, diploma: 'Frequência'},
        coursePreview: {key: 'current', duplicados: [1]}, coursePreviewKey: () => 'current',
        post: async data => { calls.push(data); return {ok: true}; },
    };
    return {calls, request: vm.runInNewContext('(' + source.slice(requestStart, requestEnd).trim() + ')', context)};
}
test('Previa consulta o curso escolhido e respeita os retirados individualmente', async () => {
    const {request, calls} = courseClient();
    await request('curso_prever', ['1', '2', '3'], {id: 20, diploma: ''});
    assert.equal(calls[0].get('acao'), 'curso_prever');
    assert.equal(calls[0].get('formacao_em_curso'), '20');
    assert.deepEqual(calls[0].getAll('user_ids'), ['1', '2', '3']);
    assert.deepEqual(calls[0].getAll('excluded_ids'), ['2']);
    assert.deepEqual(calls[0].getAll('duplicados_confirmados'), []);
});
test('Gravacao confirma as inscricoes apresentadas no modal e mantem as exclusoes', async () => {
    const {request, calls} = courseClient();
    await request('curso_guardar', ['1', '2', '3'], {id: 20, diploma: 'Frequência'});
    assert.deepEqual(calls[0].getAll('duplicados_confirmados'), ['1']);
    assert.deepEqual(calls[0].getAll('excluded_ids'), ['2']);
    assert.equal(calls[0].get('curso_anterior'), '10');
});
test('Retirar da formacao continua a enviar a acao de remocao da inscricao', async () => {
    const {request, calls} = courseClient();
    await request('curso_retirar', ['1']);
    assert.equal(calls[0].get('acao'), 'curso_retirar');
    assert.equal(calls[0].get('formacao_em_curso'), '10');
    assert.deepEqual(calls[0].getAll('user_ids'), ['1']);
});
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
