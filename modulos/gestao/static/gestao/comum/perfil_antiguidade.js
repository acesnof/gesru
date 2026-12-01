function iniciarAntiguidadePerfil(editor) {
    const campoDoEditor = id => editor.querySelector('#' + id);
    if (!campoDoEditor('antiguidade')) return;


    const modalAntiguidade = campoDoEditor("antiguidade");
    const tbody = campoDoEditor("tbody_lista_antiguidades");
    const linhaArrastar = campoDoEditor("linha_arrastar_antiguidade");
    const filtroGlobal = campoDoEditor("filtro-global-antiguidade");
    const acoes = campoDoEditor("acoes_antiguidade");
    const btnCancelar = campoDoEditor("btn_cancelar_antiguidade");
    const btnConfirmar = campoDoEditor("btn_confirmar_antiguidade");
    const infoAntiguidade = campoDoEditor("info_antiguidade");

    const campoPosto = campoDoEditor("id_posto_categoria_civil");
    const campoCodigo = campoDoEditor("id_codigo_antiguidade_relativa");
    const campoSituacaoAtual = campoDoEditor("id_situacao_atual");

    const codigoAntiguidadeOriginalBD = modalAntiguidade.dataset.codigoOriginal;

    let linhaHover = null;
    let codigoProposto = null;
    let posicaoOriginal = null;
    let alterada = false;

    function centrarLinhaNaTabela() {
        const scroll = tbody.closest(".antiguidade-scroll");
        const linha = linhaArrastar.getBoundingClientRect();
        const tabela = scroll.getBoundingClientRect();
        scroll.scrollTop += linha.top - tabela.top - (scroll.clientHeight - linha.height) / 2;
    }

    function limparTexto(txt) {
        return txt ? txt.replace(/\s+/g, " ").trim().toLowerCase() : "";
    }

    function converterCodigo(valor) {
        if (!valor) return null;

        const numero = parseFloat(
            valor.toString()
                .replace(",", ".")
                .replace(/[^\d.-]/g, "")
        );

        return isNaN(numero) ? null : numero;
    }

    function converterNumero(valor) {
        if (!valor) return null;

        const numero = parseFloat(
            valor.toString()
                .replace(",", ".")
                .replace(/[^\d.-]/g, "")
        );

        return isNaN(numero) ? null : numero;
    }

    function converterData(valor) {
        if (!valor) return null;

        valor = valor.trim();

        let partes = valor.split("/");
        if (partes.length === 3) {
            return new Date(
                parseInt(partes[2], 10),
                parseInt(partes[1], 10) - 1,
                parseInt(partes[0], 10)
            );
        }

        partes = valor.split("-");
        if (partes.length === 3) {
            return new Date(
                parseInt(partes[0], 10),
                parseInt(partes[1], 10) - 1,
                parseInt(partes[2], 10)
            );
        }

        return null;
    }

    function formatarCodigo(valor) {
        if (valor === null || valor === undefined || isNaN(valor)) return "";
        return valor.toFixed(3);
    }

    function obterTextoSelect(select) {
        if (!select || select.selectedIndex < 0) return "";
        return select.options[select.selectedIndex].text.trim();
    }

    function obterSituacaoAtualTexto() {
        if (!campoSituacaoAtual || campoSituacaoAtual.selectedIndex < 0) {
            return "";
        }

        return campoSituacaoAtual.options[campoSituacaoAtual.selectedIndex].text.trim().toLowerCase();
    }

    function obterCodigoDaLinha(linha) {
        if (!linha) return null;
        return converterCodigo(linha.dataset.codigo);
    }

    function obterLinhaCima() {
        let anterior = linhaArrastar.previousElementSibling;

        while (anterior) {
            if (anterior.classList.contains("linha-antiguidade") && anterior.style.display !== "none") {
                return anterior;
            }

            anterior = anterior.previousElementSibling;
        }

        return null;
    }

    function obterLinhaBaixo() {
        let seguinte = linhaArrastar.nextElementSibling;

        while (seguinte) {
            if (seguinte.classList.contains("linha-antiguidade") && seguinte.style.display !== "none") {
                return seguinte;
            }

            seguinte = seguinte.nextElementSibling;
        }

        return null;
    }

    function calcularNovoCodigo() {
        const linhaCima = obterLinhaCima();
        const linhaBaixo = obterLinhaBaixo();

        const codigoCima = obterCodigoDaLinha(linhaCima);
        const codigoBaixo = obterCodigoDaLinha(linhaBaixo);

        if (codigoCima !== null && codigoBaixo !== null) {
            return (codigoCima + codigoBaixo) / 2;
        }

        if (codigoCima !== null && codigoBaixo === null) {
            return codigoCima + 1;
        }

        if (codigoCima === null && codigoBaixo !== null) {
            return codigoBaixo / 2;
        }

        return null;
    }

    function atualizarInfo() {
        // com posição proposta (arrastada ou colocada automaticamente) mostra Confirmar
        acoes.hidden = !alterada && codigoProposto === null;
        btnConfirmar.disabled = codigoProposto === null;
        const linhaCima = obterLinhaCima();
        const linhaBaixo = obterLinhaBaixo();

        const codigoAtual = campoCodigo?.value || "";
        const codigoVisivel = codigoProposto === null ? codigoAtual : formatarCodigo(codigoProposto);

        const textoCima = linhaCima ? linhaCima.children[2].innerText.trim() : "Início da lista";
        const textoBaixo = linhaBaixo ? linhaBaixo.children[2].innerText.trim() : "Fim da lista";

        const dragCodigo = campoDoEditor("drag_codigo_antiguidade");
        if (dragCodigo) {
            dragCodigo.innerText = codigoVisivel;
        }

        const descrever = (rotulo, valor) => {
            const linha = document.createElement("div");
            const titulo = document.createElement("strong");
            titulo.textContent = rotulo;
            linha.append(titulo, " " + valor);
            return linha;
        };
        infoAntiguidade.replaceChildren(
            descrever("Mais moderno que:", textoCima),
            descrever("Mais antigo que:", textoBaixo),
            descrever(codigoProposto === null ? "Código atual:" : "Novo código:", codigoVisivel || "—"),
        );
    }

    function filtrarTabela() {
        const termo = limparTexto(filtroGlobal.value);

        tbody.querySelectorAll("tr.linha-antiguidade").forEach(function (tr) {
            const textoLinha = limparTexto(tr.innerText);
            tr.style.display = (!termo || textoLinha.includes(termo)) ? "" : "none";
        });

        atualizarInfo();
    }

    function atualizarLinhaArrastavelComFormulario() {
        const dragCodigo = campoDoEditor("drag_codigo_antiguidade");
        const dragIdentificacao = campoDoEditor("drag_identificacao");
        const dragDataPromocao = campoDoEditor("drag_data_promocao");
        const dragClassificacao = campoDoEditor("drag_classificacao");

        const campoDataPromocao = campoDoEditor("id_data_posto_categoria_civil");
        const campoClassificacao = campoDoEditor("id_classificacao");

        const nomeMilitar = modalAntiguidade.dataset.nomeMilitar;
        const textoPostoCompleto = obterTextoSelect(campoPosto);

        let posto = textoPostoCompleto;

        if (textoPostoCompleto.includes("-")) {
            posto = textoPostoCompleto.split("-")[0].trim();
        }

        if (dragCodigo && campoCodigo) {
            dragCodigo.innerText = campoCodigo.value || "";
        }

        if (dragIdentificacao) {
            dragIdentificacao.replaceChildren();

            if (posto) {
                const postoNegrito = document.createElement("b");
                postoNegrito.textContent = posto;
                dragIdentificacao.append(postoNegrito);
            }

            if (nomeMilitar) {
                dragIdentificacao.append(posto ? "\u00a0" + nomeMilitar : nomeMilitar);
            }
        }

        if (dragDataPromocao && campoDataPromocao) {
            dragDataPromocao.innerText = campoDataPromocao.value || "";
        }

        if (dragClassificacao && campoClassificacao) {
            dragClassificacao.innerText = campoClassificacao.value || "";
        }
    }

    function colocarLinhaNoFimDaTabela() {
        tbody.appendChild(linhaArrastar);

        setTimeout(function () {
            centrarLinhaNaTabela();

            atualizarInfo();
        }, 250);
    }

    function colocarLinhaPeloCodigoAtual(linhasMesmoPosto) {
        const codigoAtual = campoCodigo ? converterCodigo(campoCodigo.value) : null;

        if (codigoAtual === null || !linhasMesmoPosto.length) {
            colocarLinhaNoFimDaTabela();
            return;
        }

        let linhaDestino = null;

        for (let i = 0; i < linhasMesmoPosto.length; i++) {
            const linha = linhasMesmoPosto[i];
            const codigoLinha = obterCodigoDaLinha(linha);

            if (codigoLinha === null) {
                continue;
            }

            if (codigoLinha > codigoAtual) {
                linhaDestino = linha;
                break;
            }
        }

        if (linhaDestino) {
            tbody.insertBefore(linhaArrastar, linhaDestino);
        } else {
            const ultimaLinhaMesmoPosto = linhasMesmoPosto[linhasMesmoPosto.length - 1];
            tbody.insertBefore(linhaArrastar, ultimaLinhaMesmoPosto.nextSibling);
        }

        setTimeout(function () {
            centrarLinhaNaTabela();

            atualizarInfo();
        }, 250);
    }

    function atualizarCodigoPelaSituacaoAtual() {
        if (!campoSituacaoAtual || !campoCodigo) {
            return;
        }

        const textoSituacao = obterSituacaoAtualTexto();

        if (textoSituacao === "ativo") {
            campoCodigo.value = codigoAntiguidadeOriginalBD || "0.000";
        } else {
            campoCodigo.value = "999.000";
        }

        campoCodigo.setAttribute("value", campoCodigo.value);

        campoCodigo.dispatchEvent(new Event("input", {bubbles: true}));
        campoCodigo.dispatchEvent(new Event("change", {bubbles: true}));

        const dragCodigo = campoDoEditor("drag_codigo_antiguidade");
        if (dragCodigo) {
            dragCodigo.innerText = campoCodigo.value;
        }
    }

    function colocarLinhaAutomaticamente() {
        const situacaoAtualTexto = obterSituacaoAtualTexto();

        if (situacaoAtualTexto !== "ativo") {
            colocarLinhaNoFimDaTabela();
            return;
        }

        const postoSelecionado = campoPosto ? campoPosto.value : "";

        const campoData = campoDoEditor("id_data_posto_categoria_civil");
        const campoNota = campoDoEditor("id_classificacao");

        const dataForm = campoData ? converterData(campoData.value) : null;
        const notaForm = campoNota ? converterNumero(campoNota.value) : null;

        if (!postoSelecionado) {
            colocarLinhaNoFimDaTabela();
            return;
        }

        const linhasMesmoPosto = Array.from(tbody.querySelectorAll("tr.linha-antiguidade"))
            .filter(function (linha) {
                return linha.dataset.postoId === postoSelecionado;
            });

        if (!linhasMesmoPosto.length) {
            colocarLinhaNoFimDaTabela();
            return;
        }

        /*
            Se não houver data de promoção/antiguidade, usa sempre o código atual.
            Isto resolve o caso de militares antigos sem data/nota.
        */
        if (!dataForm) {
            colocarLinhaPeloCodigoAtual(linhasMesmoPosto);
            return;
        }

        let linhaDestino = null;

        for (let i = 0; i < linhasMesmoPosto.length; i++) {
            const linha = linhasMesmoPosto[i];

            const dataLinha = converterData(linha.children[4].innerText);
            const notaLinha = converterNumero(linha.children[5].innerText);

            const formTemNota = notaForm !== null;
            const linhaTemNota = notaLinha !== null;

            if (!dataLinha) {
                continue;
            }

            if (dataLinha > dataForm) {
                linhaDestino = linha;
                break;
            }

            if (dataLinha.getTime() === dataForm.getTime()) {

                if (formTemNota && !linhaTemNota) {
                    linhaDestino = linha;
                    break;
                }

                if (!formTemNota && linhaTemNota) {
                    continue;
                }

                if (formTemNota && linhaTemNota) {
                    if (notaForm >= notaLinha) {
                        linhaDestino = linha;
                        break;
                    }

                    continue;
                }

                if (!formTemNota && !linhaTemNota) {
                    linhaDestino = linha;
                    break;
                }
            }
        }

        if (linhaDestino) {
            tbody.insertBefore(linhaArrastar, linhaDestino);
        } else {
            const ultimaLinhaMesmoPosto = linhasMesmoPosto[linhasMesmoPosto.length - 1];
            tbody.insertBefore(linhaArrastar, ultimaLinhaMesmoPosto.nextSibling);
        }

        setTimeout(function () {
            centrarLinhaNaTabela();

            atualizarInfo();
        }, 250);
    }

    linhaArrastar.addEventListener("dragstart", function (event) {
        if (!campoPosto?.value) {
            event.preventDefault();
            return;
        }
        event.dataTransfer.effectAllowed = "move";
        event.dataTransfer.setData("text/plain", "linha-arrastar-antiguidade");
    });

    tbody.addEventListener("dragover", function (event) {
        event.preventDefault();

        const linha = event.target.closest("tr.linha-antiguidade");

        if (!linha || linha.style.display === "none") return;

        if (linhaHover && linhaHover !== linha) {
            linhaHover.classList.remove("linha-drop-hover");
        }

        linhaHover = linha;
        linhaHover.classList.add("linha-drop-hover");
    });

    tbody.addEventListener("dragleave", function (event) {
        const linha = event.target.closest("tr.linha-antiguidade");

        if (linha) {
            linha.classList.remove("linha-drop-hover");
        }
    });

    tbody.addEventListener("drop", function (event) {
        event.preventDefault();

        const linhaDestino = event.target.closest("tr.linha-antiguidade");

        if (!linhaDestino || linhaDestino.style.display === "none") return;

        linhaDestino.classList.remove("linha-drop-hover");

        const rect = linhaDestino.getBoundingClientRect();
        const metade = rect.top + rect.height / 2;
        const posicaoAnterior = linhaArrastar.nextElementSibling;

        if (event.clientY < metade) {
            tbody.insertBefore(linhaArrastar, linhaDestino);
        } else {
            tbody.insertBefore(linhaArrastar, linhaDestino.nextSibling);
        }

        if (linhaArrastar.nextElementSibling !== posicaoAnterior) {
            alterada = linhaArrastar.nextElementSibling !== posicaoOriginal;
            codigoProposto = alterada ? calcularNovoCodigo() : null;
        }
        atualizarInfo();
    });

    filtroGlobal.addEventListener("input", filtrarTabela);

    if (campoSituacaoAtual) {
        campoSituacaoAtual.addEventListener("change", function () {
            codigoProposto = null;
            atualizarCodigoPelaSituacaoAtual();
            atualizarLinhaArrastavelComFormulario();
            colocarLinhaAutomaticamente();
            posicaoOriginal = linhaArrastar.nextElementSibling;
            alterada = false;
            atualizarInfo();
        });
    }

    btnCancelar.addEventListener("click", function () {
        tbody.insertBefore(linhaArrastar, posicaoOriginal);
        codigoProposto = null;
        alterada = false;
        atualizarInfo();
        centrarLinhaNaTabela();
        filtroGlobal.focus({preventScroll: true});
    });

    btnConfirmar.addEventListener("click", function () {
        if (codigoProposto === null) return;

        if (!campoCodigo) {
            alert("Campo código de antiguidade relativa não encontrado no formulário.");
            return;
        }

        const novoCodigoFormatado = formatarCodigo(codigoProposto);

        campoCodigo.value = novoCodigoFormatado;
        campoCodigo.setAttribute("value", novoCodigoFormatado);

        campoCodigo.dispatchEvent(new Event("input", {bubbles: true}));
        campoCodigo.dispatchEvent(new Event("change", {bubbles: true}));

        const dragCodigo = campoDoEditor("drag_codigo_antiguidade");
        if (dragCodigo) {
            dragCodigo.innerText = novoCodigoFormatado;
        }

        codigoProposto = null;
        alterada = false;
        modalAntiguidade.hidden = true;
        campoCodigo.scrollIntoView({block: 'center', behavior: 'smooth'});
    });

    // com a lista aberta, os botões do rodapé do modal (Cancelar/Guardar) ficam desativados
    function bloquearRodape() {
        const rodape = modalAntiguidade.closest('.modal')?.querySelector('.modal-footer');
        rodape?.querySelectorAll('button, a.btn').forEach(botao => {
            botao.disabled = !modalAntiguidade.hidden;
            botao.classList.toggle('disabled', !modalAntiguidade.hidden);
        });
    }
    new MutationObserver(bloquearRodape).observe(modalAntiguidade, {attributes: true, attributeFilter: ['hidden']});
    bloquearRodape();
    // ao fechar o modal com a lista aberta, o rodapé volta ao normal para o próximo formulário
    modalAntiguidade.closest('.modal')?.addEventListener('hidden.bs.modal', () => {
        modalAntiguidade.closest('.modal')?.querySelectorAll('.modal-footer button, .modal-footer a.btn').forEach(botao => {
            botao.disabled = false;
            botao.classList.remove('disabled');
        });
    }, {once: true});

    // gravar o formulário com a lista aberta e uma posição proposta: aplica primeiro o novo código
    const formulario = campoCodigo?.form;
    formulario?.addEventListener("submit", function () {
        if (!modalAntiguidade.hidden && codigoProposto !== null) {
            const novo = formatarCodigo(codigoProposto);
            campoCodigo.value = novo;
            campoCodigo.setAttribute("value", novo);
        }
    }, true);

    modalAntiguidade.addEventListener("perfil:mostrar", function () {
        codigoProposto = null;
        alterada = false;
        filtroGlobal.value = "";
        filtrarTabela();
        atualizarLinhaArrastavelComFormulario();
        const linhas = Array.from(tbody.querySelectorAll("tr.linha-antiguidade"));
        const posto = campoPosto?.value;
        const codigoAtual = converterCodigo(campoCodigo?.value);

        if (!posto) {
            tbody.appendChild(linhaArrastar);
            codigoProposto = 999;
        } else if (codigoAtual > 0 && codigoAtual !== 999) {
            const seguinte = linhas.find(linha => obterCodigoDaLinha(linha) > codigoAtual);
            tbody.insertBefore(linhaArrastar, seguinte || null);
        } else {
            const ultimaDoPosto = linhas.findLast(linha => linha.dataset.postoId === posto);
            const ordem = Array.from(campoPosto.options, opcao => opcao.value);
            const seguinte = ultimaDoPosto ? ultimaDoPosto.nextElementSibling : linhas.find(linha =>
                ordem.indexOf(linha.dataset.postoId) > ordem.indexOf(posto)
            );
            tbody.insertBefore(linhaArrastar, seguinte || null);
            codigoProposto = calcularNovoCodigo() ?? 1;
        }
        posicaoOriginal = linhaArrastar.nextElementSibling;
        atualizarInfo();
        filtroGlobal.focus({preventScroll: true});
        requestAnimationFrame(centrarLinhaNaTabela);
    });
}
