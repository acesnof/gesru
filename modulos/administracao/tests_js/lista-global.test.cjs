const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

// Small DOM adapter to exercise selection and asynchronous requests without
// needing browser packages. The Django tests render and verify the real HTML.
class Element {
    constructor(tag = '') {
        this.tag = tag;
        this.children = [];
        this.listeners = {};
        this.style = {};
        this.dataset = {};
        this.value = '';
        this.checked = false;
        this.disabled = false;
        this.textContent = '';
        this.classList = {toggle: (name, value) => { this.selected = value; }};
    }
    addEventListener(name, fn) { (this.listeners[name] ||= []).push(fn); }
    async emit(name, target = this) {
        for (const fn of this.listeners[name] || []) await fn({target, preventDefault() {}});
        await new Promise(resolve => setImmediate(resolve));
    }
    appendChild(child) { this.children.push(child); }
    append(...children) { this.children.push(...children); }
    setAttribute(name, value) { this[name] = value; }
    add(option) {
        this.children.push(option);
        if (this.children.length === 1) this.value = option.value;
    }
    matches(selector) { return selector === '.pv-selecionar-pessoa'; }
    showModal() { this.open = true; }
    close() { this.open = false; }
    focus() {}
}

function harness() {
    const ids = {};
    const byId = id => ids[id] ||= new Element();
    const body = new Element();
    let rows;
    const setRows = values => {
        rows = values.map(id => {
            const row = new Element();
            const check = new Element('input');
            check.value = String(id);
            row.querySelector = () => check;
            check.closest = selector => selector === 'tr[data-pv-row]' ? row : check;
            return row;
        });
    };
    setRows([1, 2]);
    Object.defineProperty(body, 'innerHTML', {set: html => setRows(JSON.parse(html))});
    body.querySelectorAll = () => rows;
    const table = byId('pvTabelaPessoasVinculadasRapida');
    table.querySelector = () => body;
    const form = byId('pvFormSubunidade');
    form.dataset = {urlDatas: '/datas/', urlSubunidade: '/subunidade/', urlSituacao: '/situacao/', urlAntiguidade: '/antiguidade/'};
    form.reset = () => {};
    byId('pvPaginacaoInicial').textContent = JSON.stringify({pagina: 1, paginas: 3, total_filtrado: 5, total: 5, inicio: 1, fim: 2});
    const filter = new Element('input');
    filter.name = 'sem_subunidade';
    const requests = [];
    let fail = false;
    let race = false;
    const response = (data, ok = true) => ({
        ok, status: ok ? 200 : 500, headers: {get: () => ok ? 'application/json' : 'text/html'}, json: async () => data
    });
    const mockFetch = async (url, options) => {
        requests.push({url, options});
        if (options.method === 'POST') return response({total: JSON.parse(options.body.data.get('pessoas_json')).length});
        const params = new URL(url, 'http://localhost').searchParams;
        if (fail) return response(null, false);
        if (params.has('selecionar_todos')) return response({ids: params.has('sem_subunidade') ? [2, 4] : [1, 2, 3, 4, 5]});
        const page = Number(params.get('page') || 1);
        const values = params.has('sem_subunidade') ? [2, 4] : page === 1 ? [1, 2] : [3, 4];
        if (race && params.get('q') === 'old') {
            await new Promise(resolve => setTimeout(resolve, 60));
            return response({html: '[99]', pagina: 1, paginas: 1, total_filtrado: 1, total: 5, inicio: 1, fim: 1});
        }
        return response({html: JSON.stringify(values), pagina: page, paginas: params.has('sem_subunidade') ? 1 : 3,
            total_filtrado: params.has('sem_subunidade') ? 2 : 5, total: 5, inicio: page === 1 ? 1 : 3, fim: page === 1 ? 2 : 4});
    };
    const context = vm.createContext({
        document: {getElementById: byId, querySelectorAll: () => [filter], querySelector: () => new Element(),
            createElement: tag => new Element(tag), createTextNode: text => ({textContent: text})},
        location: {pathname: '/lista/', search: ''}, URLSearchParams, AbortController, setTimeout, clearTimeout,
        Option: class {constructor(text, value) {this.value = value;}},
        FormData: class {constructor() {this.data = new Map();} set(key, value) {this.data.set(key, value);}},
        fetch: mockFetch
    });
    vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/administracao/js/lista-global.js'), 'utf8'), context);
    return {byId, body, rows: () => rows, filter, requests, fail: value => {fail = value;}, race: () => {race = true;}};
}

