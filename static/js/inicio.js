function getInicioCookie(name) {
    let cookieValue = null;

    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');

        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();

            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }

    return cookieValue;
}

function mostrarInicioMensagem(tipo, texto) {
    const modal = $('#inicioAjaxModal.show .modal-body');
    let caixa = $('#inicioAjaxMessage');
    if (tipo === 'alert-danger' && modal.length) {
        caixa = modal.find('[data-inicio-error]');
        if (!caixa.length) {
            caixa = $('<div class="alert" role="alert" data-inicio-error>').prependTo(modal);
        }
    }

    caixa
        .removeClass('alert-success alert-danger alert-warning alert-info')
        .addClass(tipo)
        .text(texto)
        .fadeIn(120);

    setTimeout(function () {
        caixa.fadeOut(220);
    }, 2600);
}

function configurarCalendarioInicio(input, enableTime = false) {
    flatpickr(input, {
        dateFormat: enableTime ? 'd/m/Y H:i' : 'd/m/Y',
        enableTime,
        allowInput: true,
        disableMobile: true,
        minuteIncrement: 30,
        defaultHour: 8,
        appendTo: input.closest('.modal')
    });
}

function atualizarConteudoModalInicio(html) {
    const content = document.getElementById('inicioAjaxModalContent');
    const selector = '.js-inicio-datetimepicker';
    content.querySelectorAll(selector).forEach(input => input._flatpickr?.destroy());
    content.innerHTML = html;
    content.querySelectorAll(selector).forEach(input => configurarCalendarioInicio(input, true));
}

function abrirInicioModal(url) {
    const modal = bootstrap.Modal.getOrCreateInstance('#inicioAjaxModal');
    atualizarConteudoModalInicio(
        '<div class="modal-body inicio-modal-body" style="text-align: center; padding: 25px;">' +
        '<i class="ti ti-loader-2 inicio-spinner text-success"></i> ' +
        '<strong>A carregar...</strong>' +
        '</div>'
    );

    modal.show();

    $.ajax({
        url: url,
        type: 'GET',
        success: function (response) {
            if (response.ok) {
                atualizarConteudoModalInicio(response.html_form);
            } else {
                atualizarConteudoModalInicio(
                    '<div class="modal-body inicio-modal-body">' +
                    '<div class="alert alert-danger">Não foi possível carregar o formulário.</div>' +
                    '</div>'
                );
            }
        },
        error: function () {
            atualizarConteudoModalInicio(
                '<div class="modal-body inicio-modal-body">' +
                '<div class="alert alert-danger">Erro ao carregar o formulário.</div>' +
                '</div>'
            );
        }
    });
}

$(document).on('submit', '.js-inicio-ajax-form', function (e) {
    e.preventDefault();

    const form = $(this);
    const url = form.attr('action');
    const formData = new FormData(this);
    const submitButton = form.find('button[type="submit"]');

    submitButton.prop('disabled', true);

    $.ajax({
        url: url,
        type: 'POST',
        data: formData,
        processData: false,
        contentType: false,
        headers: {
            'X-CSRFToken': getInicioCookie('csrftoken')
        },
        success: function (response) {
            if (response.ok) {
                bootstrap.Modal.getOrCreateInstance('#inicioAjaxModal').hide();

                mostrarInicioMensagem(
                    'alert-success',
                    response.mensagem
                );

                setTimeout(function () {
                    location.reload();
                }, 500);
            } else {
                if (response.html_form) {
                    atualizarConteudoModalInicio(response.html_form);
                } else {
                    mostrarInicioMensagem(
                        'alert-danger',
                        'Não foi possível gravar. Verifique os campos.'
                    );
                }
            }
        },
        error: function () {
            mostrarInicioMensagem(
                'alert-danger',
                'Erro ao gravar.'
            );
        },
        complete: function () {
            submitButton.prop('disabled', false);
        }
    });
});

function apagarInicioAusencia(url) {
    if (!confirm('Tem a certeza que deseja apagar esta ausência?')) {
        return;
    }

    $.ajax({
        url: url,
        type: 'POST',
        headers: {
            'X-CSRFToken': getInicioCookie('csrftoken')
        },
        success: function (response) {
            if (response.ok) {
                mostrarInicioMensagem(
                    'alert-success',
                    response.mensagem
                );

                setTimeout(function () {
                    location.reload();
                }, 500);
            } else {
                mostrarInicioMensagem(
                    'alert-danger',
                    (response.erro || 'Não foi possível apagar.')
                );
            }
        },
        error: function () {
            mostrarInicioMensagem(
                'alert-danger',
                'Erro ao apagar.'
            );
        }
    });
}

function abrirModalAtualizarListaTelefonica() {
    bootstrap.Modal.getOrCreateInstance('#lista_telefonica_atualizar').show();
}

const modalListaTelefonica = document.getElementById('lista_telefonica_atualizar');
modalListaTelefonica?.addEventListener('shown.bs.modal', () => {
    configurarCalendarioInicio(document.getElementById('id_lista_telefonica_data'));
}, {once: true});

(function () {
    const paginas = document.querySelectorAll('#inicioNewsFeed .inicio-news-page');
    if (paginas.length < 2) {
        return;
    }

    let paginaAtual = 0;
    window.setInterval(function () {
        const paginaAnterior = paginas[paginaAtual];
        paginaAnterior.classList.add('is-leaving');

        window.setTimeout(function () {
            paginaAnterior.classList.remove('is-active', 'is-leaving');
            paginaAtual = (paginaAtual + 1) % paginas.length;
            paginas[paginaAtual].classList.add('is-active');
        }, 350);
    }, 8000);
}());
