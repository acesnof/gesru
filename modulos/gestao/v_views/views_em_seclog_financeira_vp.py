"""SecLog — Financeira: pedidos de VP das Guias de Marcha do novo sistema (os pedidos de VAP antigos continuam na página antiga)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, Q
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils import timezone

from modulos.administracao.models import FeriadosGlobal, ValorKmVAP
from modulos.gestao.guias_de_marcha_vp import GuiaDeMarchaPedidoVPContaCorrenteForm, GuiaDeMarchaPedidoVPEstadoForm
from modulos.gestao.v_views.views_em_seclog_financeira import _seclog_modal_form
from modulos.permissoes import admin_em_seclog_financeira
from modulos.pessoas.vinculadas.models import GuiaDeMarcha, GuiaDeMarchaPedidoVP


def filtrar_estado(pedidos, estado):
    """Filtro da lista pelo estado do pedido ('aguarda' = sem estado: aguarda o regresso da GM)."""
    if estado == 'aguarda':
        return pedidos.filter(Q(estado='') | Q(estado__isnull=True))
    if estado in ('Em processamento', 'Processado', 'Anulado'):
        return pedidos.filter(estado=estado)
    return pedidos


def financeira(view):
    return login_required(login_url='/login/')(user_passes_test(admin_em_seclog_financeira, login_url='/acesso_negado/')(view))


@financeira
def em_seclog_financeira_vp(request):
    ano_atual = timezone.localdate().year
    anos = sorted({ano_atual} | set(GuiaDeMarchaPedidoVP.objects.values_list('guia__ano', flat=True)), reverse=True)
    try:
        ano = int(request.GET.get('ano') or ano_atual)
    except ValueError:
        ano = ano_atual
    pedidos = (
        GuiaDeMarchaPedidoVP.objects.filter(guia__ano=ano)
        .select_related('guia__destino__distancia_vap', 'guia__titular__user')
        .prefetch_related('transportados__pessoa__user__pessoa_vinculada_colocacao__subunidade')
        .order_by('-guia__numero')
    )
    contagens = pedidos.aggregate(
        aguarda=Count('pk', filter=Q(estado='') | Q(estado__isnull=True)),
        em_processamento=Count('pk', filter=Q(estado='Em processamento')),
        processado=Count('pk', filter=Q(estado='Processado')),
        anulado=Count('pk', filter=Q(estado='Anulado')),
    )
    estado = request.GET.get('estado', '')
    pedidos = filtrar_estado(pedidos, estado)
    return render(request, 'gestao/em/seclog/financeira/vp/lista.html', {
        'pedidos': pedidos, 'anos': anos, 'ano': ano, 'contagens': contagens, 'estado': estado,
    })


@financeira
def em_seclog_financeira_vp_estado(request, pk):
    vp = get_object_or_404(GuiaDeMarchaPedidoVP.objects.select_related('guia'), pk=pk)
    form = GuiaDeMarchaPedidoVPEstadoForm(request.POST or None, instance=vp)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return JsonResponse({'success': True})
    return _seclog_modal_form(request, form, 'Estado do pedido', reverse('em_seclog_financeira_vp_estado', kwargs={'pk': pk}),
                              subtitulo='Guia de Marcha {}'.format(vp.guia.numero_ano), largos=('observacoes',))


@financeira
def em_seclog_financeira_vp_conta_corrente(request, pk):
    vp = get_object_or_404(GuiaDeMarchaPedidoVP.objects.select_related('guia__destino__distancia_vap', 'guia__titular__user'), pk=pk)
    form = GuiaDeMarchaPedidoVPContaCorrenteForm(request.POST or None, instance=vp)
    # campos mostrados na barra superior, fora do <form>: ligam-se pelo atributo form
    for campo in ('conta_corrente', 'ida_volta', 'data_regresso_gm', 'distancia_manual'):
        form.fields[campo].widget.attrs.update({'form': 'vap-cc-form', 'class': 'form-control form-control-sm' if campo != 'ida_volta' else 'form-check-input'})
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Conta Corrente validada com sucesso!')
        return HttpResponseRedirect(reverse('em_seclog_financeira_vp_conta_corrente', kwargs={'pk': pk}))
    vp = GuiaDeMarchaPedidoVP.objects.get(pk=pk)  # com os transportados atualizados
    return render(request, 'gestao/em/seclog/financeira/vp/conta_corrente.html', {
        'vap': vp, 'form': form, 'feriados_anuais': FeriadosGlobal.objects.all(),
        'valor_km': ValorKmVAP.objects.all(), 'quantidade_transportados': vp.contar_transportados(),
    })


@financeira
def em_seclog_financeira_vp_guia_imprimir(request, pk):
    return render(request, 'gestao/guias_de_marcha/imprimir.html', {
        'guia': get_object_or_404(GuiaDeMarcha, pk=pk), 'voltar_url': reverse('em_seclog_financeira_vp'),
    })
