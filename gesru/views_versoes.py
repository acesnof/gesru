"""Exportação do histórico de versões (gesru/versoes.py) para PDF.

A página é feita para impressão: abre o diálogo do browser, onde se escolhe «Guardar como PDF».
"""
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from gesru.versoes import VERSOES


@login_required
def versoes_exportar(request):
    return render(request, 'versoes/exportar.html', {
        'versoes': [v for v in VERSOES if 'versao' in v],
        'hoje': timezone.localdate(),
    })
