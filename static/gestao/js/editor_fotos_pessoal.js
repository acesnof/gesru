const editorFotosPessoal = (() => {
    const editores = new WeakMap();

    function criarEditor(painel, guardar) {
        const form = painel.closest('form');
        const canvas = painel.querySelector('[data-foto-canvas]');
        const mini = painel.querySelector('[data-foto-mini]');
        const recorte = document.createElement('canvas');
        recorte.width = recorte.height = canvas.width;
        const ficheiro = painel.querySelector('[data-foto-ficheiro]');
        const zoom = painel.querySelector('[data-foto-zoom]');
        const valorZoom = painel.querySelector('[data-foto-zoom-valor]');
        const repor = painel.querySelector('[data-foto-repor]');
        const espelhar = painel.querySelector('[data-foto-espelhar]');
        const fundo = painel.querySelector('[data-foto-remover-fundo]');
        const rotuloFundo = fundo.querySelector('span');
        const remover = painel.querySelector('[data-foto-remover]');
        const etiqueta = painel.querySelector('[data-foto-estado]');
        const erro = painel.querySelector('[data-foto-erro]');
        const campo = painel.dataset.campo;
        const original = painel.dataset.fotoUrl;
        let imagem;
        let imagemSemFundo;
        let margemInferior = 0;
        let fundoBranco = false;
        let processamento;
        let aCarregar = false;
        let alterada = false;
        let espelhada = false;
        let deslocamentoX = 0;
        let deslocamentoY = 0;
        let arrasto;
        let carregamento;
        let versao = 0;

        function desenharFoto(destino, preencher) {
            const contexto = destino.getContext('2d');
            const lado = destino.width;
            contexto.clearRect(0, 0, lado, lado);
            if (!imagem || remover?.checked) return;
            const imagemAtiva = fundoBranco ? imagemSemFundo : imagem;
            const alturaUtil = imagem.naturalHeight * (1 - margemInferior);
            const escalaEditor = lado / Math.max(imagem.naturalWidth, alturaUtil) * Number(zoom.value) / 100;
            const escala = preencher ? Math.max(escalaEditor, lado / Math.min(imagem.naturalWidth, alturaUtil)) : escalaEditor;
            const largura = imagem.naturalWidth * escala;
            const altura = alturaUtil * escala;
            const xLivre = (lado - largura) / 2 + deslocamentoX * escala / escalaEditor;
            const yLivre = (lado - altura) / 2 + deslocamentoY * escala / escalaEditor;
            const x = preencher ? Math.max(lado - largura, Math.min(0, xLivre)) : xLivre;
            const y = preencher ? Math.max(lado - altura, Math.min(0, yLivre)) : yLivre;
            contexto.fillStyle = '#fff';
            contexto.fillRect(0, 0, lado, lado);
            contexto.save();
            contexto.translate(espelhada ? x + largura : x, y);
            if (espelhada) contexto.scale(-1, 1);
            contexto.drawImage(imagemAtiva, 0, 0,
                imagemAtiva.naturalWidth, imagemAtiva.naturalHeight * (1 - margemInferior),
                0, 0, largura, altura);
            contexto.restore();
        }

        function margemBrancaInferior(foto) {
            const amostra = document.createElement('canvas');
            const lado = 160;
            amostra.width = amostra.height = lado;
            const contexto = amostra.getContext('2d', {willReadFrequently: true});
            contexto.drawImage(foto, 0, 0, lado, lado);
            const pixels = contexto.getImageData(0, 0, lado, lado).data;
            function contarPontos(y, limite) {
                let pontos = 0;
                for (let x = 0; x < lado; x++) {
                    const i = (y * lado + x) * 4;
                    if (pixels[i + 3] > 240 && Math.min(pixels[i], pixels[i + 1], pixels[i + 2]) < limite) pontos++;
                }
                return pontos;
            }
            let linhas = 0;
            while (linhas < 24 && contarPontos(lado - 1 - linhas, 249) <= 2) linhas++;
            const transicao = lado - 1 - linhas;
            return linhas >= 2 && linhas < 24 && contarPontos(transicao - 1, 225) >= lado * 0.15 ? linhas / lado : 0;
        }

        function desenhar() {
            desenharFoto(canvas, false);
            desenharFoto(recorte, true);
            const contextoMini = mini.getContext('2d');
            contextoMini.clearRect(0, 0, mini.width, mini.height);
            contextoMini.drawImage(recorte, 0, 0, mini.width, mini.height);
            valorZoom.value = `${zoom.value}%`;
            zoom.disabled = repor.disabled = espelhar.disabled = !imagem || Boolean(remover?.checked);
            fundo.disabled = !imagem || Boolean(remover?.checked) || aCarregar || Boolean(processamento);
            rotuloFundo.textContent = processamento ? 'A remover fundo…' : fundoBranco ? 'Repor fundo original' : 'Remover fundo';
            espelhar.setAttribute('aria-pressed', String(espelhada));
            espelhar.classList.toggle('active', espelhada);
        }

        function posicionarNoCentro() {
            deslocamentoX = deslocamentoY = 0;
            espelhada = false;
            zoom.value = 100;
            desenhar();
        }

        async function carregar(origem, novoFicheiro) {
            const pedido = ++versao;
            const src = novoFicheiro ? URL.createObjectURL(origem) : origem;
            const nova = new Image();
            etiqueta.textContent = 'A carregar…';
            erro.textContent = '';
            aCarregar = true;
            desenhar();
            try {
                nova.src = src;
                await nova.decode();
                if (pedido !== versao) return;
                imagem = nova;
                margemInferior = margemBrancaInferior(nova);
                imagemSemFundo = null;
                fundoBranco = false;
                alterada = novoFicheiro;
                if (remover) remover.checked = false;
                etiqueta.textContent = novoFicheiro ? 'Nova foto' : 'Foto guardada';
                posicionarNoCentro();
            } catch {
                if (pedido !== versao) return;
                etiqueta.textContent = imagem ? 'Foto disponível' : 'Sem pré-visualização';
                erro.textContent = novoFicheiro ? 'Não foi possível abrir o ficheiro escolhido. Experimenta outra imagem.' :
                    'Não foi possível abrir a foto guardada. Podes escolher um novo ficheiro.';
            } finally {
                if (novoFicheiro) URL.revokeObjectURL(src);
                if (pedido === versao) {
                    aCarregar = false;
                    desenhar();
                }
            }
        }

        function mover(x, y) {
            if (!imagem || remover?.checked || (!x && !y)) return;
            deslocamentoX += x;
            deslocamentoY += y;
            alterada = true;
            desenhar();
        }

        async function tratarFundo() {
            const pedido = versao;
            const origem = document.createElement('canvas');
            const escala = Math.min(1, 1600 / Math.max(imagem.naturalWidth, imagem.naturalHeight));
            origem.width = Math.max(1, Math.round(imagem.naturalWidth * escala));
            origem.height = Math.max(1, Math.round(imagem.naturalHeight * escala));
            origem.getContext('2d').drawImage(imagem, 0, 0, origem.width, origem.height);
            const ficheiro = await new Promise(resolve => origem.toBlob(resolve, 'image/png'));
            if (!ficheiro) throw new Error('Não foi possível ler a fotografia.');

            const dados = new FormData();
            dados.set('acao', 'remover_fundo');
            dados.set('csrfmiddlewaretoken', form.elements.csrfmiddlewaretoken.value);
            dados.set('foto', ficheiro, 'foto.png');
            const resposta = await fetch(form.dataset.removerFundoUrl, {method: 'POST', body: dados});
            if (!resposta.ok || resposta.redirected) {
                const dadosErro = await resposta.json().catch(() => ({}));
                throw new Error(dadosErro.erro || 'Não foi possível remover o fundo.');
            }
            const url = URL.createObjectURL(await resposta.blob());
            try {
                const nova = new Image();
                nova.src = url;
                await nova.decode();
                if (pedido !== versao) return;
                imagemSemFundo = nova;
                fundoBranco = true;
            } finally {
                URL.revokeObjectURL(url);
            }
        }

        ficheiro.addEventListener('change', () => {
            if (ficheiro.files[0]) carregamento = carregar(ficheiro.files[0], true);
            ficheiro.value = '';
        });
        painel.addEventListener('dragover', event => {
            if (event.dataTransfer.types.includes('Files')) event.preventDefault();
        });
        painel.addEventListener('drop', event => {
            event.preventDefault();
            if (event.dataTransfer.files[0]) carregamento = carregar(event.dataTransfer.files[0], true);
        });
        zoom.addEventListener('input', () => {
            alterada = true;
            desenhar();
        });
        canvas.addEventListener('wheel', event => {
            if (!imagem || remover?.checked || !event.deltaY) return;
            event.preventDefault();
            const anterior = Number(zoom.value);
            const passo = Math.sign(event.deltaY) * -5;
            zoom.value = anterior + passo;
            const proporcao = Number(zoom.value) / anterior;
            if (proporcao === 1) return;
            const moldura = canvas.getBoundingClientRect();
            const x = (event.clientX - moldura.left) * canvas.width / moldura.width - canvas.width / 2;
            const y = (event.clientY - moldura.top) * canvas.height / moldura.height - canvas.height / 2;
            deslocamentoX = x + (deslocamentoX - x) * proporcao;
            deslocamentoY = y + (deslocamentoY - y) * proporcao;
            alterada = true;
            desenhar();
        }, {passive: false});
        repor.addEventListener('click', () => {
            alterada = true;
            posicionarNoCentro();
        });
        espelhar.addEventListener('click', () => {
            espelhada = !espelhada;
            alterada = true;
            desenhar();
        });
        fundo.addEventListener('click', () => {
            if (imagemSemFundo) {
                fundoBranco = !fundoBranco;
                desenhar();
                return;
            }
            const pedido = versao;
            erro.textContent = '';
            painel.dataset.fotoFundoPendente = '';
            guardar.disabled = true;
            processamento = tratarFundo().catch(falha => {
                if (pedido === versao) erro.textContent = falha.message;
            }).finally(() => {
                processamento = null;
                delete painel.dataset.fotoFundoPendente;
                guardar.disabled = Boolean(form.querySelector('[data-foto-fundo-pendente]'));
                desenhar();
            });
            desenhar();
        });
        remover?.addEventListener('change', () => {
            etiqueta.textContent = remover.checked ? 'A remover' : 'Foto disponível';
            desenhar();
        });
        canvas.addEventListener('pointerdown', event => {
            if (!imagem || remover?.checked || arrasto || event.button !== 0) return;
            arrasto = {id: event.pointerId, x: event.clientX, y: event.clientY};
            canvas.setPointerCapture(event.pointerId);
        });
        canvas.addEventListener('pointermove', event => {
            if (arrasto?.id !== event.pointerId) return;
            const escala = canvas.width / canvas.getBoundingClientRect().width;
            mover((event.clientX - arrasto.x) * escala, (event.clientY - arrasto.y) * escala);
            arrasto.x = event.clientX;
            arrasto.y = event.clientY;
        });
        canvas.addEventListener('lostpointercapture', () => { arrasto = null; });
        canvas.addEventListener('keydown', event => {
            const direcoes = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]};
            const direcao = direcoes[event.key];
            if (!direcao || !imagem || remover?.checked) return;
            event.preventDefault();
            const passo = event.shiftKey ? 24 : 6;
            mover(direcao[0] * passo, direcao[1] * passo);
        });

        if (original) carregamento = carregar(original, false);

        return {
            async preparar(formData) {
                await carregamento;
                await processamento;
                formData.delete(campo);
                if (remover?.checked) {
                    formData.set(`${campo}-clear`, 'on');
                    return;
                }
                formData.delete(`${campo}-clear`);
                if ((!alterada && !fundoBranco) || !imagem) return;
                const blob = await new Promise(resolve => recorte.toBlob(resolve, 'image/png'));
                if (!blob) throw new Error('Não foi possível gerar a fotografia.');
                formData.set(campo, blob, `${campo}-enquadrada.png`);
            },
        };
    }

    return {
        iniciar(form, guardar = form.querySelector('[type=submit]')) {
            editores.set(form, [...form.querySelectorAll('[data-foto-editor]')].map(painel => criarEditor(painel, guardar)));
            const guia = form.querySelector('[data-foto-mostrar-guia]');
            guia.addEventListener('change', () => {
                form.querySelectorAll('.foto-editor-moldura .foto-editor-guia').forEach(elemento => { elemento.hidden = !guia.checked; });
            });
        },
        async preparar(form) {
            const dados = new FormData(form);
            await Promise.all(editores.get(form).map(editor => editor.preparar(dados)));
            return dados;
        },
    };
})();
