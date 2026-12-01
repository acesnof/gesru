function prepararFormulariosRequisicoes(root) {
    const modal = root.closest?.('.modal');
    for (const container of root.querySelectorAll('[data-aprovada="True"]')) {
        for (const input of container.querySelectorAll('input, textarea, select')) input.readOnly = true;
    }

    for (const form of root.querySelectorAll('[data-requisicoes-submissao]')) {
        form.addEventListener('submit', event => {
            if (form.dataset.submetido) event.preventDefault();
            form.dataset.submetido = 'true';
        });

        for (const input of form.querySelectorAll('input:is([name="data"], [name="data_recebida"], [name="data_saida"])[type="text"]')) {
            if (input.readOnly || input.disabled) {
                input.title = 'A data fica bloqueada após a primeira aprovação.';
                continue;
            }
            // calendário comum da aplicação: dentro do modal posiciona-se junto ao campo; só a caixa, sem botão de ícone
            if (window.GesruCalendario) GesruCalendario.inicializar(input, {dateFormat: 'd/m/Y', allowInput: true});
            else flatpickr(input, {dateFormat: 'd/m/Y', allowInput: true, appendTo: modal || undefined});
        }
    }

    const material = root.querySelector('#id_material');
    if (material) $(material).select2({width: '100%', dropdownParent: modal ? $(modal) : undefined});
}

function prepararTabelaRequisicoes(root) {
    const table = root.querySelector('[data-requisicoes-tabela]');
    if (!table) return;

    const search = root.querySelector('[data-requisicoes-pesquisa]');
    const count = root.querySelector('[data-requisicoes-total]');
    const empty = table.querySelector('[data-sem-registos]');
    const selectFilters = [...root.querySelectorAll('[data-requisicoes-coluna]')];
    const dateFilters = [...root.querySelectorAll('[data-requisicoes-data]')];
    const totals = [...table.querySelectorAll('[data-requisicoes-soma]')];
    const numberFormat = new Intl.NumberFormat('pt-PT');
    const moneyFormat = new Intl.NumberFormat('pt-PT', {style: 'currency', currency: 'EUR'});

    const normalize = value => value.toLocaleLowerCase('pt').normalize('NFD').replace(/\p{Diacritic}/gu, '');
    const rows = [...table.tBodies[0].rows]
        .filter(row => row !== empty && !row.cells[0]?.hasAttribute('colspan'))
        .map(row => ({
            row,
            cells: [...row.cells].map(cell => cell.innerText.trim()),
            text: normalize(row.innerText)
        }));
    if (rows[0]?.row.hasAttribute('data-ordem')) {
        rows.sort((a, b) =>
            b.row.dataset.ordem.localeCompare(a.row.dataset.ordem) ||
            b.row.dataset.numeroInterno.toLowerCase().localeCompare(a.row.dataset.numeroInterno.toLowerCase(), 'pt')
        );
        for (const {row} of rows) table.tBodies[0].insertBefore(row, empty);
    }

    function dateKey(value) {
        const parts = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(value.trim());
        return parts ? Number(parts[3]) * 10000 + Number(parts[2]) * 100 + Number(parts[1]) : null;
    }

    function numberValue(value) {
        const number = value.replace(/[^\d.,-]/g, '');
        return Number(number.includes(',') ? number.replaceAll('.', '').replace(',', '.') : number) || 0;
    }

    function update() {
        const term = normalize(search.value.trim());
        const filters = selectFilters.map(select => ({
            column: Number(select.dataset.requisicoesColuna),
            values: [...select.selectedOptions].map(option => option.value)
        }));
        const bounds = dateFilters.map(input => dateKey(input.value));
        const visible = rows.filter(({row, cells, text}) => {
            const date = dateKey(cells[1] || '');
            const matches = text.includes(term)
                && filters.every(({column, values}) => !values.length || values.includes(cells[column]))
                && (!bounds[0] || (date && date >= bounds[0]))
                && (!bounds[1] || (date && date <= bounds[1]));
            row.hidden = !matches;
            return matches;
        });

        count.textContent = numberFormat.format(visible.length);
        empty.hidden = visible.length !== 0;
        for (const total of totals) {
            const column = Number(total.dataset.requisicoesSoma);
            const sum = visible.reduce((value, {cells}) => value + numberValue(cells[column]), 0);
            total.textContent = (total.hasAttribute('data-moeda') ? moneyFormat : numberFormat).format(sum);
        }
    }

    for (const select of selectFilters) {
        const column = Number(select.dataset.requisicoesColuna);
        const options = new Set(rows.map(({cells}) => cells[column]).filter(Boolean));
        for (const option of [...options].sort((a, b) => a.localeCompare(b, 'pt'))) {
            select.add(new Option(option, option));
        }
    }
    $(selectFilters).select2({width: '100%', placeholder: 'Todos'}).on('change', update);
    for (const input of dateFilters) {
        flatpickr(input, {dateFormat: 'd/m/Y', allowInput: true});
        input.addEventListener('change', update);
        input.addEventListener('input', update);
    }
    search.addEventListener('input', update);
    root.querySelector('[data-requisicoes-limpar]').addEventListener('click', () => {
        search.value = '';
        $(selectFilters).val(null).trigger('change.select2');
        for (const input of dateFilters) input._flatpickr.clear(false);
        update();
    });
    update();
}

