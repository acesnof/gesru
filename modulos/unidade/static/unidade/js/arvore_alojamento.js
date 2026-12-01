(() => {
    const arvore = document.getElementById("aloj-arvore");
    const pesquisaArvore = document.getElementById("aloj-arvore-pesquisa");
    const ramos = [...arvore.querySelectorAll("button.tree-toggle")];
    const elementos = [...arvore.querySelectorAll("li")].filter(item => item.querySelector(":scope > .tree-node"));

    function painelRamo(botao) {
        return document.getElementById(botao.getAttribute("aria-controls"));
    }

    function chaveRamo(botao) {
        return (arvore.dataset.chaveRamos || "alojamento_expand_") + painelRamo(botao).id.slice("children-".length);
    }

    const abertosPorDefeito = new Set(window.depsParaExpandir || []);
    if (arvore.dataset.chaveRamos === "aloj_expand_") {
        const dependencia = localStorage.getItem("aloj_expand_dep");
        if (dependencia) {
            let ramo = document.getElementById("children-dep-" + dependencia);
            while (ramo?.classList.contains("tree-children")) {
                localStorage.setItem(arvore.dataset.chaveRamos + ramo.id.slice("children-".length), "1");
                ramo = ramo.parentElement.parentElement;
            }
            localStorage.removeItem("aloj_expand_dep");
        }
    }

    function definirRamo(botao, aberto, guardar) {
        painelRamo(botao).hidden = !aberto;
        botao.setAttribute("aria-expanded", aberto);
        if (guardar) {
            if (aberto) localStorage.setItem(chaveRamo(botao), "1");
            else localStorage.setItem(chaveRamo(botao), "0");
        }
    }

    function normalizarPesquisa(texto) {
        return texto.toLocaleLowerCase("pt").normalize("NFD").replace(/\p{Diacritic}/gu, "");
    }

    function filtrarArvore() {
        const pesquisa = normalizarPesquisa(pesquisaArvore.value.trim());
        const correspondencias = elementos.filter(item =>
            pesquisa && normalizarPesquisa(item.querySelector(":scope > .tree-node > .tree-label").textContent).includes(pesquisa)
        );
        const visiveis = new Set(correspondencias);
        for (const item of correspondencias) {
            item.querySelectorAll("li").forEach(filho => visiveis.add(filho));
            for (let pai = item.parentElement.closest("li"); pai; pai = pai.parentElement.closest("li")) {
                visiveis.add(pai);
            }
        }

        const resultados = new Set(correspondencias);
        for (const item of elementos) {
            item.hidden = Boolean(pesquisa) && !visiveis.has(item);
            item.toggleAttribute("data-aloj-resultado", resultados.has(item));
        }
        for (const botao of ramos) {
            const painel = painelRamo(botao);
            const guardado = localStorage.getItem(chaveRamo(botao));
            const aberto = pesquisa
                ? Boolean(painel.querySelector(":scope > li:not([hidden])"))
                : guardado === "1" || (guardado === null && abertosPorDefeito.has(painel.id.slice("children-".length)));
            definirRamo(botao, aberto, false);
        }
        document.getElementById("aloj-arvore-total").textContent = pesquisa ? correspondencias.length : elementos.length;
        document.getElementById("aloj-arvore-unidade").textContent = pesquisa ? "resultados" : "elementos";
        document.getElementById("aloj-arvore-vazia").hidden = !pesquisa || correspondencias.length > 0;
    }

    arvore.addEventListener("click", evento => {
        const botao = evento.target.closest("button.tree-toggle");
        if (botao) definirRamo(botao, botao.getAttribute("aria-expanded") === "false", !pesquisaArvore.value.trim());
    });

    for (const [id, aberto] of [["aloj-arvore-expandir", true], ["aloj-arvore-recolher", false]]) {
        document.getElementById(id).addEventListener("click", () => {
            const guardar = !pesquisaArvore.value.trim();
            for (const botao of ramos) {
                if (!botao.closest("li").hidden) definirRamo(botao, aberto, guardar);
            }
        });
    }

    pesquisaArvore.addEventListener("input", filtrarArvore);
    document.getElementById("aloj-arvore-limpar").addEventListener("click", () => {
        pesquisaArvore.value = "";
        filtrarArvore();
        pesquisaArvore.focus();
    });
    filtrarArvore();
})();
