"""Read-only listing of enrolments whose course is running on the requested day."""
from django.db.models import Case, When, DateField, Q, F, Value
from django.db.models.functions import Coalesce, Lower
from django.urls import reverse
from modulos.pessoas.vinculadas.models import FormandosFormacaoEmCurso, FormandosPerfil


def inscricoes_no_dia(dia):
    inicio, fim = [], []
    pfa = Q(formacao_em_curso__pfa__data_inicio__isnull=False, formacao_em_curso__pfa__data_fim__isnull=False)
    inicio.append(When(pfa, then=F('formacao_em_curso__pfa__data_inicio')))
    fim.append(When(pfa, then=F('formacao_em_curso__pfa__data_fim')))
    for periodo in range(1, 10):
        prefix = f'formacao_em_curso__p{periodo}_data_'
        ativo = Q(**{prefix + 'inicio__lte': dia, prefix + 'fim__gte': dia})
        inicio.append(When(ativo, then=F(prefix + 'inicio')))
        fim.append(When(ativo, then=F(prefix + 'fim')))
    return FormandosFormacaoEmCurso.objects.annotate(
        inicio_listagem=Case(*inicio, output_field=DateField()),
        fim_listagem=Case(*fim, output_field=DateField()),
        curso_nome_listagem=Coalesce('formacao_em_curso__pfa__oferta_formativa__designacao',
                                    'formacao_em_curso__oferta_formativa__designacao', Value('')),
        posto_ordem_listagem=Coalesce('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem',
                                     'user_nao_vinculado__posto_categoria_civil__ordem'),
        nome_listagem=Lower(Coalesce('user__pessoa_vinculada__nome', 'user_nao_vinculado__nome', Value(''))),
    ).filter(inicio_listagem__lte=dia, fim_listagem__gte=dia).filter(
        Q(user_id__isnull=False) | Q(user_nao_vinculado_id__isnull=False)
    ).exclude(aumento_abate='Abate').select_related(
        'formacao_em_curso__pfa__oferta_formativa', 'formacao_em_curso__pfa__pfa',
        'formacao_em_curso__oferta_formativa', 'user__pessoa_vinculada',
        'user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'user__pessoa_vinculada_identificacao__situacao_geral',
        'user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        'user__pessoa_vinculada_colocacao__subunidade',
        'user_nao_vinculado__posto_categoria_civil', 'user_nao_vinculado__unidade_estabelecimento_orgao',
    ).order_by(Lower('curso_nome_listagem'), 'formacao_em_curso__codigo_curso', 'formacao_em_curso_id',
               F('posto_ordem_listagem').asc(nulls_last=True), 'nome_listagem', 'pk')


def linhas_listagem(inscricoes):
    inscricoes = list(inscricoes)
    users = {r.user_id for r in inscricoes if r.user_id}
    externos = {r.user_nao_vinculado_id for r in inscricoes if not r.user_id and r.user_nao_vinculado_id}
    perfis = {}
    for perfil in FormandosPerfil.objects.filter(Q(user_id__in=users) | Q(user_nao_vinculado_id__in=externos)).select_related('ueo').order_by('pk'):
        key = ('user', perfil.user_id) if perfil.user_id else ('externo', perfil.user_nao_vinculado_id)
        perfis.setdefault(key, perfil)
    linhas = []
    for r in inscricoes:
        key = ('user', r.user_id) if r.user_id else ('externo', r.user_nao_vinculado_id)
        perfil = perfis.get(key)
        colocacao = getattr(r.user, 'pessoa_vinculada_colocacao', None) if r.user_id else None
        pessoa = getattr(r.user, 'pessoa_vinculada', None) if r.user_id else None
        externo = r.user_nao_vinculado if not r.user_id else None
        identificacao = pessoa.nim_posto_forma_arma_nome_completo if pessoa else (
            r.user.username if r.user_id else ' '.join(str(v) for v in (
                getattr(externo, 'nim', ''), getattr(externo, 'posto_categoria_civil', ''), getattr(externo, 'nome', '')) if v))
        unidade = perfil.ueo if perfil and perfil.ueo_id else getattr(externo, 'unidade_estabelecimento_orgao', None)
        perfil_url = reverse('em_secform_formandos_formando_perfil' if r.user_id else
                             'em_secform_formandos_formando_nao_vinculado_perfil',
                             kwargs={'pk': r.user_id or r.user_nao_vinculado_id})
        linhas.append({'inscricao': r, 'identificacao': identificacao, 'perfil': perfil,
                       'subunidade': getattr(colocacao, 'subunidade', None), 'perfil_url': perfil_url,
                       'unidade_abreviatura': getattr(unidade, 'abreviatura', '') or '',
                       'unidade_nome': (getattr(unidade, 'nome', '') or getattr(unidade, 'extenso', '') or '')})
    return linhas