document.addEventListener('DOMContentLoaded', () => {
    prepararFormulariosRequisicoes(document);
    prepararTabelaRequisicoes(document);

    const modal = document.getElementById('requisicoes-modal');
    if (!modal) return;

    const dialog = bootstrap.Modal.getOrCreateInstance(modal);
    const content = modal.querySelector('.modal-content');
    const headers = {'X-Requisicoes-Modal': '1'};
    let loading;
    let saving = false;
    let refreshList = false;

    function replaceContent(html) {
        for (const input of content.querySelectorAll('input')) input._flatpickr?.destroy();
        $(content).find('select.select2-hidden-accessible').select2('destroy');
        content.innerHTML = html;
        prepararFormulariosRequisicoes(content);
        prepararTabelaRequisicoes(content);
        dialog.handleUpdate();
    }

    function showError(message) {
        const alert = document.createElement('div');
        alert.className = 'alert alert-danger m-3';
        alert.setAttribute('role', 'alert');
        alert.textContent = message;
        content.prepend(alert);
    }

    async function openForm(url) {
        loading?.abort();
        const request = new AbortController();
        loading = request;
        replaceContent('<div class="modal-body text-center" role="status">A carregar…</div>');
        dialog.show();
        try {
            const response = await fetch(url, {headers, signal: request.signal});
            if (response.redirected) {
                window.location.assign(response.url);
                return;
            }
            if (!response.ok) throw new Error();
            const html = await response.text();
            if (!request.signal.aborted) replaceContent(html);
        } catch {
            if (!request.signal.aborted) {
                replaceContent('<div class="modal-footer"><button type="button" class="btn btn-light btn-sm" data-bs-dismiss="modal">Fechar</button></div>');
                showError('Não foi possível carregar o formulário.');
            }
        }
    }

    document.addEventListener('click', event => {
        const link = event.target.closest('a[data-requisicoes-modal]');
        if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (!saving) openForm(link.href);
    });

    content.addEventListener('submit', async event => {
        const form = event.target;
        if (!form.matches('[data-requisicoes-submissao]')) return;
        event.preventDefault();
        if (saving) return;
        saving = true;
        const submit = form.querySelector('[type="submit"]');
        submit.disabled = true;
        try {
            const response = await fetch(form.action, {
                method: 'POST',
                body: new FormData(form),
                headers
            });
            if (response.redirected) {
                window.location.assign(response.url);
            } else if (response.status === 422) {
                replaceContent(await response.text());
            } else if (response.ok) {
                const result = await response.json();
                if (!result.sucesso) throw new Error();
                if (result.url) {
                    refreshList = true;
                    await openForm(result.url);
                } else {
                    window.location.reload();
                }
            } else {
                throw new Error();
            }
        } catch {
            showError('Não foi possível gravar. Verifique os dados e tente novamente.');
        } finally {
            saving = false;
            delete form.dataset.submetido;
            submit.disabled = false;
        }
    });

    modal.addEventListener('hide.bs.modal', event => {
        if (saving) event.preventDefault();
    });
    modal.addEventListener('hidden.bs.modal', () => {
        loading?.abort();
        replaceContent('');
        if (refreshList) window.location.reload();
    });
});
