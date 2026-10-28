const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('permission search and selecting all include groups hidden by the search', async () => {
    const listeners = {};
    const search = {value: 'formacao'};
    const count = {};
    const items = ['Formação', 'Administração'].map(name => ({
        dataset: {search: name}, hidden: false, input: {checked: false},
        querySelector() { return this.input; }
    }));
    const section = {querySelectorAll: () => items};
    const modal = {
        addEventListener(name, fn) { listeners[name] = fn; },
        querySelector(selector) { return selector === '[data-pv-perm-search]' ? search : selector === '[data-pv-perm-count]' ? count : null; },
        querySelectorAll(selector) { return selector === '[data-pv-perm-item]' ? items : [section]; }
    };
    vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../static/administracao/js/lista-global-edicao.js'), 'utf8'), {
        document: {getElementById: id => id === 'pvModalEdicao' ? modal : {addEventListener() {}}}
    });
    listeners.input({target: {matches: () => true}});
    assert.equal(items[0].hidden, false);
    assert.equal(items[1].hidden, true);
    const click = action => listeners.click({target: {closest: selector => selector === '[data-pv-perm-action]' ? {dataset: {pvPermAction: action}} : null}});
    click('visible-select');
    assert.equal(items[0].input.checked, true);
    assert.equal(items[1].input.checked, false);
    click('all-select');
    assert.ok(items.every(item => item.input.checked));
    assert.equal(count.textContent, '2 grupos selecionados');
    click('all-clear');
    assert.ok(items.every(item => !item.input.checked));
});

class Element {
    constructor() { this.listeners = {}; this.dataset = {}; this.value = ''; this.disabled = false; }
    addEventListener(name, fn) { (this.listeners[name] ||= []).push(fn); }
    async emit(name, target = this) {
        for (const fn of this.listeners[name] || []) await fn({target, preventDefault() {}});
    }
    replaceChildren(...options) { this.options = options; }
    add(option) { this.options.push(option); }
    showModal() { this.open = true; }
    close() { this.open = false; }
    focus() { this.focused = true; }
}

function harness() {
    const table = new Element(), modal = new Element();
    table.getAttribute = () => null;
    const events = [];
    table.dispatchEvent = event => events.push(event);
    const requests = [];
    let form, status, save, close, invalid, parents, dependents, loading, title, body, alert;
    let invalidResponse = false;
    const renderForm = () => {
        form = new Element(); form.action = '/modal/1/identificacao/';
        status = new Element(); save = new Element(); close = new Element();
        invalid = new Element(); body = new Element(); alert = new Element();
        const geral = new Element(); geral.name = 'pv-edicao-situacao_geral'; geral.value = '1';
        const posto = new Element(); posto.name = 'pv-edicao-posto_categoria_civil'; posto.value = '11';
        posto.dataset.pvChainParent = geral.name;
        const categoria = new Element(); categoria.name = 'pv-edicao-categoria_militar'; categoria.value = '33';
        categoria.dataset.pvChainParent = posto.name;
        parents = [geral, posto, categoria]; dependents = [posto, categoria];
        form.querySelectorAll = selector => selector === 'select' ? parents : dependents;
        form.querySelector = () => status;
        form.elements = {namedItem: name => parents.find(element => element.name === name)};
        form.closest = () => form;
    };
    Object.defineProperty(modal, 'innerHTML', {set: html => {
        if (html.includes('<header')) { loading = new Element(); title = new Element(); form = null; }
        else renderForm();
    }});
    modal.querySelector = selector => ({
        '[data-pv-edicao-form]': form, '#pvEdicaoTitulo': title, '.pv-ed-loading': loading,
        '[data-pv-edicao-erro]': alert, '[type="submit"]': save, '.pv-ed-body': body,
        '.pv-ed-invalid input, .pv-ed-invalid select, .pv-ed-invalid textarea': invalid,
    })[selector] || null;
    modal.querySelectorAll = () => close ? [close] : [];
    const button = new Element();
    button.dataset = {pvEditarUrl: '/modal/1/identificacao/', pvEditarTitulo: 'Dados Gerais'};
    button.closest = () => button;
    const mockFetch = async (url, options) => {
        requests.push({url, options});
        const resposta = (dados, status = 200) => ({ok: status < 400, status, headers: {get: () => 'application/json'}, json: async () => dados});
        if (options.method === 'POST') return invalidResponse
            ? resposta({sucesso: false, html: 'form-invalid'}, 422)
            : resposta({sucesso: true, situacao_id: 2, situacao: 'Adido', mensagem: 'Guardado'});
        if (url.includes('dependencias=1')) return resposta({campos: {
            'pv-edicao-posto_categoria_civil': {options: [{value: '22', label: 'Outro posto'}], value: '22'},
            'pv-edicao-categoria_militar': {options: [{value: '44', label: 'Outra categoria'}], value: '44'},
        }});
        return resposta({html: 'form-original'});
    };
    const context = vm.createContext({
        document: {getElementById: id => id === 'pvTabelaPessoasVinculadasRapida' ? table : modal},
        fetch: mockFetch, AbortController, URLSearchParams,
        Option: class {constructor(label, value) {this.value = value; this.label = label; this.dataset = {};}},
        CustomEvent: class {constructor(type, options) {this.type = type; this.detail = options.detail;}},
        FormData: class {constructor() {this.values = parents.map(element => [element.name, element.value]);}}
    });
    vm.runInContext(fs.readFileSync(path.join(__dirname, '../static/administracao/js/lista-global-edicao.js'), 'utf8'), context);
    return {table, modal, button, requests, events, form: () => form, parents: () => parents, save: () => save,
        invalid: () => invalid, validationError: () => {invalidResponse = true;}, valid: () => {invalidResponse = false;}};
}

