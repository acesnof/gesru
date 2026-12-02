(() => {
    if (window.GesruCalendario) return;
    const data = document.getElementById('gesrud-feriados-calendario');
    if (!data || !window.flatpickr) return;

    const portugues = {
        firstDayOfWeek: 1,
        weekdays: {
            shorthand: ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'],
            longhand: ['Domingo', 'Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira', 'Sexta-feira', 'Sábado']
        },
        months: {
            shorthand: ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'],
            longhand: ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']
        },
        time_24hr: true,
        monthAriaLabel: 'Mês',
        yearAriaLabel: 'Ano',
        hourAriaLabel: 'Hora',
        minuteAriaLabel: 'Minuto',
        rangeSeparator: ' até '
    };

    flatpickr.l10ns.pt = portugues;
    flatpickr.localize(portugues);

    const feriados = new Map(Object.entries(JSON.parse(data.textContent)));

    function marcarFeriados(calendario) {
        return {
            onDayCreate(_datas, _texto, _instancia, dia) {
                const dataLocal = calendario.formatDate(dia.dateObj, 'Y-m-d');
                const descricao = feriados.get(dataLocal);
                if (!descricao) return;

                dia.classList.add('gesru-feriado');
                dia.title = descricao;
                const dataAcessivel = dia.getAttribute('aria-label');
                dia.setAttribute('aria-label', dataAcessivel ? `${dataAcessivel} — ${descricao}` : descricao);
            }
        };
    }

    function adicionarBotaoHoje(_datas, _texto, calendario) {
        if (calendario.config.noCalendar || !calendario.config.clickOpens || !calendario.calendarContainer) return;

        const rodape = document.createElement('div');
        rodape.className = 'gesru-calendario-rodape';
        const botao = document.createElement('button');
        botao.type = 'button';
        botao.className = 'btn btn-sm btn-link';
        botao.textContent = 'Hoje';
        rodape.append(botao);
        calendario.calendarContainer.append(rodape);

        const atualizar = () => { botao.disabled = !calendario.isEnabled(new Date(), true); };
        atualizar();
        calendario.config.onOpen.push(atualizar);

        botao.addEventListener('click', () => {
            const hoje = new Date();
            const dataSelecionada = calendario.selectedDates[0];
            if (dataSelecionada && calendario.config.enableTime) {
                hoje.setHours(dataSelecionada.getHours(), dataSelecionada.getMinutes(), dataSelecionada.getSeconds(), 0);
            }
            if (!calendario.isEnabled(hoje, true)) return;

            calendario.setDate(hoje, true);
            if (calendario.config.mode !== 'range') calendario.close();
        });
    }

    const plugins = flatpickr.defaultConfig.plugins || [];
    const onReady = [].concat(flatpickr.defaultConfig.onReady || [], adicionarBotaoHoje);
    flatpickr.setDefaults({disableMobile: true, plugins: [...plugins, marcarFeriados], onReady});

    const camposCalendario = 'input[type="date"], input[type="datetime-local"], input[data-gesrud-data-portugues], input[data-gesrud-data-hora-portugues]';
    const camposConvertidos = 'input[data-gesru-calendario-nativo]';
    const camposConfigurados = new WeakSet();

    // Dentro de um modal (position: fixed) o flatpickr soma o deslocamento da página (pageYOffset)
    // e, com a página deslocada, o calendário abre fora da vista. Posiciona em relação ao modal.
    function posicionarNoModal(instancia, elemento) {
        const modal = instancia.config.appendTo;
        const calendario = instancia.calendarContainer;
        if (!modal || !calendario) return;
        const alvo = (elemento || instancia._positionElement || instancia.altInput || instancia.input).getBoundingClientRect();
        const caixa = modal.getBoundingClientRect();
        const altura = calendario.offsetHeight;
        const largura = calendario.offsetWidth;
        const acima = window.innerHeight - alvo.bottom < altura + 4 && alvo.top > altura + 4;
        const topo = (acima ? alvo.top - altura - 2 : alvo.bottom + 2) - caixa.top + modal.scrollTop;
        const esquerda = Math.max(4, Math.min(alvo.left - caixa.left + modal.scrollLeft, modal.clientWidth - largura - 4));
        calendario.classList.toggle('arrowTop', !acima);
        calendario.classList.toggle('arrowBottom', acima);
        calendario.classList.remove('rightMost', 'centerMost');
        Object.assign(calendario.style, {top: topo + 'px', left: esquerda + 'px', right: 'auto'});
    }

    function converterCampo(campo, opcoes) {
        if (campo._flatpickr) {
            if (!opcoes || camposConfigurados.has(campo) || !campo.matches(camposConvertidos)) return;
            campo._flatpickr.destroy();
        }

        const dataHoraEmPortugues = campo.hasAttribute('data-gesrud-data-hora-portugues');
        const comHora = opcoes?.enableTime ?? (campo.type === 'datetime-local' || dataHoraEmPortugues);
        const dataEmPortugues = campo.hasAttribute('data-gesrud-data-portugues') || dataHoraEmPortugues;
        const valorInicial = campo.defaultValue;
        const passo = Number(campo.getAttribute('step'));
        const comSegundos = comHora && (
            (passo > 0 && passo % 60 !== 0) ||
            [campo.value, campo.min, campo.max].some(valor => /T\d{2}:\d{2}:/.test(valor))
        );
        const etiquetas = [...campo.labels];
        const id = campo.id;
        const modal = campo.closest('.modal, dialog');
        const ancorado = campo.hasAttribute('data-gesrud-calendario-ancorado');
        const formato = opcoes?.dateFormat ?? (dataHoraEmPortugues ? 'd/m/Y H:i' : comHora ? (comSegundos ? 'Y-m-d\\TH:i:S' : 'Y-m-d\\TH:i') : (dataEmPortugues ? 'd/m/Y' : 'Y-m-d'));
        const {mes, ...configuracao} = opcoes || {};
        const valor = campo.value;
        const dataInicial = /^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?)?$/.test(valor)
            ? flatpickr.parseDate(valor, valor.includes('T') ? (valor.length > 16 ? 'Y-m-d\\TH:i:S' : 'Y-m-d\\TH:i') : 'Y-m-d')
            : (dataHoraEmPortugues && /^\d{2}\/\d{2}\/\d{4} \d{2}:\d{2}$/.test(valor) ? flatpickr.parseDate(valor, 'd/m/Y H:i')
            : (dataEmPortugues && /^\d{2}\/\d{2}\/\d{4}$/.test(valor) ? flatpickr.parseDate(valor, 'd/m/Y') : undefined));
        const calendario = flatpickr(campo, {
            enableTime: comHora,
            enableSeconds: comSegundos,
            time_24hr: true,
            minuteIncrement: passo >= 60 && passo % 60 === 0 ? passo / 60 : 1,
            dateFormat: formato,
            altInput: true,
            altFormat: opcoes?.dateFormat ?? (comHora ? (comSegundos ? 'd/m/Y H:i:S' : 'd/m/Y H:i') : 'd/m/Y'),
            allowInput: !campo.readOnly,
            clickOpens: !campo.readOnly,
            minDate: campo.min || undefined,
            maxDate: campo.max || undefined,
            appendTo: modal || undefined,
            static: modal?.tagName === 'DIALOG' || ancorado,
            ...(modal && modal.tagName !== 'DIALOG' && !ancorado ? {position: posicionarNoModal} : {}),
            ...configuracao,
            ...(dataInicial ? {defaultDate: dataInicial} : {}),
            ...(mes ? {plugins: [new monthSelectPlugin({dateFormat: formato, altFormat: formato})]} : {}),
            onOpen(_datas, _texto, instancia) {
                if (!ancorado) return;
                const campoVisivel = instancia.altInput.getBoundingClientRect();
                const altura = instancia.calendarContainer.offsetHeight;
                const espacoAbaixo = window.innerHeight - campoVisivel.bottom;
                instancia.calendarContainer.classList.toggle('gesru-calendario-acima',
                    altura + 4 > espacoAbaixo && campoVisivel.top > espacoAbaixo);
            },
            onDestroy() {
                etiquetas.filter(etiqueta => etiqueta.htmlFor).forEach(etiqueta => {
                    etiqueta.htmlFor = id;
                });
                delete campo.dataset.gesruCalendarioNativo;
                camposConfigurados.delete(campo);
            }
        });

        // campos de texto em português (ex.: Guias de Marcha): o campo visível mantém o estilo do original
        if (dataEmPortugues && campo.getAttribute('style') && calendario.altInput) {
            calendario.altInput.setAttribute('style', campo.getAttribute('style'));
        }
        if (opcoes) camposConfigurados.add(campo);
        campo.dataset.gesruCalendarioNativo = dataInicial ? calendario.formatDate(dataInicial, formato) : valorInicial;
        atualizarEstadoCampo(campo);
        if (id) {
            calendario.altInput.id = id + '-calendario';
            etiquetas.filter(etiqueta => etiqueta.htmlFor === id).forEach(etiqueta => {
                etiqueta.htmlFor = calendario.altInput.id;
            });
        }
        for (const atributo of ['aria-label', 'aria-labelledby', 'aria-describedby', 'aria-invalid']) {
            if (campo.hasAttribute(atributo)) {
                calendario.altInput.setAttribute(atributo, campo.getAttribute(atributo));
            }
        }
    }

    window.GesruCalendario = {
        inicializar(alvo, opcoes) {
            const elementos = typeof alvo === 'string'
                ? document.querySelectorAll(alvo)
                : alvo instanceof Element ? [alvo] : alvo;
            for (const elemento of elementos) {
                if (elemento.matches('input')) converterCampo(elemento, opcoes);
                else elemento.querySelectorAll('input').forEach(campo => converterCampo(campo, opcoes));
            }
        }
    };

    function atualizarEstadoCampo(campo) {
        const calendario = campo._flatpickr;
        if (!calendario?.altInput) return;
        calendario.altInput.disabled = campo.disabled;
        calendario.altInput.hidden = campo.hidden;
        calendario.altInput.required = campo.required && !campo.disabled && !campo.hidden;
        if (campo.hidden || campo.disabled) calendario.close();
    }

    function percorrerCampos(no, seletor, acao) {
        if (!(no instanceof Element)) return;
        if (no.matches(seletor)) acao(no);
        no.querySelectorAll(seletor).forEach(acao);
    }

    document.addEventListener('DOMContentLoaded', () => {
        document.querySelectorAll(camposCalendario).forEach(converterCampo);

        new MutationObserver(alteracoes => {
            for (const alteracao of alteracoes) {
                if (alteracao.type === 'attributes' && alteracao.target.matches(camposConvertidos)) {
                    atualizarEstadoCampo(alteracao.target);
                    continue;
                }
                for (const no of alteracao.removedNodes) {
                    percorrerCampos(no, camposConvertidos, campo => {
                        if (!campo.isConnected) campo._flatpickr?.destroy();
                    });
                }
                for (const no of alteracao.addedNodes) {
                    percorrerCampos(no, camposCalendario, campo => {
                        if (campo.isConnected) converterCampo(campo);
                    });
                }
            }
        }).observe(document.body, {
            childList: true,
            subtree: true,
            attributeFilter: ['disabled', 'hidden', 'required']
        });
    });

    document.addEventListener('reset', evento => {
        setTimeout(() => {
            if (evento.defaultPrevented) return;
            for (const campo of evento.target.elements) {
                if (campo.matches(camposConvertidos)) {
                    campo._flatpickr?.setDate(campo.dataset.gesruCalendarioNativo, false);
                }
            }
        }, 0);
    });
})();
