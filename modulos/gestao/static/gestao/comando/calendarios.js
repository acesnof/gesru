function iniciarCalendarioComando(campos, opcoes) {
    for (const campo of campos) {
        if (campo._flatpickr || !window.flatpickr) continue;
        const modal = campo.closest('.modal');
        const inicial = campo.value;
        flatpickr(campo, {
            allowInput: !campo.readOnly,
            clickOpens: !campo.readOnly,
            dateFormat: opcoes.formato,
            enableTime: opcoes.formato.includes('H'),
            noCalendar: opcoes.semData === true,
            time_24hr: true,
            minuteIncrement: opcoes.passo,
            appendTo: modal || undefined,
            onChange(datas) {
                if (datas[0]) opcoes.aoSelecionar?.(datas[0]);
            },
        });
        if (inicial && !campo._flatpickr.selectedDates.length) campo.value = inicial;
    }
}
