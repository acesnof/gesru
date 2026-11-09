const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.resolve(__dirname, '../../../static/gestao/js/curso_formacao.js'), 'utf8');
const start = source.indexOf('    function documentLinks()');
const end = source.indexOf('    let current =', start);
test('Documentos usam apenas o curso, sem data de referencia', () => {
    const links = [{href: '/gestao/documento/?formacao=42'}, {href: '/gestao/outro/?formacao=42'}];
    const update = vm.runInNewContext('(' + source.slice(start, end).trim() + ')', {
        URL, documents: {querySelectorAll: () => links},
        window: {location: {href: 'http://localhost/gestao/'}}
    });
    update();
    links.forEach(link => {
        const url = new URL(link.href);
        assert.equal(url.searchParams.get('formacao'), '42');
        assert.equal(url.searchParams.has('data'), false);
        assert.equal(url.searchParams.get('por_curso'), '1');
        assert.equal(link.target, '_blank');
        assert.equal(link.rel, 'noopener');
    });
    links[0].href += '&data=antiga';
    update();
    assert.equal(new URL(links[0].href).searchParams.has('data'), false);
});
