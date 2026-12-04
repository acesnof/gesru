async function carregarMeteorologiaPorto() {
    const lista = document.getElementById('porto-weather-days');
    const estado = document.getElementById('porto-weather-status');
    if (!lista || !estado) return;
    const compacto = lista.hasAttribute('data-compacto');
    const diasSemana = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'];
    const dataFormat = new Intl.DateTimeFormat('pt-PT', {
        weekday: 'short', day: 'numeric', month: 'numeric', timeZone: 'UTC',
    });
    const simbolos = {
        sun: '☀️', 'cloud-sun': '🌤️', cloud: '☁️', mist: '🌫️',
        'cloud-storm': '⛈️', 'cloud-snow': '🌨️', 'cloud-rain': '🌧️',
    };

    const url = new URL('https://api.open-meteo.com/v1/forecast');
    url.search = new URLSearchParams({
        latitude: '41.16',
        longitude: '-8.63',
        timezone: 'Europe/Lisbon',
        forecast_days: '7',
        daily: 'weather_code,temperature_2m_min,temperature_2m_max',
    });
    const prazo = new AbortController();
    const temporizador = setTimeout(() => prazo.abort(), 8000);

    try {
        const resposta = await fetch(url, {signal: prazo.signal, credentials: 'omit', referrerPolicy: 'no-referrer'});
        if (!resposta.ok) throw new Error('Previsão indisponível');
        const {daily: dados} = await resposta.json();
        const dias = dados.time.slice(0, 7).map((dia, indice) => {
            const codigo = dados.weather_code[indice];
            const minima = dados.temperature_2m_min[indice];
            const maxima = dados.temperature_2m_max[indice];
            if (![codigo, minima, maxima].every(Number.isFinite)) {
                throw new Error('Dados incompletos');
            }

            let icone = 'cloud';
            let descricao = 'Nublado';
            if (codigo === 0) [icone, descricao] = ['sun', 'Céu limpo'];
            else if (codigo < 3) [icone, descricao] = ['cloud-sun', 'Parcialmente nublado'];
            else if ([45, 48].includes(codigo)) [icone, descricao] = ['mist', 'Nevoeiro'];
            else if (codigo >= 95) [icone, descricao] = ['cloud-storm', 'Trovoada'];
            else if ([71, 73, 75, 77, 85, 86].includes(codigo)) [icone, descricao] = ['cloud-snow', 'Neve'];
            else if (codigo >= 51) [icone, descricao] = ['cloud-rain', 'Chuva'];

            const item = document.createElement('li');
            const data = document.createElement('time');
            data.dateTime = dia;
            const diaCivil = new Date(dia);
            data.textContent = compacto ? diasSemana[diaCivil.getUTCDay()] : dataFormat.format(diaCivil);
            const simbolo = document.createElement('span');
            simbolo.className = 'porto-weather-icon';
            simbolo.setAttribute('aria-hidden', 'true');
            simbolo.textContent = simbolos[icone];
            const temperatura = document.createElement('span');
            temperatura.className = 'porto-weather-range';
            temperatura.textContent = Math.round(minima) + '° – ' + Math.round(maxima) + '°C';
            item.append(data, simbolo);
            if (compacto) {
                item.title = descricao;
            } else {
                const condicao = document.createElement('span');
                condicao.textContent = descricao;
                item.append(condicao);
            }
            item.append(temperatura);
            return item;
        });
        if (dias.length !== 7) throw new Error('Previsão incompleta');
        lista.replaceChildren(...dias);
        lista.hidden = false;
        estado.hidden = true;
    } catch {
        estado.textContent = 'Previsão indisponível de momento.';
    } finally {
        clearTimeout(temporizador);
    }
}

carregarMeteorologiaPorto();
