from django import template
from django.contrib.auth.models import Group
from django.db.models import Count, Q
from modulos.administracao.models import FeriadosGlobal
from modulos.pessoas.vinculadas.models import AnulacaoLicencaSecretaria, PessoaVinculadaPedidosAutorizacao

register = template.Library()


@register.simple_tag
def feriados_calendario():
    feriados = {}
    registos = FeriadosGlobal.objects.filter(data__isnull=False).order_by("data", "pk")
    for data, descricao in registos.values_list("data", "descricao"):
        descricoes = feriados.setdefault(data.isoformat(), [])
        descricao = (descricao or "").strip()
        if descricao and descricao not in descricoes:
            descricoes.append(descricao)
    return {data: " · ".join(descricoes) or "Feriado" for data, descricoes in feriados.items()}


@register.filter(name='has_group')
def has_group(user, group_name):
    # os grupos do utilizador são lidos uma vez por pedido (o menu e as páginas testam dezenas de grupos)
    nomes = getattr(user, '_grupos_nomes_cache', None)
    if nomes is None:
        nomes = set(user.groups.values_list('name', flat=True)) if getattr(user, 'is_authenticated', False) else set()
        try:
            user._grupos_nomes_cache = nomes
        except AttributeError:
            pass
    return group_name in nomes


@register.simple_tag
def alertas_licencas_anuladas():
    contagens = AnulacaoLicencaSecretaria.abrangidas().aggregate(
        anuladas=Count('pk', filter=Q(
            Q(importada=False) | Q(alerta_reativado=True),
            reativada_em__isnull=True, tratada_em__isnull=True,
            licenca__anulado=True, licenca__situacao_diaria__codigo_situacao='L001',
        )),
        reativadas=Count('pk', filter=Q(
            reativada_em__isnull=False, tratada_em__isnull=False, reativacao_vista_em__isnull=True,
        )),
    )
    contagens['total'] = contagens['anuladas'] + contagens['reativadas']
    return contagens


@register.simple_tag
def alertas_contagens_consumos():
    """Contagens dos Gastos Mensais por verificar pela Secção Logística, por área (sininho do cabeçalho)."""
    from modulos.unidade.v_views.views_unidade_passar_gastos import gastos_contagens_pendentes
    return gastos_contagens_pendentes()


@register.simple_tag
def pedidos_autorizacao_pendentes(user):
    if not getattr(user, 'is_authenticated', False):
        return 0
    return PessoaVinculadaPedidosAutorizacao.objects.filter(
        quem_autoriza=user,
        estado=PessoaVinculadaPedidosAutorizacao.ESTADO_PENDENTE,
    ).count()