test('AJAX individual editing refreshes chains, preserves validation errors and signals row refresh', async () => {
    const h = harness();
    await h.table.emit('click', h.button);
    assert.equal(h.modal.open, true);
    assert.ok(h.form());
    const geral = h.parents()[0];
    geral.value = '2';
    await h.modal.emit('change', geral);
    assert.equal(h.parents()[1].value, '22');
    assert.equal(h.parents()[2].value, '44');
    assert.ok(h.parents().every(element => !element.disabled));
    const dependencyRequest = new URL(h.requests[1].url, 'http://localhost');
    assert.equal(dependencyRequest.searchParams.get('pv-edicao-posto_categoria_civil'), '');
    assert.equal(dependencyRequest.searchParams.get('pv-edicao-categoria_militar'), '');
    h.validationError();
    await h.modal.emit('submit', h.form());
    assert.equal(h.modal.open, true);
    assert.equal(h.invalid().focused, true);
    assert.equal(h.save().disabled, false);
    assert.equal(h.events.length, 0);
    h.valid();
    await h.modal.emit('submit', h.form());
    assert.equal(h.modal.open, false);
    assert.equal(h.events[0].type, 'pv:registo-guardado');
    assert.equal(h.events[0].detail.situacao, 'Adido');
    assert.equal(h.requests.filter(request => request.options.method === 'POST').length, 2);
});

test('delete button is visible only while all three confirmations are checked', async () => {
    const h = harness();
    await h.table.emit('click', h.button);
    const submit = h.save();
    const checkboxes = [{checked: false}, {checked: false}, {checked: false}];
    const query = h.modal.querySelector;
    const queryAll = h.modal.querySelectorAll;
    h.modal.querySelector = selector => selector === '[data-pv-apagar-submit]' ? submit : query(selector);
    h.modal.querySelectorAll = selector => selector === 'input[type="checkbox"]' ? checkboxes : queryAll(selector);
    const change = () => h.modal.emit('change', {name: 'pv-conta-confirmar_conta'});
    await change();
    assert.equal(submit.hidden, true);
    assert.equal(submit.disabled, true);
    checkboxes[0].checked = checkboxes[1].checked = true;
    await change();
    assert.equal(submit.hidden, true);
    checkboxes[2].checked = true;
    await change();
    assert.equal(submit.hidden, false);
    assert.equal(submit.disabled, false);
    checkboxes[1].checked = false;
    await change();
    assert.equal(submit.hidden, true);
    assert.equal(submit.disabled, true);
});

test('NIM lock requires explicit unlocking and restores the original value when relocked', async () => {
    const listeners = {};
    const nim = {disabled: true, value: '18233297', getAttribute: () => '18233297', focus() { this.focused = true; }};
    const unlock = {value: ''};
    const icon = {};
    const lock = {attrs: {}, setAttribute(k, v) { this.attrs[k] = v; }, querySelector: () => icon};
    const modal = {
        addEventListener(name, fn) { listeners[name] = fn; },
        querySelector(selector) { return selector === '[name="pv-conta-username"]' ? nim : unlock; }
    };
    vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../static/administracao/js/lista-global-edicao.js'), 'utf8'), {
        document: {getElementById: id => id === 'pvModalEdicao' ? modal : {addEventListener() {}}}
    });
    const click = () => listeners.click({target: {closest: selector => selector === '[data-pv-nim-lock]' ? lock : null}});
    click();
    assert.equal(nim.disabled, false);
    assert.equal(unlock.value, '1');
    assert.equal(lock.attrs['aria-pressed'], 'true');
    assert.equal(icon.className, 'fa fa-lock-open');
    assert.equal(nim.focused, true);
    nim.value = 'Silva';
    click();
    assert.equal(nim.disabled, true);
    assert.equal(nim.value, '18233297');
    assert.equal(unlock.value, '');
    assert.equal(lock.attrs['aria-pressed'], 'false');
    assert.equal(icon.className, 'fa fa-lock');
});
