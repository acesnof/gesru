const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('catálogo único inicia AJAX sem navegação nem filtro de catálogos', async () => {
    const elements = new Map();
    function element(key) {
        if (!elements.has(key)) {
            elements.set(key, {
                dataset: {}, listeners: {}, style: {setProperty() {}},
                classList: {toggle() {}}, textContent: '', innerHTML: '',
                addEventListener(name, handler) { this.listeners[name] = handler; },
                appendChild() {}, querySelector: selector => element(key + ' ' + selector),
                querySelectorAll: () => [],
            });
        }
        return elements.get(key);
    }
    const root = element('root');
    root.dataset = {
        listUrl: '/gestao/cursos/?ajax=1', title: 'Cursos',
        description: 'Gestão de cursos', icon: 'fa-graduation-cap',
    };
    root.querySelector = selector => {
        if (selector === '.catalogos-filter' || selector.startsWith('.catalogo-nav-item')) return null;
        return element(selector);
    };
    const requests = [];
    const context = vm.createContext({
        document: {
            getElementById: id => id === 'catalogos-admin' ? root : element(id),
            querySelector: element, createElement: () => element(Symbol()),
            body: {appendChild() {}},
        },
        window: {}, URLSearchParams, AbortController,
        fetch: async url => {
            requests.push(url);
            return {ok: true, json: async () => ({
                colunas: ['Curso'], itens: [{
                    celulas: ['Curso de teste'], identificacao: 'Curso de teste',
                    editar_url: '/editar/', eliminar_url: '/eliminar/',
                }], criar_url: '/criar/', slug: 'cursos', total: 1,
                pagina: 1, total_paginas: 1, inicio: 1, fim: 1,
            })};
        },
    });
    vm.runInContext(fs.readFileSync(path.join(__dirname,
        '../../administracao/static/administracao/js/catalogos.js'), 'utf8'), context);
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(requests.length, 1);
    const url = new URL(requests[0], 'http://localhost');
    assert.equal(url.searchParams.get('ajax'), '1');
    assert.equal(url.searchParams.get('pagina'), '1');
    assert.equal(element('.catalogos-meta').textContent, '1 registo encontrado');
    assert.equal(element('.catalogos-new').disabled, false);
    assert.match(element('.catalogos-table tbody').innerHTML, /Curso de teste/);
});
