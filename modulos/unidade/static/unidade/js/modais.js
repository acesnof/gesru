(() => {
    const dialogSelector = '.modal';
    const chromeSelector = '.modal-content, .modal-header, .modal-footer, .pa-modal-footer';

    function ownElements(modal, selector) {
        return [...modal.querySelectorAll(selector)].filter(element => element.closest(dialogSelector) === modal);
    }

    function footerAction(button) {
        const text = (button.textContent.trim() || button.value || button.getAttribute('title') || '')
            .toLocaleLowerCase('pt');
        if (/^(apagar|eliminar|remover|excluir)\b/.test(text)) return ['danger', 'trash'];
        if (/^(cancelar|fechar|voltar)\b/.test(text)) return ['light', 'x'];
        if (/^(gravar|guardar|salvar)\b/.test(text)) return ['primary', 'device-floppy'];
        if (/^(confirmar|aplicar)\b/.test(text)) return ['primary', 'check'];
        return null;
    }

    function formatButton(button) {
        if (button.dataset.modeloModal) return;
        const action = footerAction(button);
        if (!action && !button.classList.contains('btn')) return;

        button.classList.add('btn', 'btn-sm');
        button.classList.remove('btn-xs', 'btn-lg');
        if (action) {
            const [variant, name] = action;
            for (const token of [...button.classList]) {
                if (/^btn-(?:(?:soft|outline)-)?(?:primary|secondary|light|white|default|success|danger|warning|info|dark)$/.test(token)) {
                    button.classList.remove(token);
                }
            }
            button.classList.add('btn-' + variant);
            const oldIcon = button.querySelector(':scope > i');
            const icon = document.createElement('i');
            icon.className = 'ti ti-' + name + ' me-1';
            icon.setAttribute('aria-hidden', 'true');
            if (oldIcon) oldIcon.replaceWith(icon);
            else if (!button.matches('input')) button.prepend(icon);
        }
        button.dataset.modeloModal = '1';
    }

    function formatHeader(header, confirmation) {
        if (header.querySelector('.pa-request-heading, .pa-modal-heading')) return;
        const title = header.querySelector('.modal-title, h1, h2, h3, h4, h5, h6');
        if (!title) return;

        const heading = document.createElement('div');
        heading.className = confirmation ? 'pa-modal-heading' : 'pa-request-heading';
        const badge = document.createElement('span');
        badge.className = confirmation ? 'pa-modal-icon' : 'pa-request-icon';
        const icon = document.createElement('i');
        icon.className = confirmation ? 'ti ti-trash' : 'ti ti-file-pencil';
        icon.setAttribute('aria-hidden', 'true');
        badge.append(icon);

        title.before(heading);
        const previousIcon = title.querySelector(':scope > i');
        if (previousIcon) previousIcon.hidden = true;
        title.classList.add('modal-title');
        heading.append(badge, title);
        header.classList.toggle('pa-modal-header', confirmation);

        for (const close of header.querySelectorAll('button.close, button.btn-close')) {
            close.classList.replace('close', 'btn-close');
            close.setAttribute('aria-label', 'Fechar');
            close.removeAttribute('aria-hidden');
            close.textContent = '';
        }
    }

    function formatModal(modal) {
        if (modal.hasAttribute('data-gesrud-sem-modelo')) return;  // modais com visual próprio (ex.: histórico de versões)
        if (modal.classList.contains('ai-pedido-modal') && !modal.classList.contains('unidade-modelo-modal')) return;
        for (const form of ownElements(modal, '.modal-body form')) {
            if (form.closest('.modal-content')?.querySelector('.modal-footer, .pa-modal-footer')) continue;
            const dismiss = form.querySelector('button[data-bs-dismiss="modal"]');
            const row = dismiss?.parentElement;
            if (row && row !== form && row.querySelector('button[type="submit"]')) {
                row.classList.remove('text-end', 'text-right');
                row.classList.add('modal-footer');
            }
        }

        const footers = ownElements(modal, '.modal-footer, .pa-modal-footer');
        const buttons = footers.flatMap(footer => [...footer.querySelectorAll('button, a.btn, input.btn')]);
        const confirmation = !modal.hasAttribute('data-modelo-modal-formulario')
            && buttons.some(button => footerAction(button)?.[0] === 'danger')
            && !buttons.some(button => footerAction(button)?.[0] === 'primary');

        modal.classList.add('unidade-modelo-modal', 'pa-modal', 'ai-pedido-modal');
        modal.classList.toggle('qop-modal', !confirmation);
        modal.classList.toggle('pa-confirm-modal', confirmation);
        ownElements(modal, '.modal-header').forEach(header => formatHeader(header, confirmation));
        if (confirmation) {
            for (const body of ownElements(modal, '.modal-body')) {
                if (body.querySelector('.pa-confirm-message, input:not([type="hidden"]), textarea, select')) continue;
                const message = document.createElement('div');
                message.className = 'pa-confirm-message';
                message.append(...body.childNodes);
                body.append(message);
            }
        }
        for (const footer of footers) {
            footer.classList.toggle('pa-modal-footer', confirmation);
            for (const button of footer.querySelectorAll('button, a.btn, input.btn')) formatButton(button);
            const actions = [...footer.children].filter(child => child.matches('.btn'));
            if (actions.length && !footer.querySelector(':scope > .pa-request-actions')) {
                const group = document.createElement('div');
                group.className = 'pa-request-actions';
                actions[0].before(group);
                group.append(...actions);
            }
        }
    }

    document.addEventListener('show.bs.modal', event => {
        if (event.target.matches(dialogSelector)) formatModal(event.target);
    });

    // Some request handlers replace the content of a modal that is already open.
    document.addEventListener('DOMContentLoaded', () => {
        new MutationObserver(records => {
            const modals = new Set();
            for (const record of records) {
                const modal = record.target.closest?.('.unidade-modelo-modal.show');
                if (!modal) continue;
                if ([...record.addedNodes].some(node => node instanceof Element &&
                    (node.matches(chromeSelector) || node.querySelector(chromeSelector)))) {
                    modals.add(modal);
                }
            }
            modals.forEach(formatModal);
        }).observe(document.body, {childList: true, subtree: true});
    });
})();
