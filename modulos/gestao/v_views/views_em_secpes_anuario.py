from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.utils import timezone

from modulos.permissoes import admin_em_secpes_pessoal


@login_required(login_url="/login/")
@user_passes_test(admin_em_secpes_pessoal, login_url='/acesso_negado/')
def em_secpes_pessoal_anuarios(request):
    from modulos.gestao.services.anuario_secpes import anos_disponiveis, dados_anuario, exportar_word

    anos = anos_disponiveis()
    ano = request.GET.get('ano', '')
    ano = int(ano) if ano.isdigit() and int(ano) in anos else timezone.localdate().year
    anuario = dados_anuario(ano)

    if request.GET.get('export') == 'docx':
        return exportar_word(anuario)

    context = {
        'anuario': anuario,
        'anos': anos,
        'ano': ano,
        'url_word': f'?ano={ano}&export=docx',
    }
    return render(request, 'gestao/em/secpes/documentos/anuario.html', context)
