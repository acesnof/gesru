"""Modais AJAX do Material Atribuído (adicionar/editar/apagar), partilhados pelas secretarias.

As views de cada secretaria chamam estas funções com os mesmos argumentos de antes;
o HTML segue o modelo de modais da aplicação (templates em material/modals/).
"""
from django import forms
from django.template.loader import render_to_string

TEMPLATE_BASE = 'gestao/comum/gestao_efetivos/material/modals'
CAMPOS_LARGOS = ('descricao', 'observacoes')


def _material_form_bootstrap(form):
    """Classes Bootstrap 5 nos campos; a pessoa vai escondida e a data usa o seletor nativo."""
    for nome, campo in form.fields.items():
        widget = campo.widget
        if nome == 'user':
            campo.widget = forms.HiddenInput()
            continue
        if isinstance(widget, forms.CheckboxInput):
            widget.attrs['class'] = 'form-check-input'
        elif isinstance(widget, forms.Select):
            widget.attrs['class'] = 'form-select'
        else:
            widget.attrs['class'] = 'form-control'
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault('rows', 3)
        if nome == 'data':
            valor_inicial = getattr(getattr(form, 'instance', None), 'data', None)
            campo.input_formats = ['%Y-%m-%d', '%d/%m/%Y']
            campo.widget = forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d')
            if valor_inicial and not form.is_bound:
                form.initial[nome] = valor_inicial.strftime('%Y-%m-%d')
    return form


def _material_render_form_fields(form):
    """Mantido por compatibilidade: devolve os campos já renderizados com o modelo."""
    return render_to_string(f'{TEMPLATE_BASE}/_campos.html', {
        'form': form, 'campos_largos': CAMPOS_LARGOS,
    })


def _material_modal_form_html(*, titulo, subtitulo, icon=None, form, action_url, submit_text='Guardar',
                              submit_icon=None, accent_class=None):
    form = _material_form_bootstrap(form)
    return render_to_string(f'{TEMPLATE_BASE}/_form.html', {
        'titulo': titulo, 'subtitulo': subtitulo, 'form': form, 'action_url': action_url,
        'campos_largos': CAMPOS_LARGOS,
    })


def _material_modal_delete_html(*, material, pessoa, action_url):
    return render_to_string(f'{TEMPLATE_BASE}/_apagar.html', {
        'material': material, 'pessoa': pessoa, 'action_url': action_url,
    })
