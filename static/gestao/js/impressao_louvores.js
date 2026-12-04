document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('louvor-form');
    const preview = document.getElementById('louvor-paginas');
    const viewer = document.getElementById('louvor-visor');
    const resetView = document.getElementById('louvor-repor-vista');
    const template = document.getElementById('louvor-folha');
    const status = document.getElementById('louvor-estado');
    const printButton = document.getElementById('louvor-imprimir');
    const drafts = document.getElementById('louvor-rascunhos');
    const text = form.elements.texto;
    const fontSelect = document.getElementById('louvor-fontes');
    const fontInput = form.elements.fonte;
    const customFont = document.getElementById('louvor-fonte-personalizada');
    const dateFormat = new Intl.DateTimeFormat('pt-PT', {
        day: '2-digit', month: 'long', year: 'numeric', timeZone: 'UTC',
    });
    const numbers = new Intl.NumberFormat('pt-PT', {maximumFractionDigits: 2});
    let updateTimer;
    let viewScale = 1;
    let viewX = 0;
    let viewY = 0;
    let drag;

    const toolbar = document.querySelector('.louvor-barra');
    new ResizeObserver(() => {
        viewer.style.setProperty('--louvor-altura-barra', `${toolbar.offsetHeight}px`);
    }).observe(toolbar);

    function updateView() {
        preview.style.transform = `translate(${viewX}px, ${viewY}px) scale(${viewScale})`;
    }

    function zoomAt(x, y, factor) {
        const next = Math.max(0.35, Math.min(3, viewScale * factor));
        viewX = x - (x - viewX) * next / viewScale;
        viewY = y - (y - viewY) * next / viewScale;
        viewScale = next;
        updateView();
    }

    viewer.addEventListener('wheel', event => {
        if (!preview.childElementCount || !event.deltaY) return;
        event.preventDefault();
        const bounds = viewer.getBoundingClientRect();
        const delta = event.deltaMode === 1 ? event.deltaY * 16 : event.deltaY;
        const speed = Math.max(-180, Math.min(180, delta));
        zoomAt(event.clientX - bounds.left, event.clientY - bounds.top, Math.exp(-speed * 0.0015));
    }, {passive: false});

    viewer.addEventListener('pointerdown', event => {
        if (!preview.childElementCount || drag || event.button !== 0) return;
        drag = {id: event.pointerId, x: event.clientX - viewX, y: event.clientY - viewY};
        viewer.setPointerCapture(event.pointerId);
        viewer.classList.add('louvor-a-arrastar');
    });
    viewer.addEventListener('pointermove', event => {
        if (drag?.id !== event.pointerId) return;
        viewX = event.clientX - drag.x;
        viewY = event.clientY - drag.y;
        updateView();
    });
    viewer.addEventListener('lostpointercapture', () => {
        drag = null;
        viewer.classList.remove('louvor-a-arrastar');
    });
    viewer.addEventListener('keydown', event => {
        if (!preview.childElementCount) return;
        const moves = {ArrowLeft: [40, 0], ArrowRight: [-40, 0], ArrowUp: [0, 40], ArrowDown: [0, -40]};
        if (event.key === '+' || event.key === '-') {
            zoomAt(viewer.clientWidth / 2, viewer.clientHeight / 2, event.key === '+' ? 1.15 : 1 / 1.15);
        } else if (moves[event.key]) {
            viewX += moves[event.key][0];
            viewY += moves[event.key][1];
            updateView();
        } else {
            return;
        }
        event.preventDefault();
    });
    resetView.addEventListener('click', () => {
        viewScale = 1;
        viewX = viewY = 0;
        updateView();
    });

    function element(tag, text, className = '') {
        const node = document.createElement(tag);
        node.className = className;
        node.textContent = text;
        return node;
    }

    function signature() {
        const block = element('div', '', 'louvor-assinatura');
        const date = form.elements.data_louvor.value;
        if (date) {
            block.append(element('p', `Porto, ${dateFormat.format(new Date(date))}`));
        }
        for (const [name, className] of [
            ['funcao_signatario', ''],
            ['nome_signatario', 'louvor-signatario'],
            ['posto_signatario', ''],
        ]) {
            const value = form.elements[name].value.trim();
            if (value) block.append(element('p', value, className));
        }
        return block;
    }

    function heading() {
        const block = element('header', '', 'louvor-cabecalho');
        for (const [name, tag] of [
            ['cabecalho_instituicao', 'p'],
            ['cabecalho_unidade', 'p'],
            ['cabecalho_titulo', 'h2'],
        ]) {
            const value = form.elements[name].value.trim();
            if (value) block.append(element(tag, value));
        }
        return block;
    }

    function paragraphWords(line) {
        const words = [];
        let word;
        for (const [index, section] of line.trim().split(/(\*\*[^*]+?\*\*)/u).entries()) {
            const bold = index % 2 === 1;
            const content = bold ? section.slice(2, -2) : section;
            for (const part of content.match(/\S+|\s+/gu) || []) {
                if (/^\s/u.test(part)) {
                    if (word) word.push({part, bold});
                    word = null;
                } else {
                    if (!word) {
                        word = [];
                        words.push(word);
                    }
                    word.push({part, bold});
                }
            }
        }
        return words;
    }

    function setParagraph(node, words, start, end = words.length) {
        const parts = words.slice(start, end).flat();
        const content = document.createDocumentFragment();
        let strong;
        for (const [index, {part, bold}] of parts.entries()) {
            const value = index === parts.length - 1 ? part.trimEnd() : part;
            if (bold) {
                if (!strong) {
                    strong = document.createElement('strong');
                    content.append(strong);
                }
                strong.append(value);
            } else {
                strong = null;
                content.append(value);
            }
        }
        node.replaceChildren(content);
    }

    function paginate(paragraphs, settings, heightLimit = Infinity, pageLimit = Infinity) {
        preview.replaceChildren();
        let body;
        let pages = 0;
        function addPage() {
            if (pages >= pageLimit) return false;
            const page = template.content.firstElementChild.cloneNode(true);
            body = page.querySelector('.louvor-corpo');
            body.style.fontSize = `${settings.font}pt`;
            body.style.lineHeight = settings.spacing;
            body.style.fontFamily = `${CSS.escape(settings.family)}, Georgia, "Times New Roman", serif`;
            body.style.fontStyle = settings.italic ? 'italic' : 'normal';
            body.style.setProperty('--louvor-letra-assinatura', `${settings.signatureSize}pt`);
            body.style.setProperty('--louvor-letra-publicacao', `${settings.publicationSize}pt`);
            body.style.setProperty('--louvor-avanco', `${settings.indent}cm`);
            preview.append(page);
            pages++;
            return true;
        }

        function fits() {
            const last = body.lastElementChild.getBoundingClientRect();
            const area = body.getBoundingClientRect();
            return (last.bottom - area.top) / viewScale <= Math.min(heightLimit, area.height / viewScale) - 1;
        }

        addPage();
        const title = heading();
        if (title.children.length) body.append(title);
        for (const words of paragraphs) {
            let start = 0;
            while (start < words.length) {
                const marker = start ? ' louvor-continuacao' : '';
                const paragraph = element('p', '', 'louvor-paragrafo' + marker);
                setParagraph(paragraph, words, start);
                body.append(paragraph);
                if (fits()) break;

                // Find the last word that fits on the current page.
                let low = start;
                let high = words.length - 1;
                while (low < high) {
                    const middle = Math.ceil((low + high) / 2);
                    setParagraph(paragraph, words, start, middle);
                    if (fits()) low = middle;
                    else high = middle - 1;
                }
                if (low > start) {
                    setParagraph(paragraph, words, start, low);
                } else {
                    paragraph.remove();
                    if (!body.children.length) return Infinity;
                }
                if (!addPage()) return Infinity;
                start = low;
            }
        }

        const ending = element('div', '');
        const publication = form.elements.ordem_servico.value.trim();
        if (publication) {
            ending.append(element('p', publication, 'louvor-publicacao'));
        }
        const signer = signature();
        if (signer.children.length) ending.append(signer);
        if (!ending.children.length) return pages;
        body.append(ending);
        if (fits()) return pages;
        ending.remove();
        if (!addPage()) return Infinity;
        body.append(ending);
        return fits() ? pages : Infinity;
    }

    function render() {
        clearTimeout(updateTimer);
        const paragraphs = text.value.split(/\r?\n/u).map(paragraphWords).filter(words => words.length);
        const target = form.elements.paginas.valueAsNumber;
        const family = fontInput.value.trim() || 'Monotype Corsiva';
        const italic = form.elements.italico.value === 'True';
        const useRegularFallback = !italic && family.toLowerCase() === 'monotype corsiva';
        const preferred = {
            font: form.elements.tamanho_letra.valueAsNumber,
            spacing: form.elements.espacamento.valueAsNumber,
            indent: form.elements.avanco.valueAsNumber,
            family: useRegularFallback ? 'Times New Roman' : family,
            italic,
            signatureSize: form.elements.tamanho_assinatura.valueAsNumber,
            publicationSize: form.elements.tamanho_ordem_servico.valueAsNumber,
        };
        const layoutFields = ['paginas', 'tamanho_letra', 'espacamento', 'avanco', 'tamanho_assinatura', 'tamanho_ordem_servico'];
        printButton.disabled = true;
        resetView.disabled = true;
        if (!paragraphs.length || layoutFields.some(name => !form.elements[name].validity.valid || !form.elements[name].value)) {
            preview.replaceChildren();
            status.textContent = paragraphs.length ? 'Verifica as opções de paginação.' : 'Cola o texto do louvor para gerar a pré-visualização.';
            return false;
        }

        let settings = preferred;
        let pages = paginate(paragraphs, preferred, Infinity, target);
        if (pages > target) {
            // Reduce both settings only as much as the chosen page count requires.
            const at = ratio => ({
                ...preferred,
                font: Math.floor((8 + (preferred.font - 8) * ratio) * 10) / 10,
                spacing: Math.floor((1 + (preferred.spacing - 1) * ratio) * 100) / 100,
            });
            let low = 0;
            let high = 1;
            settings = at(low);
            pages = paginate(paragraphs, settings, Infinity, target);
            if (pages <= target) {
                for (let attempt = 0; attempt < 9; attempt++) {
                    const middle = (low + high) / 2;
                    if (paginate(paragraphs, at(middle), Infinity, target) <= target) low = middle;
                    else high = middle;
                }
                settings = at(low);
                pages = paginate(paragraphs, settings, Infinity, target);
            } else {
                pages = paginate(paragraphs, settings);
            }
        }

        if (pages < target) {
            // Make the occupied area shorter to distribute the text over more sheets.
            let low = 0;
            let high = preview.querySelector('.louvor-corpo').clientHeight + 1;
            for (let attempt = 0; attempt < 12; attempt++) {
                const middle = (low + high) / 2;
                if (paginate(paragraphs, settings, middle, target) < target) high = middle;
                else low = middle;
            }
            if (paginate(paragraphs, settings, low, target) === target) pages = target;
            else pages = paginate(paragraphs, settings);
        }

        if (!Number.isFinite(pages)) {
            status.textContent = 'Não foi possível paginar este texto. Verifica se há palavras ou segmentos demasiado longos.';
            return false;
        }
        const effective = `${pages} ${pages === 1 ? 'página' : 'páginas'} · ${numbers.format(settings.font)} pt · Espaçamento ${numbers.format(settings.spacing)}`;
        status.textContent = pages === target ? effective : `${effective}. A paginação pedida não é possível com este texto e estes limites.`;
        if (useRegularFallback) status.textContent += ' · Times New Roman Regular (Monotype Corsiva tem desenho inclinado).';
        printButton.disabled = false;
        resetView.disabled = false;
        return true;
    }

    drafts.addEventListener('change', () => {
        if (drafts.value) window.location.assign(drafts.value);
    });
    document.getElementById('louvor-apagar')?.addEventListener('submit', event => {
        if (!window.confirm('Apagar este rascunho de louvor?')) event.preventDefault();
    });
    function syncFontSelect() {
        const selected = Array.from(fontSelect.options).find(
            option => option.value.toLowerCase() === fontInput.value.trim().toLowerCase()
        );
        fontSelect.value = selected?.value || '';
        customFont.hidden = Boolean(fontSelect.value);
    }

    syncFontSelect();
    fontSelect.addEventListener('change', () => {
        customFont.hidden = Boolean(fontSelect.value);
        if (fontSelect.value) {
            fontInput.value = fontSelect.value;
            render();
        } else {
            fontInput.focus();
            fontInput.select();
        }
    });
    form.elements.italico.addEventListener('change', render);

    function toggleBold() {
        let start = text.selectionStart;
        let end = text.selectionEnd;
        const selected = text.value.slice(start, end);
        if (!selected.trim()) {
            text.focus();
            return;
        }
        let replacement;
        if (text.value.slice(start - 2, start) === '**' && text.value.slice(end, end + 2) === '**') {
            start -= 2;
            end += 2;
            replacement = selected;
        } else {
            const plain = selected.replace(/\*\*([^*]+?)\*\*/gu, '$1');
            replacement = /^\*\*[^*]+\*\*$/u.test(selected) ? plain :
                plain.replace(/^(\s*)(\S(?:.*?\S)?)([^\S\r\n]*)$/gmu, '$1**$2**$3');
        }
        text.setRangeText(replacement, start, end, 'select');
        text.focus();
        render();
    }

    document.getElementById('louvor-negrito').addEventListener('click', toggleBold);
    text.addEventListener('keydown', event => {
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'b') {
            event.preventDefault();
            toggleBold();
        }
    });
    const loadFonts = document.getElementById('louvor-carregar-fontes');
    const fontStatus = document.getElementById('louvor-estado-fontes');
    loadFonts.addEventListener('click', async () => {
        if (!window.queryLocalFonts) {
            fontStatus.textContent = 'Escreve o nome da fonte instalada no Windows.';
            return;
        }
        loadFonts.disabled = true;
        try {
            const fonts = await window.queryLocalFonts();
            if (!fonts.length) {
                fontStatus.textContent = 'Escreve o nome da fonte instalada no Windows.';
                return;
            }
            const options = fontSelect;
            const families = [...new Set([
                ...Array.from(options.options, option => option.value).filter(Boolean),
                ...fonts.map(font => font.family),
            ])].sort((a, b) => a.localeCompare(b, 'pt'));
            options.replaceChildren(
                ...families.map(family => new Option(family, family)),
                new Option('Outra fonte…', '')
            );
            syncFontSelect();
            fontStatus.textContent = 'Fontes carregadas.';
            options.focus();
        } catch {
            fontStatus.textContent = 'Escreve o nome da fonte ou permite o acesso às fontes locais.';
        } finally {
            loadFonts.disabled = false;
        }
    });
    form.addEventListener('input', () => {
        clearTimeout(updateTimer);
        updateTimer = setTimeout(render, 180);
    });
    printButton.addEventListener('click', () => {
        if (render()) window.print();
    });
    render();
});
