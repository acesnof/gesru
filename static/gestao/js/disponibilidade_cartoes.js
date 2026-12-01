document.addEventListener('DOMContentLoaded', () => {
    // Delegation also covers the requisition form loaded or replaced by AJAX.
    document.addEventListener('click', async event => {
        const button = event.target.closest('.gc-inline-toggle, .gc-inline .gc-page');
        if (!button) return;
        const root = button.closest('.gc-inline');
        const content = root.querySelector('.gc-inline-content');
        const toggle = root.querySelector('.gc-inline-toggle');
        if (button === toggle && !content.hidden) {
            content.hidden = true;
            toggle.setAttribute('aria-expanded', 'false');
            root.requestVersion = (root.requestVersion || 0) + 1;
            return;
        }
        content.hidden = false;
        toggle.setAttribute('aria-expanded', 'true');
        const version = root.requestVersion = (root.requestVersion || 0) + 1;
        content.textContent = 'A consultar disponibilidade…';
        const url = new URL(root.dataset.url, window.location.href);
        url.searchParams.set('acao', 'cartoes_disponibilidade');
        url.searchParams.set('compacto', '1');
        url.searchParams.set('pagina', button.dataset.pagina || '1');
        try {
            const response = await fetch(url, {credentials: 'same-origin'});
            if (!response.ok || response.redirected) throw new Error('Não foi possível consultar a disponibilidade. Feche e volte a expandir para tentar novamente.');
            const data = await response.json();
            if (root.requestVersion === version && root.isConnected) content.innerHTML = data.html;
        } catch (error) {
            if (root.requestVersion === version && root.isConnected) content.textContent = error.message;
        }
    });
});

// Requisição de material (perfil individual e modal da listagem):
// - clicar num cartão livre na grelha de disponibilidade preenche o «Número do cartão»;
// - ao marcar um cartão (acesso ou parqueamento), a data de entrega vazia fica com a data de hoje.
(() => {
    const hoje = () => {
        const d = new Date();
        return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    };
    const DATAS = {cartao_acesso: 'ca_data_entrega', cartao_parqueamento: 'cp_data_entrega'};

    document.addEventListener('click', event => {
        const cartao = event.target.closest('.gc-inline .gc-card.gc-livre');
        if (!cartao) return;
        const form = cartao.closest('form');
        const numero = cartao.querySelector('strong');
        if (!form || !numero) return;
        const marcar = form.elements.namedItem('cartao_acesso');
        if (marcar && !marcar.checked) { marcar.checked = true; marcar.dispatchEvent(new Event('change', {bubbles: true})); }
        const campo = form.elements.namedItem('numero_cartao');
        if (!campo) return;
        campo.value = numero.textContent.trim();
        campo.dispatchEvent(new Event('input', {bubbles: true}));
        campo.dispatchEvent(new Event('change', {bubbles: true}));
        form.querySelectorAll('.gc-card.gc-escolhido').forEach(c => c.classList.remove('gc-escolhido'));
        cartao.classList.add('gc-escolhido');
        campo.focus();
    });

    document.addEventListener('change', event => {
        const nomeData = DATAS[event.target.name];
        if (!nomeData || !event.target.checked || !event.target.form) return;
        const data = event.target.form.elements.namedItem(nomeData);
        if (data && !data.value) data.value = hoje();
    }, true);
})();