test('selection survives pages and filters, bulk edits span pages, and stale responses are ignored', async () => {
    const h = harness();
    const count = () => h.byId('pvTotalSelecionadas').textContent;
    h.byId('pvSelecionarTodas').checked = true;
    await h.byId('pvSelecionarTodas').emit('change');
    assert.match(count(), /^2 pessoas/);
    await h.byId('pvPaginaSeguinte').emit('click');
    const third = h.rows()[0].querySelector();
    third.checked = true;
    await h.body.emit('change', third);
    assert.match(count(), /^3 pessoas/);
    await h.byId('pvPaginaAnterior').emit('click');
    assert.ok(h.rows().every(row => row.querySelector().checked));
    await h.byId('pvOrdenarAntiguidadeDesc').emit('click');
    assert.equal(new URL(h.requests.at(-1).url, 'http://localhost').searchParams.get('ordem_antiguidade'), 'desc');
    assert.ok(h.rows().every(row => row.querySelector().checked));
    await h.byId('pvOrdenarAntiguidadeAsc').emit('click');
    assert.equal(new URL(h.requests.at(-1).url, 'http://localhost').searchParams.get('ordem_antiguidade'), 'asc');
    h.filter.checked = true;
    await h.filter.emit('change');
    assert.equal(new URL(h.requests.at(-1).url, 'http://localhost').searchParams.get('ordem_antiguidade'), 'asc');
    assert.equal(h.rows()[0].querySelector().checked, true);
    assert.equal(h.rows()[1].querySelector().checked, false);
    await h.byId('pvSelecionarResultados').emit('click');
    assert.match(count(), /^4 pessoas/);
    await h.byId('pvAlterarDataSubunidade').emit('click');
    assert.equal(h.byId('pvModalSubunidade').open, true);
    await h.byId('pvFormSubunidade').emit('submit');
    const post = h.requests.find(request => request.options.method === 'POST');
    assert.equal(post.url, '/datas/');
    assert.deepEqual(JSON.parse(post.options.body.data.get('pessoas_json')), ['1', '2', '3', '4']);
    assert.match(count(), /^0 pessoas/);
    assert.equal(h.byId('pvModalSubunidade').open, false);
    h.byId('pvSelecionarTodas').checked = true;
    await h.byId('pvSelecionarTodas').emit('change');
    await h.byId('pvAlterarAntiguidade').emit('click');
    assert.equal(h.byId('pvFormSubunidade').action, '/antiguidade/');
    assert.equal(h.byId('pvCamposAntiguidade').hidden, false);
    assert.equal(h.byId('pvNovaAntiguidade').disabled, false);
    assert.equal(h.byId('pvNovaSituacao').disabled, true);
    assert.equal(h.byId('pvNovaSubunidade').disabled, true);
    await h.byId('pvFormSubunidade').emit('submit');
    assert.equal(h.requests.filter(request => request.options.method === 'POST').at(-1).url, '/antiguidade/');
    assert.match(count(), /^0 pessoas/);

    h.race();
    h.byId('pvPesquisaRapida').value = 'old';
    const oldRequest = h.filter.emit('change');
    h.byId('pvPesquisaRapida').value = 'new';
    await h.filter.emit('change');
    await oldRequest;
    await new Promise(resolve => setTimeout(resolve, 80));
    assert.notEqual(h.rows()[0].querySelector().value, '99');

    h.fail(true);
    await h.filter.emit('change');
    assert.match(h.byId('pvPesquisaRapidaContador').textContent, /HTTP 500/);
    assert.equal(h.byId('pvSelecionarResultados').disabled, true);
    h.fail(false);
    await h.filter.emit('change');
    assert.equal(h.byId('pvSelecionarResultados').disabled, false);
});
