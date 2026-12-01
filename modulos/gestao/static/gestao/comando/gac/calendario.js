/* Calendário partilhado GAC. Datas de dia inteiro usam fim exclusivo na API. */
(function () {
    'use strict';
    document.addEventListener('DOMContentLoaded', function () {
        const root = document.getElementById('gac-area-calendar');
        if (!root) return;
        const $id = id => document.getElementById(id);
        const form = $id('gac-event-form');
        const categoryForm = $id('gac-category-form');
        const people = JSON.parse($id('gac-pessoas-data').textContent);
        const initialEvent = JSON.parse($id('gac-evento-inicial').textContent);
        let selectedPeople = new Set(), eventPeople = [], isCancelled = false;
        const invitationStages = ['convite_recebido', 'convite_encaminhado', 'convite_resposta_recebida', 'convite_entidade_respondida'];
        const invitationNext = ['Aguardar receção do convite', 'Encaminhar ao Comandante', 'Aguardar decisão do Comandante', 'Responder à entidade'];
        const decisionLabel = value => ({participa: 'Participa', nao_participa: 'Não participa', representante: 'Aceita e envia representante'}[value] || '');
        const csrf = form.elements.csrfmiddlewaretoken.value;
        const urls = {events: root.dataset.eventos, categories: root.dataset.categorias, alerts: root.dataset.alertas};
        let alertsRequest = 0;
        async function refreshCalendarAndAlerts() {
            calendar.refetchEvents();
            const anchor = $id('gac-alerts-anchor');
            if (!anchor) return;
            const requestId = ++alertsRequest;
            try {
                const result = await api(urls.alerts);
                if (requestId !== alertsRequest) return;
                if (typeof result.html !== 'string') throw new Error('Resposta de alertas inválida.');
                $id('gac-header-alerts')?.remove();
                $id('gac-header-alerts-separator')?.remove();
                anchor.insertAdjacentHTML('afterend', result.html);
            } catch (_) {
                notice('Alteração guardada. Não foi possível atualizar os alertas; atualize a página para consultar a contagem.', true);
            }
        }
        let categories = [], events = [], hidden = new Set(), busy = false, searchTimer;
        const todayParts = new Intl.DateTimeFormat('en-CA', {timeZone: 'Europe/Lisbon', year: 'numeric', month: '2-digit', day: '2-digit'}).formatToParts(new Date());
        const part = key => todayParts.find(p => p.type === key).value;
        let selectedDay = `${part('year')}-${part('month')}-${part('day')}`;
        if (initialEvent) selectedDay = initialEvent.start.slice(0, 10);
        const dayDate = value => new Date(value.slice(0, 10) + 'T12:00:00Z');
        function addDays(value, count) { const d = dayDate(value); d.setUTCDate(d.getUTCDate() + count); return d.toISOString().slice(0, 10); }
        const dayLabel = day => dayDate(day).toLocaleDateString('pt-PT', {timeZone: 'UTC', weekday: 'long', day: 'numeric', month: 'long'});
        function node(tag, text, className) { const el = document.createElement(tag); if (text) el.textContent = text; if (className) el.className = className; return el; }
        function notice(text, error) { const box = $id('gac-notice'); box.textContent = text; box.className = 'alert ' + (error ? 'alert-danger' : 'alert-success'); }
        function errors(id, text) { const box = $id(id); box.textContent = text || ''; box.classList.toggle('d-none', !text); }
        function saveStatus(text) { errors('gac-save-status', text); }
        function showSaveError(text, field) {
            errors('gac-event-errors', text); saveStatus(text);
            if (field) {
                field.classList.add('is-invalid'); field.setAttribute('aria-invalid', 'true');
                field.scrollIntoView({block: 'center'}); field.focus({preventScroll: true});
            } else {
                $id('gac-event-errors').scrollIntoView({block: 'start'});
            }
        }
        async function api(url, data) {
            const options = {credentials: 'same-origin', headers: {'X-Requested-With': 'XMLHttpRequest'}};
            if (data) Object.assign(options, {method: 'POST', body: data, headers: {...options.headers, 'X-CSRFToken': csrf}});
            let response;
            try { response = await fetch(url, options); } catch (_) { throw new Error('Não foi possível ligar ao servidor. Tente novamente.'); }
            let result;
            try { result = await response.json(); } catch (_) { throw new Error('Não foi possível concluir o pedido. Atualize a página ou tente novamente.'); }
            if (!response.ok) {
                const labels = {titulo: 'Título', inicio: 'Início', fim: 'Fim', categoria: 'Categoria', nome: 'Nome', cor: 'Cor', participantes: 'Participantes', guia_marcha_data_pedido: 'Data do pedido da Guia de Marcha', convite_recebido: 'Receção do convite', convite_encaminhado: 'Encaminhamento', convite_resposta_recebida: 'Resposta do Comandante', convite_entidade_respondida: 'Resposta à entidade', convite_decisao: 'Decisão do Comandante', __all__: 'Evento'};
                labels.convite_data_envio_resposta = 'Data de envio da resposta';
                throw new Error(result.erro || Object.entries(result.erros || {}).map(([k, values]) => (labels[k] || k) + ': ' + values.join(' ')).join('\n') || 'O pedido não foi concluído.');
            }
            return result;
        }
        function visible(event) { return !hidden.has(String(event.extendedProps.categoria || 'none')); }
        function paintSelectedDay() {
            root.querySelectorAll('.fc-daygrid-day[data-date]').forEach(el => el.classList.toggle('gac-selected-day', el.dataset.date === selectedDay));
        }
        function renderDay() {
            $id('gac-day-title').textContent = dayLabel(selectedDay);
            const container = $id('gac-day-events'); container.replaceChildren();
            const dayEvents = events.filter(e => visible(e) && e.start.slice(0, 10) <= selectedDay &&
                (e.end.slice(0, 10) > selectedDay || (e.end.slice(0, 10) === selectedDay && !e.allDay && e.end.slice(11, 19) !== '00:00:00')));
            if (!dayEvents.length) {
                const empty = node('div', '', 'gac-empty'); empty.append(node('i', '', 'fad fa-calendar-check'), node('span', 'Sem eventos neste dia.')); container.append(empty);
            }
            dayEvents.forEach(e => {
                const button = node('button', '', 'gac-day-event'); button.type = 'button'; button.style.setProperty('--event-color', e.borderColor || e.backgroundColor);
                if (e.extendedProps.passado && e.extendedProps.tipo !== 'prazo_resposta') button.classList.add('gac-day-event-past');
                const range = e.extendedProps.tipo === 'prazo_resposta' ? 'Data limite de resposta' : (e.allDay ? 'Dia inteiro' : `${e.start.slice(11, 16)} — ${e.end.slice(11, 16)}`);
                button.append(node('span', range, 'gac-event-time'), node('strong', e.title), node('small', e.extendedProps.categoria_nome));
                if (e.start.slice(0, 10) !== e.end.slice(0, 10) && (!e.allDay || addDays(e.end, -1) !== e.start.slice(0, 10))) {
                    button.append(node('small', `${e.start.slice(0, 10).split('-').reverse().join('/')} → ${(e.allDay ? addDays(e.end, -1) : e.end.slice(0, 10)).split('-').reverse().join('/')}`));
                }
                if (e.extendedProps.local) button.append(node('small', e.extendedProps.local));
                if (e.extendedProps.convite_estado) {
                    const state = node('small', e.extendedProps.convite_estado, 'gac-workflow-summary');
                    if (e.extendedProps.convite_entidade_respondida) state.classList.add('is-complete');
                    button.append(state);
                    if (e.extendedProps.convite_decisao) button.append(node('small', 'Comandante: ' + decisionLabel(e.extendedProps.convite_decisao)));
                }
                if (e.extendedProps.cancelado) { button.classList.add('gac-day-cancelled'); button.append(node('small', 'CANCELADO', 'gac-cancelled-label')); }
                // participantes: a identificação de cada um por linha (cortada com reticências se não couber)
                [...(e.extendedProps.participantes || []).map(p => p.nome),
                 ...(e.extendedProps.participantes_externos || '').split('\n').map(x => x.trim()).filter(Boolean)]
                    .forEach(nome => { const linha = node('small', nome, 'gac-linha-pessoa'); linha.title = nome; button.append(linha); });
                if (e.extendedProps.tipo === 'prazo_resposta') button.classList.add('gac-day-deadline');
                if (e.extendedProps.tipo === 'prazo_resposta' || e.extendedProps.guia_marcha_pendente) button.querySelector('strong').prepend(warningIcon());
                button.onclick = () => openEvent(e.extendedProps.evento_origem || e); container.append(button);
            });
            paintSelectedDay();
        }
        function selectDay(day) { selectedDay = day.slice(0, 10); renderDay(); }
        function colorText(color) {
            const rgb = /^#?([0-9a-f]{6})$/i.exec(color || '')?.[1].match(/../g);
            if (!rgb) return '#ffffff';
            const [r, g, b] = rgb.map(hex => {
                const channel = parseInt(hex, 16) / 255;
                return channel <= .04045 ? channel / 12.92 : ((channel + .055) / 1.055) ** 2.4;
            });
            const luminance = .2126 * r + .7152 * g + .0722 * b;
            return luminance > .179 ? '#000000' : '#ffffff';
        }
        function warningIcon() {
            const icon = node('i', '', 'fa fa-exclamation-triangle gac-event-warning');
            icon.setAttribute('aria-hidden', 'true'); return icon;
        }
        const preview = node('aside', '', 'gac-event-preview');
        preview.id = 'gac-event-preview'; preview.hidden = true; preview.setAttribute('role', 'tooltip');
        document.body.append(preview);
        let previewAnchor = null, previewTimer;
        function hidePreview() {
            clearTimeout(previewTimer); preview.hidden = true;
            if (previewAnchor) previewAnchor.removeAttribute('aria-describedby');
            previewAnchor = null;
        }
        function deferHidePreview() { clearTimeout(previewTimer); previewTimer = setTimeout(hidePreview, 160); }
        preview.addEventListener('mouseenter', () => clearTimeout(previewTimer));
        preview.addEventListener('mouseleave', deferHidePreview);
        document.addEventListener('keydown', e => { if (e.key === 'Escape') hidePreview(); });
        window.addEventListener('resize', hidePreview);
        window.addEventListener('scroll', e => {
            if (preview.contains(e.target) || !previewAnchor) return;
            if (previewAnchor.matches(':hover, :focus')) positionPreview();
            else hidePreview();
        }, true);
        function positionPreview() {
            if (!previewAnchor) return;
            const anchor = previewAnchor.getBoundingClientRect(), box = preview.getBoundingClientRect();
            let left = anchor.right + 10;
            if (left + box.width > window.innerWidth - 12) left = anchor.left - box.width - 10;
            if (left < 12) left = Math.max(12, Math.min(anchor.left, window.innerWidth - box.width - 12));
            const top = Math.max(12, Math.min(anchor.top, window.innerHeight - box.height - 12));
            preview.style.left = left + 'px'; preview.style.top = top + 'px';
        }
        function showPreview(info) {
            hidePreview();
            const event = eventData(info.event), props = event.extendedProps;
            const deadline = info.event.extendedProps.tipo === 'prazo_resposta';
            preview.style.setProperty('--preview-color', info.event.borderColor || '#2eb395');
            preview.replaceChildren();
            const heading = node('header', '', 'gac-preview-heading');
            heading.append(node('span', deadline ? 'DATA LIMITE DE RESPOSTA' : (props.cancelado ? 'EVENTO CANCELADO' : (props.passado ? 'EVENTO TERMINADO' : 'AGENDA DO GABINETE')), 'gac-preview-eyebrow'), node('h3', event.title));
            heading.append(node('span', props.categoria_nome || 'Sem categoria', 'gac-preview-category'));
            preview.append(heading);
            const content = node('div', '', 'gac-preview-body'); preview.append(content);
            function row(icon, label, value, warning) {
                if (!value) return;
                const item = node('div', '', 'gac-preview-row' + (warning ? ' is-warning' : ''));
                const symbol = node('i', '', 'fa ' + icon); symbol.setAttribute('aria-hidden', 'true');
                const text = node('div'); text.append(node('small', label), node('span', value)); item.append(symbol, text); content.append(item);
            }
            const date = value => value ? value.slice(0, 10).split('-').reverse().join('/') : '';
            const endDay = event.allDay && event.end ? addDays(event.end, -1) : event.end;
            const start = date(event.start), end = date(endDay);
            const period = event.allDay ? start + (end && end !== start ? ' — ' + end : '') + ' · Dia inteiro' :
                start + ' · ' + event.start.slice(11, 16) + (event.end ? ' — ' + (end !== start ? end + ' · ' : '') + event.end.slice(11, 16) : '');
            if (deadline) row('fa-exclamation-triangle', 'Responder até', date(props.convite_limite_resposta || info.event.startStr), true);
            row('fa-calendar-alt', 'Quando', period);
            row('fa-map-marker-alt', 'Local', props.local);
            row('fa-building', 'Entidade que convida', props.convite_entidade);
            const participants = (props.participantes || []).map(p => p.nome);
            const external = (props.participantes_externos || '').split('\n').map(p => p.trim()).filter(Boolean);
            const allPeople = [...participants, ...external];
            if (allPeople.length) row('fa-users', `Participantes (${allPeople.length})`, allPeople.slice(0, 5).join('\n') + (allPeople.length > 5 ? `\n+ ${allPeople.length - 5} participante(s)` : ''));
            if (props.convite_estado) row('fa-tasks', 'Tratamento do convite', props.convite_estado);
            if (props.convite_via_rececao) {
                const channel = {email: 'E-mail', gesdoc: 'GesDoc', verbal: 'Verbal', outro: 'Outro'}[props.convite_via_rececao];
                row('fa-inbox', 'Receção do convite', channel + (props.convite_via_rececao === 'gesdoc' && props.convite_gesdoc ? ' · Entrada ' + props.convite_gesdoc : '') + (props.convite_via_rececao === 'outro' && props.convite_rececao_observacoes ? ' · ' + props.convite_rececao_observacoes : ''));
            }
            if (props.convite_entidade_respondida && props.convite_data_envio_resposta) row('fa-envelope', 'Resposta enviada em', date(props.convite_data_envio_resposta));
            if (props.convite_decisao) row('fa-user', 'Decisão do Comandante', decisionLabel(props.convite_decisao));
            if (!deadline && props.convite_limite_resposta && props.cerimonia_externa_comandante) row('fa-hourglass-end', 'Data limite de resposta', date(props.convite_limite_resposta));
            if (props.tem_guia_marcha) row(props.guia_marcha_pedida ? 'fa-check-circle' : 'fa-exclamation-triangle', 'Guia de Marcha',
                props.guia_marcha_pedida ? 'Pedida' + (props.guia_marcha_data_pedido ? ' em ' + date(props.guia_marcha_data_pedido) : '') + (props.guia_marcha_gesdoc ? ' · ' + props.guia_marcha_gesdoc : '') : 'Ainda não pedida', !props.guia_marcha_pedida);
            if (props.descricao) { const description = node('p', props.descricao, 'gac-preview-description'); content.append(description); }
            if (props.observacoes) row('fa-comment', 'Observações', props.observacoes);
            preview.append(node('footer', 'Clique no evento para consultar ou editar os detalhes.'));
            previewAnchor = info.el; previewAnchor.setAttribute('aria-describedby', preview.id); preview.hidden = false;
            positionPreview();
        }
        const holidayData = $id('gesrud-feriados-calendario');
        const holidays = holidayData ? JSON.parse(holidayData.textContent) : {};
        function nonWorkingDayClasses({date}) {
            const day = date.getUTCDay();
            const isoDate = date.toISOString().slice(0, 10);
            return day === 0 || day === 6 || Object.hasOwn(holidays, isoDate) ? ['gac-non-working-day'] : [];
        }

        const calendar = new FullCalendar.Calendar($id('gac-calendar'), {
            locale: 'pt', timeZone: 'Europe/Lisbon', initialDate: selectedDay, initialView: 'dayGridMonth', firstDay: 1,
            headerToolbar: {left: 'prev,next today', center: 'title', right: 'dayGridMonth,timeGridWeek,timeGridDay,listMonth'},
            buttonText: {today: 'Hoje', month: 'Mês', week: 'Semana', day: 'Dia', list: 'Agenda'},
            height: 'auto', dayMaxEvents: 3, fixedWeekCount: false, nowIndicator: true,
            selectable: true, selectMinDistance: 5, editable: true, eventResizableFromStart: true,
            eventDisplay: 'block', slotDuration: '00:30:00', scrollTime: '08:00:00',
            displayEventTime: false,
            dayCellClassNames: nonWorkingDayClasses,
            dayHeaderClassNames: nonWorkingDayClasses,
            eventContent: info => {
                const title = node('span', '', 'fc-event-title fc-sticky');
                if (info.event.extendedProps.tipo === 'prazo_resposta' || info.event.extendedProps.guia_marcha_pendente) title.append(warningIcon());
                title.append(document.createTextNode(info.event.title));
                return {domNodes: [title]};
            },
            eventTimeFormat: {hour: '2-digit', minute: '2-digit', hour12: false},
            slotLabelFormat: {hour: '2-digit', minute: '2-digit', hour12: false},
            noEventsContent: 'Sem eventos neste período.',
            loading: value => { $id('gac-calendar').setAttribute('aria-busy', String(value)); if (value) $id('gac-count').textContent = 'A carregar eventos…'; },
            events: async function (info, success, failure) {
                // Sem plugin de fusos, o FullCalendar representa a hora de Lisboa
                // por UTC-coercion. O servidor interpreta estas horas locais.
                const params = new URLSearchParams({start: info.startStr.slice(0, 19), end: info.endStr.slice(0, 19), q: $id('gac-search').value});
                try {
                    events = await api(urls.events + '?' + params);
                    const shown = events.filter(visible).map(e => ({...e, textColor: e.textColor || colorText(e.backgroundColor)}));
                    const total = shown.filter(e => e.extendedProps.tipo !== 'prazo_resposta').length;
                    const deadlines = shown.length - total;
                    success(shown); $id('gac-count').textContent = `${total} evento${total === 1 ? '' : 's'}${deadlines ? ` · ${deadlines} prazo(s)` : ''} no período`;
                    if (!(selectedDay >= info.startStr.slice(0, 10) && selectedDay < info.endStr.slice(0, 10))) selectedDay = info.view ? info.view.currentStart.toISOString().slice(0, 10) : info.startStr.slice(0, 10);
                    renderDay();
                } catch (error) { events = []; failure(error); renderDay(); $id('gac-count').textContent = 'Carregamento falhou'; notice(error.message, true); }
            },
            datesSet: info => {
                const start = info.view.currentStart.toISOString().slice(0, 10), end = info.view.currentEnd.toISOString().slice(0, 10);
                if (selectedDay < start || selectedDay >= end) selectedDay = start;
                renderDay();
            },
            dateClick: info => { selectDay(info.dateStr); if (!info.allDay) openEvent(null, info.dateStr, null, false); },
            select: info => { selectDay(info.startStr); openEvent(null, info.startStr, info.endStr, info.allDay); calendar.unselect(); },
            eventClick: info => { selectDay(info.event.startStr); openEvent(eventData(info.event)); },
            eventDrop: saveMove, eventResize: saveMove,
            eventMouseEnter: showPreview,
            eventMouseLeave: deferHidePreview,
            eventDragStart: hidePreview, eventResizeStart: hidePreview,
            eventWillUnmount: info => { if (previewAnchor === info.el) hidePreview(); },
            eventDidMount: info => {
                info.el.removeAttribute('title');
                info.el.classList.add('gac-calendar-event');
                const categoryColor = info.event.backgroundColor || info.event.borderColor || '#64748b';
                info.el.style.setProperty('--gac-category-color', categoryColor);
                info.el.style.setProperty('--gac-category-ink', colorText(categoryColor));
                if (info.event.extendedProps.tipo === 'prazo_resposta') info.el.style.setProperty('--deadline-color', info.event.borderColor);
                info.el.tabIndex = 0; info.el.setAttribute('role', 'button');
                info.el.setAttribute('aria-label', 'Editar evento: ' + info.event.title);
                info.el.addEventListener('focus', () => showPreview(info));
                info.el.addEventListener('blur', deferHidePreview);
                info.el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openEvent(eventData(info.event)); } });
            }
        });
        function eventData(event) {
            if (event.extendedProps.evento_origem) return event.extendedProps.evento_origem;
            return {id: event.id, title: event.title, start: event.startStr, end: event.endStr, allDay: event.allDay, extendedProps: event.extendedProps};
        }
        async function saveMove(info) {
            if (busy) { info.revert(); return; }
            busy = true; calendar.setOption('editable', false);
            const e = eventData(info.event), data = new FormData();
            data.set('acao', 'reagendar');
            Object.entries({titulo: e.title, inicio: e.start.slice(0, 19), fim: e.end.slice(0, 19), dia_inteiro: e.allDay ? 'on' : '', categoria: e.extendedProps.categoria || '', descricao: e.extendedProps.descricao || '', local: e.extendedProps.local || ''}).forEach(([k, v]) => data.set(k, v));
            try { await api(urls.events + e.id + '/', data); notice('Evento reagendado.'); await refreshCalendarAndAlerts(); }
            catch (error) { info.revert(); notice(error.message, true); }
            finally { busy = false; calendar.setOption('editable', true); }
        }
        // Data/hora de início e de fim: um só campo cada (calendário da aplicação); em dia inteiro só a data
        // cada extremo tem um campo com hora e outro só com data (dia inteiro); mostra-se um de cada vez
        const camposData = {inicio: [$id('gac-start'), $id('gac-start-dia')], fim: [$id('gac-end'), $id('gac-end-dia')]};
        const campoAtivo = (qual, allDay) => camposData[qual][allDay ? 1 : 0];
        const campoInicio = {addEventListener: (t, f) => camposData.inicio.forEach(c => c.addEventListener(t, f))};
        function lerCampo(campo) {
            const fp = campo._flatpickr;
            if (fp) { const d = fp.selectedDates[0]; return d ? {data: fp.formatDate(d, 'Y-m-d'), hora: fp.formatDate(d, 'H:i')} : null; }
            return campo.value ? {data: campo.value.slice(0, 10), hora: campo.value.slice(11, 16) || ''} : null;
        }
        function lerData(qual) { return lerCampo(campoAtivo(qual, $id('gac-all-day').checked)); }
        function escreverData(qual, data, hora, allDay) {
            const campo = campoAtivo(qual, allDay);
            if (!data) { if (campo._flatpickr) campo._flatpickr.clear(false); else campo.value = ''; return; }
            if (hora) camposData[qual][0].dataset.gacHora = hora;
            const valor = allDay ? data : data + 'T' + (hora || camposData[qual][0].dataset.gacHora || '09:00');
            if (campo._flatpickr) campo._flatpickr.setDate(valor, false);
            else campo.value = valor;
        }
        function configurarCampos(allDay) {
            ['inicio', 'fim'].forEach(qual => {
                const [comHora, dia] = camposData[qual];
                const anterior = lerCampo(allDay ? comHora : dia);
                if (!allDay && anterior && !anterior.hora) anterior.hora = comHora.dataset.gacHora || '';
                if (allDay && anterior?.hora) comHora.dataset.gacHora = anterior.hora;
                comHora.hidden = allDay; comHora.required = !allDay;
                dia.hidden = !allDay; dia.required = allDay;
                if (anterior) escreverData(qual, anterior.data, allDay ? '' : anterior.hora, allDay);
            });
        }
        function toggleAllDay() {
            const allDay = $id('gac-all-day').checked;
            configurarCampos(allDay);
            $id('gac-start-label').textContent = allDay ? 'Data de início *' : 'Data/hora de início *';
            $id('gac-end-label').textContent = allDay ? 'Data de fim *' : 'Data/hora de fim *';
            $id('gac-date-help').textContent = allDay ? 'O evento inclui a data de fim escolhida.' : 'Horas de Portugal continental. O fim deve ser posterior ao início.';
        }
        function openEvent(event, start, end, allDay) {
            if (busy) return;
            hidePreview();
            form.reset(); errors('gac-event-errors', '');
            saveStatus('');
            form.querySelectorAll('.is-invalid').forEach(field => { field.classList.remove('is-invalid'); field.removeAttribute('aria-invalid'); });
            $id('gac-reply-preview').classList.add('d-none'); $id('gac-copy-reply-status').textContent = '';
            const e = event || {start: start || selectedDay, end, allDay: allDay === true && Boolean(end), extendedProps: {}};
            form.elements.id.value = e.id || ''; form.elements.titulo.value = e.title || '';
            form.elements.local.value = e.extendedProps.local || ''; form.elements.descricao.value = e.extendedProps.descricao || '';
            form.elements.categoria.value = e.extendedProps.categoria || ''; $id('gac-all-day').checked = e.allDay;
            eventPeople = e.extendedProps.participantes || [];
            selectedPeople = new Set(eventPeople.map(p => String(p.id)));
            $id('gac-people-search').value = ''; renderPeople();
            ['participantes_externos', 'observacoes', 'guia_marcha_data_pedido', 'guia_marcha_gesdoc'].forEach(name => { form.elements[name].value = e.extendedProps[name] || ''; });
            ['tem_guia_marcha', 'guia_marcha_pedida'].forEach(name => { form.elements[name].checked = Boolean(e.extendedProps[name]); });
            ['convite_entidade', 'convite_gesdoc', 'convite_decisao', 'convite_limite_resposta', 'convite_data_envio_resposta', 'convite_via_rececao', 'convite_rececao_observacoes'].forEach(name => { form.elements[name].value = e.extendedProps[name] || ''; });
            invitationStages.forEach(name => {
                form.elements[name].checked = Boolean(e.extendedProps[name]);
                form.elements[name].dataset.savedAt = e.extendedProps[name + '_em'] || '';
            });
            toggleInvitation();
            toggleGuide();
            isCancelled = Boolean(e.extendedProps.cancelado);
            $id('gac-cancelled-status').classList.toggle('d-none', !isCancelled);
            $id('gac-cancel-event').textContent = isCancelled ? 'Reativar evento' : 'Cancelar evento';
            const inicioData = e.start.slice(0, 10), inicioHora = e.start.slice(11, 16) || '09:00';
            let fimData = e.end ? (e.allDay ? addDays(e.end, -1) : e.end.slice(0, 10)) : inicioData;
            let fimHora = e.end && !e.allDay ? e.end.slice(11, 16) : '';
            if (!e.allDay && !fimHora) {
                const d = new Date(inicioData + 'T' + inicioHora + ':00Z'); d.setUTCHours(d.getUTCHours() + 1);
                fimData = d.toISOString().slice(0, 10); fimHora = d.toISOString().slice(11, 16);
            }
            // o reset do formulário repõe os calendários num setTimeout: os valores aplicam-se a seguir
            const outrasDatas = [...form.querySelectorAll('input[data-gesru-calendario-nativo]')]
                .filter(c => !camposData.inicio.includes(c) && !camposData.fim.includes(c)).map(c => [c, c.value]);
            setTimeout(() => {
                toggleAllDay();
                escreverData('inicio', inicioData, inicioHora, e.allDay);
                escreverData('fim', fimData, fimHora, e.allDay);
                outrasDatas.forEach(([c, v]) => {
                    if (!c._flatpickr) { c.value = v; return; }
                    if (v) c._flatpickr.setDate(v, false); else c._flatpickr.clear(false);
                });
            }, 0);
            $id('gac-event-heading').textContent = e.id ? 'Editar evento' : 'Novo evento';
            $id('gac-cancel-event').classList.toggle('d-none', !e.id); toggleAllDay();
            $id('gac-delete-event').classList.toggle('d-none', !e.id);
            bootstrap.Modal.getOrCreateInstance($id('gac-event-modal')).show();
        }
        window.jQuery('#gac-event-modal').on('shown.bs.modal', () => $id('gac-title').focus());
        $id('gac-all-day').onchange = toggleAllDay;
        function toggleGuide() {
            const hasGuide = $id('gac-has-guide').checked;
            $id('gac-guide-fields').classList.toggle('d-none', !hasGuide);
            $id('gac-guide-date').required = hasGuide && $id('gac-guide-requested').checked;
            $id('gac-guide-fields').querySelectorAll('input').forEach(input => { input.disabled = !hasGuide; });
        }
        $id('gac-has-guide').onchange = toggleGuide;
        $id('gac-guide-requested').onchange = toggleGuide;
        function toggleInvitation() {
            const active = Boolean(categories.find(c => String(c.id) === form.elements.categoria.value)?.cerimonia_externa_comandante);
            const section = $id('gac-invitation-fields');
            section.classList.toggle('d-none', !active);
            section.querySelectorAll('input, select').forEach(input => { input.disabled = !active; });
            const channel = form.elements.convite_via_rececao.value;
            const gesdoc = active && channel === 'gesdoc', other = active && channel === 'outro';
            $id('gac-intake-extra').classList.toggle('d-none', !gesdoc && !other);
            $id('gac-intake-gesdoc').classList.toggle('d-none', !gesdoc);
            $id('gac-intake-other').classList.toggle('d-none', !other);
            form.elements.convite_gesdoc.disabled = !gesdoc;
            form.elements.convite_rececao_observacoes.disabled = !other;
            let previousComplete = true, count = 0;
            invitationStages.forEach(name => {
                const input = form.elements[name];
                input.disabled = !active || !previousComplete;
                const complete = input.checked;
                input.closest('li').classList.toggle('is-complete', complete);
                const date = section.querySelector(`[data-invitation-date="${name}"]`);
                date.textContent = complete ? (input.dataset.savedAt ? new Date(input.dataset.savedAt).toLocaleString('pt-PT', {timeZone: 'Europe/Lisbon', dateStyle: 'short', timeStyle: 'short'}) : 'Data e hora registadas ao guardar') : 'Por concluir';
                if (complete) count++;
                previousComplete = previousComplete && complete;
                if (name === 'convite_resposta_recebida') previousComplete = previousComplete && Boolean(form.elements.convite_decisao.value);
            });
            const answered = form.elements.convite_resposta_recebida.checked;
            form.elements.convite_decisao.disabled = !active || !answered;
            form.elements.convite_decisao.required = active && answered;
            const replied = active && form.elements.convite_entidade_respondida.checked;
            $id('gac-reply-date-fields').classList.toggle('d-none', !replied);
            form.elements.convite_data_envio_resposta.disabled = !replied;
            form.elements.convite_data_envio_resposta.required = replied;
            $id('gac-copy-reply').disabled = !active || !answered || !form.elements.convite_decisao.value;
            const next = $id('gac-invitation-next');
            next.textContent = count === 4 ? 'Tratamento do convite concluído' : 'Próxima etapa: ' + invitationNext[count];
            next.classList.toggle('is-complete', count === 4);
            $id('gac-invitation-progress').textContent = `${count} / 4 etapas`;
        }
        form.elements.categoria.addEventListener('change', toggleInvitation);
        form.elements.convite_via_rececao.addEventListener('change', toggleInvitation);
        form.elements.convite_decisao.addEventListener('change', () => {
            if (!form.elements.convite_decisao.value) form.elements.convite_entidade_respondida.checked = false;
            toggleInvitation();
        });
        invitationStages.forEach((name, index) => {
            form.elements[name].onchange = () => {
                if (name === 'convite_entidade_respondida' && form.elements[name].checked && !form.elements.convite_data_envio_resposta.value) {
                    form.elements.convite_data_envio_resposta.value = `${part('year')}-${part('month')}-${part('day')}`;
                }
                if (!form.elements[name].checked) {
                    invitationStages.slice(index + 1).forEach(next => { form.elements[next].checked = false; });
                    if (index <= 2) form.elements.convite_decisao.value = '';
                }
                toggleInvitation();
            };
        });
        function renderPeople() {
            const query = $id('gac-people-search').value.trim().toLocaleLowerCase('pt-PT');
            const options = $id('gac-people-options'); options.replaceChildren();
            const all = [...people, ...eventPeople.filter(p => !people.some(active => active.id === p.id))];
            all.filter(p => selectedPeople.has(String(p.id)) || p.nome.toLocaleLowerCase('pt-PT').includes(query)).forEach(p => {
                const label = node('label', '', 'gac-person-option'), check = node('input');
                check.type = 'checkbox'; check.name = 'participantes'; check.value = p.id; check.checked = selectedPeople.has(String(p.id));
                check.onchange = () => { check.checked ? selectedPeople.add(String(p.id)) : selectedPeople.delete(String(p.id)); renderPeople(); };
                label.append(check, node('span', p.nome)); options.append(label);
            });
            if (!options.childElementCount) options.append(node('p', 'Não foram encontradas pessoas ativas.', 'gac-muted p-2'));
            // identificação de cada pessoa selecionada, uma por linha (pela ordem da lista)
            const selecionadas = all.filter(p => selectedPeople.has(String(p.id)));
            $id('gac-people-count').replaceChildren(...selecionadas.map(p => node('span', p.nome, 'gac-linha-pessoa')));
        }
        $id('gac-people-search').oninput = renderPeople;
        // o fim acompanha o início quando ficaria antes dele (1 hora depois; em dia inteiro, o mesmo dia)
        campoInicio.addEventListener('change', () => {
            const a = lerData('inicio'), b = lerData('fim'), allDay = $id('gac-all-day').checked;
            if (!a) return;
            if (allDay) { if (!b || b.data < a.data) escreverData('fim', a.data, '', true); return; }
            if (!b || b.data + 'T' + b.hora <= a.data + 'T' + a.hora) {
                const d = new Date(a.data + 'T' + a.hora + ':00Z'); d.setUTCHours(d.getUTCHours() + 1);
                escreverData('fim', d.toISOString().slice(0, 10), d.toISOString().slice(11, 16), false);
            }
        });
        function eventPayload() {
            const data = new FormData(form), allDay = $id('gac-all-day').checked;
            const a = lerData('inicio'), b = lerData('fim');
            data.set('inicio', a ? a.data + 'T' + (allDay ? '00:00' : a.hora) + ':00' : '');
            data.set('fim', b ? (allDay ? addDays(b.data, 1) : b.data) + 'T' + (allDay ? '00:00' : b.hora) + ':00' : '');
            return data;
        }
        form.addEventListener('input', () => { $id('gac-reply-preview').classList.add('d-none'); $id('gac-copy-reply-status').textContent = ''; });
        form.addEventListener('input', e => {
            if (e.target.validity && e.target.validity.valid) { e.target.classList.remove('is-invalid'); e.target.removeAttribute('aria-invalid'); }
        });
        $id('gac-copy-reply').onclick = async function () {
            if (busy) return;
            const button = this, status = $id('gac-copy-reply-status'); button.disabled = true;
            status.textContent = 'A preparar resposta…';
            try {
                const data = eventPayload(); data.set('acao', 'resposta_modelo');
                const result = await api(urls.events, data);
                const text = $id('gac-reply-text'); text.value = result.texto;
                $id('gac-reply-preview').classList.remove('d-none');
                let copied = false;
                try { if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(result.texto); copied = true; } } catch (_) { /* fallback para browsers sem permissão */ }
                if (!copied) { text.focus(); text.select(); copied = document.execCommand('copy'); }
                status.textContent = copied ? 'Texto copiado. Pode colá-lo no email.' : 'Selecione o texto abaixo e copie-o com Ctrl+C.';
            } catch (error) { status.textContent = error.message; }
            finally { toggleInvitation(); }
        };
        form.onsubmit = async function (e) {
            e.preventDefault(); if (busy) return;
            if (!form.checkValidity()) {
                const field = form.querySelector(':invalid');
                const label = field && field.id ? form.querySelector(`label[for="${field.id}"]`) : null;
                const name = label ? label.textContent.replace('*', '').trim() : 'os campos obrigatórios';
                showSaveError('Não foi possível guardar. Verifique: ' + name + '.', field);
                return;
            }
            const data = eventPayload();
            busy = true; $id('gac-save-event').disabled = true; $id('gac-save-event').textContent = 'A guardar…';
            errors('gac-event-errors', ''); saveStatus('');
            try { await api(data.get('id') ? urls.events + data.get('id') + '/' : urls.events, data); bootstrap.Modal.getOrCreateInstance($id('gac-event-modal')).hide(); notice('Evento guardado.'); await refreshCalendarAndAlerts(); }
            catch (error) { showSaveError(error.message); }
            finally { busy = false; $id('gac-save-event').disabled = false; $id('gac-save-event').innerHTML = '<i class="ti ti-device-floppy me-1" aria-hidden="true"></i>Gravar evento'; }
        };
        $id('gac-cancel-event').onclick = async function () {
            if (busy || !window.confirm(isCancelled ? 'Reativar este evento?' : 'Cancelar este evento? Todos os detalhes e participantes serão mantidos. Alterações por guardar não serão aplicadas.')) return;
            busy = true; const data = new FormData(); data.set('acao', isCancelled ? 'reativar' : 'cancelar');
            try { await api(urls.events + form.elements.id.value + '/', data); bootstrap.Modal.getOrCreateInstance($id('gac-event-modal')).hide(); notice(isCancelled ? 'Evento reativado.' : 'Evento cancelado. O registo foi mantido.'); await refreshCalendarAndAlerts(); }
            catch (error) { errors('gac-event-errors', error.message); } finally { busy = false; }
        };
        $id('gac-delete-event').onclick = async function () {
            if (busy || !window.confirm('Apagar definitivamente este evento, os seus detalhes e a indicação de prazo? Esta ação não pode ser anulada.')) return;
            busy = true; const data = new FormData(); data.set('acao', 'apagar');
            try { await api(urls.events + form.elements.id.value + '/', data); bootstrap.Modal.getOrCreateInstance($id('gac-event-modal')).hide(); notice('Evento apagado.'); await refreshCalendarAndAlerts(); }
            catch (error) { errors('gac-event-errors', error.message); } finally { busy = false; }
        };
        function renderCategories() {
            const filters = $id('gac-category-filters'); filters.replaceChildren();
            [...categories, {id: 'none', nome: 'Sem categoria', cor: '#64748b'}].forEach(c => {
                const label = node('label', '', 'gac-category-filter'), check = node('input'); check.type = 'checkbox'; check.checked = !hidden.has(String(c.id));
                const dot = node('span', '', 'gac-dot'); dot.style.backgroundColor = c.cor;
                check.onchange = () => { check.checked ? hidden.delete(String(c.id)) : hidden.add(String(c.id)); calendar.refetchEvents(); };
                label.append(check, dot, node('span', c.nome)); filters.append(label);
            });
            const current = form.elements.categoria.value;
            form.elements.categoria.replaceChildren(new Option('Sem categoria', ''));
            categories.forEach(c => form.elements.categoria.add(new Option(c.nome, c.id)));
            form.elements.categoria.value = current;
            toggleInvitation();
            const list = $id('gac-category-list'); list.replaceChildren();
            categories.forEach(c => {
                const row = node('div', '', 'gac-category-row'), dot = node('span', '', 'gac-dot'); dot.style.backgroundColor = c.cor;
                const edit = node('button', '', 'gac-icon-button'); edit.type = 'button'; edit.title = 'Editar ' + c.nome; edit.setAttribute('aria-label', edit.title); edit.append(node('i', '', 'fa fa-pencil'));
                edit.onclick = () => { categoryForm.elements.id.value = c.id; categoryForm.elements.nome.value = c.nome; categoryForm.elements.cor.value = c.cor; categoryForm.elements.cerimonia_externa_comandante.checked = Boolean(c.cerimonia_externa_comandante); setCommander(c.comandante); errors('gac-category-errors', ''); categoryForm.elements.nome.focus(); };
                const remove = node('button', '', 'gac-icon-button'); remove.type = 'button'; remove.title = 'Eliminar ' + c.nome; remove.setAttribute('aria-label', remove.title); remove.append(node('i', '', 'fa fa-trash'));
                remove.onclick = async () => {
                    if (busy || !window.confirm('Eliminar esta categoria? Os eventos mantêm-se, sem categoria.')) return;
                    busy = true; const data = new FormData(); data.set('id', c.id); data.set('acao', 'apagar');
                    try { await api(urls.categories, data); categoryForm.reset(); setCommander(null); await loadCategories(); await refreshCalendarAndAlerts(); }
                    catch (error) { errors('gac-category-errors', error.message); } finally { busy = false; }
                };
                row.append(dot, node('span', c.nome), edit, remove); list.append(row);
                if (c.cerimonia_externa_comandante) row.querySelector('span:nth-child(2)').append(node('small', 'Cerimónia Externa Comandante', 'gac-category-kind'));
            });
            if (!categories.length) list.append(node('p', 'Ainda não existem categorias. Crie a primeira abaixo.', 'gac-muted'));
        }
        async function loadCategories() { categories = await api(urls.categories); renderCategories(); }
        let commander = null;
        function setCommander(person) {
            commander = person || null; categoryForm.elements.comandante.value = person ? person.id : '';
            $id('gac-commander-selected').textContent = person ? person.nome : 'Sem Comandante associado.';
            $id('gac-commander-picker').classList.add('d-none'); $id('gac-choose-commander').setAttribute('aria-expanded', 'false');
            $id('gac-commander-search').value = ''; renderCommanderOptions();
        }
        function renderCommanderOptions() {
            const query = $id('gac-commander-search').value.trim().toLocaleLowerCase('pt-PT');
            const box = $id('gac-commander-options'); box.replaceChildren();
            const list = [...people];
            if (commander && !list.some(p => p.id === commander.id)) list.unshift(commander);
            list.filter(p => p.nome.toLocaleLowerCase('pt-PT').includes(query)).forEach(p => {
                const button = node('button', p.nome, 'gac-commander-option'); button.type = 'button';
                button.onclick = () => setCommander(p); box.append(button);
            });
            if (!box.childElementCount) box.append(node('p', 'Sem pessoas encontradas.', 'gac-muted p-2'));
        }
        $id('gac-choose-commander').onclick = () => {
            const open = $id('gac-commander-picker').classList.toggle('d-none') === false;
            $id('gac-choose-commander').setAttribute('aria-expanded', String(open));
            if (open) { renderCommanderOptions(); $id('gac-commander-search').focus(); }
        };
        $id('gac-commander-search').oninput = renderCommanderOptions;
        $id('gac-clear-commander').onclick = () => setCommander(null);
        function manageCategories() { categoryForm.reset(); setCommander(null); errors('gac-category-errors', ''); bootstrap.Modal.getOrCreateInstance($id('gac-category-modal')).show(); }
        $id('gac-category-reset').onclick = () => { categoryForm.reset(); setCommander(null); errors('gac-category-errors', ''); };
        categoryForm.onsubmit = async function (e) {
            e.preventDefault(); if (busy) return;
            busy = true; const button = categoryForm.querySelector('[type="submit"]'); button.disabled = true;
            try { await api(urls.categories, new FormData(categoryForm)); categoryForm.reset(); setCommander(null); errors('gac-category-errors', ''); await loadCategories(); await refreshCalendarAndAlerts(); }
            catch (error) { errors('gac-category-errors', error.message); } finally { busy = false; button.disabled = false; }
        };
        $id('gac-new').onclick = () => openEvent(null, selectedDay);
        $id('gac-new-day').onclick = () => openEvent(null, selectedDay);
        $id('gac-manage-categories').onclick = manageCategories; $id('gac-add-category').onclick = manageCategories;
        $id('gac-jump').onchange = function () { if (this.value) { selectDay(this.value); calendar.gotoDate(this.value); } };
        $id('gac-search').oninput = () => { clearTimeout(searchTimer); searchTimer = setTimeout(() => calendar.refetchEvents(), 300); };
        loadCategories().then(() => { if (initialEvent) openEvent(initialEvent); }).catch(error => notice(error.message, true)); calendar.render(); renderDay();
        // Atualizar a passagem do tempo sem interromper a edição de eventos.
        function refreshWhenIdle() {
            if (!document.hidden && !busy && !$id('gac-event-modal').classList.contains('show') && !$id('gac-category-modal').classList.contains('show')) refreshCalendarAndAlerts();
        }
        setInterval(refreshWhenIdle, 60000);
        document.addEventListener('visibilitychange', refreshWhenIdle);
    });
}());
