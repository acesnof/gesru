"""Informação pessoal partilhada pelos detalhes dos perfis de gestão."""
from functools import wraps

from urllib.parse import quote, urlencode

from django.contrib import messages

from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseRedirect
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from modulos.administracao.ficha_individual import contexto_ficha
from modulos import permissoes
from modulos.gestao.templates_secretarias import render_secretaria
from modulos.pessoas.vinculadas.models import (
    PessoaVinculadaCarreiraJDCondecoracoes,
    PessoaVinculadaCarreiraJDLouvores,
    PessoaVinculadaOutrosDados,
)


EDICOES = {
    'Dados gerais': 'dados_biograficos_geral_editar',
    'Identificação': 'dados_biograficos_identificacao_editar',
    'Fotografia': 'dados_biograficos_foto_editar',
    'Filiação': 'dados_biograficos_filiacao_editar',
    'Naturalidade': 'dados_biograficos_naturalidade_editar',
    'Estado civil': 'dados_biograficos_estado_civil_editar',
    'Descendentes': 'dados_biograficos_descendentes',
    'Residência': 'dados_biograficos_residencia_editar',
    'Contactos': 'dados_biograficos_contactos_editar',
    'Formação académica': 'dados_biograficos_formacao_academica_editar',
    'Documentos e outros dados': 'dados_biograficos_outros_dados_editar',
    'Colocação geral': 'colocacao_geral_editar',
    'GMP': 'colocacao_gmp_agps_editar',
    'AGPS': 'colocacao_gmp_agps_editar',
    'Incorporação': 'carreira_geral_editar',
    'Qualificação': 'carreira_qualificacao_editar',
    'Cursos': 'carreira_cursos',
    'Certificações': 'carreira_certificacoes',
    'Justiça e Disciplina': 'carreira_justica_disciplina',
}

PERMISSOES_EDICAO = {
    'em_secpes': permissoes.admin_em_secpes_pessoal_sarg_pessoal,
    'ccs': permissoes.admin_ccs_adj_cmdt,
    'compge': permissoes.admin_compge_adj_cmdt,
    'btm': permissoes.admin_btm_adj_cmdt,
    'btm_ccs': permissoes.admin_btm_ccs_adj_cmdt,
    'btm_ctm': permissoes.admin_btm_ctm_adj_cmdt,
    'btm_ctmap': permissoes.admin_btm_ctmap_adj_cmdt,
}


def perfil_em_modal(view, *, area):
    @wraps(view)
    @never_cache
    @require_http_methods(["GET", "POST"])
    def apresentar(request, *args, **kwargs):
        ajax = request.headers.get("X-Perfil-Modal") == "1"
        if request.method == "POST" and "user" in request.POST:
            if request.POST.getlist("user") != [str(kwargs["pk"])]:
                return HttpResponseBadRequest()
        resposta = view(request, *args, **kwargs)
        if request.method == "POST":
            perfil = request.path.partition("/edicao/")[0] + "/"
            if ajax and resposta.status_code == 302 and resposta.url.startswith(perfil):
                # A mensagem de sucesso da view é mostrada pelo próprio modal, e não na página seguinte
                # (só quando o modal o pede; outros ecrãs recarregam a página e mostram-na aí)
                gravado = HttpResponse(status=204)
                textos = []
                if request.headers.get("X-Perfil-Mensagens") == "1":
                    textos = [str(m) for m in messages.get_messages(request) if m.level == messages.SUCCESS]
                if textos:
                    gravado['X-Perfil-Mensagem'] = quote(textos[-1])
                return gravado
            return resposta
        if ajax or resposta.status_code != 200:
            return resposta
        detalhe = reverse(f"{area}_pessoas_vinculadas_detalhe", kwargs={"pk": kwargs["pk"]})
        return HttpResponseRedirect(f"{detalhe}?{urlencode({'editar': request.path})}")

    return apresentar


def _separar_colocacao(bloco, forma):
    geral = {'titulo': 'Colocação geral', 'registos': []}
    sigla = 'GMP' if forma == 'QP' else 'AGPS'
    complemento = {'titulo': sigla, 'registos': []}
    for registo in bloco['registos']:
        for parte, grupo_gmp in ((geral, False), (complemento, True)):
            linhas = [
                [campo for campo in linha if (campo['label'] in ('GMP', 'AGPS', 'AGPSP')) == grupo_gmp]
                for linha in registo['linhas']
            ]
            linhas = [linha for linha in linhas if linha]
            if linhas:
                parte['registos'].append({**registo, 'linhas': linhas})
    if forma in ('QP', 'RC', 'RCE', 'RV') or complemento['registos']:
        return [geral, complemento]
    return [geral]


def _justica_disciplina(user_id):
    tabelas = []
    for model, titulo, campo, coluna in (
        (PessoaVinculadaCarreiraJDLouvores, 'Louvores', 'entidade', 'Entidade'),
        (PessoaVinculadaCarreiraJDCondecoracoes, 'Condecorações', 'condecoracao', 'Condecoração'),
    ):
        registos = []
        for item in model.objects.filter(user_id=user_id).select_related(campo).order_by('-data', '-pk'):
            registos.append({'celulas': [
                str(getattr(item, campo) or '—'),
                item.data.strftime('%d/%m/%Y') if item.data else '—', item.ordem_servico or '—',
            ]})
        tabelas.append({'titulo': titulo, 'colunas': [coluna, 'Data', 'Ordem de Serviço'], 'registos': registos})
    return {
        'titulo': 'Justiça e Disciplina', 'tabelas': tabelas,
        'pagina_edicao': True,
    }


# Campos obrigatórios para o aviso «dados incompletos» no índice do perfil: bloco -> (relação, campos)
CAMPOS_COMPLETOS = {
    'Dados gerais': (None, ['nome', 'apelido_em_uso', 'genero']),
    'Identificação': ('pessoa_vinculada_identificacao', [
        'ramo', 'situacao_geral', 'situacao_atual', 'posto_categoria_civil', 'data_posto_categoria_civil',
        'forma_prestacao_servico', 'data_inicio_situacao', 'codigo_antiguidade_relativa']),
    'Fotografia': ('pessoa_vinculada_foto', ['foto', 'foto_lateral']),
    'Filiação': ('pessoa_vinculada_filiacao', ['nome_pai', 'nome_mae']),
    'Residência': ('pessoa_vinculada_residencia', ['distrito', 'concelho', 'freguesia', 'morada', 'codigo_postal']),
    'Contactos': ('pessoa_vinculada_contactos', [
        'email', 'numero_telemovel', 'emergencia_nome_contatar', 'emergencia_numero_telemovel',
        'emergencia_morada', 'emergencia_codigo_postal', 'emergencia_localidade']),
    'Formação académica': ('pessoa_vinculada_formacao_academica', ['habilitacoes_literarias']),
    'Documentos e outros dados': ('pessoa_vinculada_outros_dados', [
        'numero_cartao_cidadao', 'numero_identificacao_fiscal', 'numero_seguranca_social',
        'numero_utente_saude', 'numero_adm', 'numero_identificacao_bancaria']),
    'Colocação geral': ('pessoa_vinculada_colocacao', [
        'unidade_estabelecimento_orgao', 'data_colocacao_unidade_estabelecimento_orgao',
        'subunidade', 'data_colocacao_subunidade']),
    'GMP': ('pessoa_vinculada_colocacao', ['gmp']),
    'AGPS': ('pessoa_vinculada_colocacao', ['agps']),
    'Incorporação': ('pessoa_vinculada_carreira_geral', ['data_incorporacao']),
    'Qualificação': ('pessoa_vinculada_carreira_qualificacao', ['arma_servico', 'area_funcional']),
}
QUALIFICACOES = ['qualificacao_oficial_qp', 'qualificacao_sargento_qp', 'qualificacao_praca_qp',
                 'qualificacao_oficial_rc_rv', 'qualificacao_sargento_rc_rv', 'qualificacao_praca_rc_rv']


def _bloco_incompleto(pessoa, titulo):
    user = pessoa.user
    if titulo == 'Cursos':
        return not user.pessoa_vinculada_cursos.exists()
    if titulo not in CAMPOS_COMPLETOS:
        return False
    relacao, campos = CAMPOS_COMPLETOS[titulo]
    objeto = pessoa if relacao is None else getattr(user, relacao, None)
    if objeto is None:
        return True
    if titulo == 'Documentos e outros dados' and any(
        not item['confirmada'] for item in _verificacoes_documentos(user)
    ):
        return True
    if titulo == 'Identificação':
        militar = getattr(getattr(objeto, 'situacao_geral', None), 'situacao_geral', '') == 'Militar'
        if militar:
            campos = campos + ['categoria_militar', 'subcategoria_militar']
    if titulo == 'Qualificação':
        # Os campos variam com a forma de prestação de serviço: basta haver algum preenchido
        return not any(getattr(objeto, c, None) for c in campos + QUALIFICACOES)
    return any(getattr(objeto, campo, None) in (None, '') for campo in campos)


def _verificacoes_documentos(user):
    dados = getattr(user, 'pessoa_vinculada_outros_dados', None)
    campos = (
        ('Assinatura/Chave Móvel Digital válida', 'chave_movel_digital_valida', ''),
        (PessoaVinculadaOutrosDados._meta.get_field('fav_assinada').verbose_name, 'fav_assinada', 'email_siammfa'),
        ('Declaração do Código de Ética e Conduta assinada', 'compromisso_etica_assinado', ''),
        ('Notificação da Nota de Apresentação assinada', 'notificacao_nota_apresentacao_assinada', 'numero_nota_apresentacao'),
        ('Registo Criminal entregue', 'registo_criminal_entregue', ''),
        ('Autorização RGPD', 'autorizacao_rgpd', ''),
    )
    return [
        {'titulo': titulo, 'confirmada': getattr(dados, campo, False),
         'referencia': getattr(dados, referencia, '') if referencia else '',
         'rotulo_referencia': {'email_siammfa': 'E-mail SIAMMFA', 'numero_nota_apresentacao': 'N.º Nota'}.get(referencia, '')}
        for titulo, campo, referencia in campos
    ]


def contexto_detalhe_pessoa(pessoa, utilizador, ficha_url_name, *, mostrar_resumo_justica=True):
    contexto = contexto_ficha(pessoa, utilizador, incluir_internos=True)
    area = ficha_url_name.removesuffix('_pessoa_ficha_individual')
    permissao = PERMISSOES_EDICAO.get(area)
    pode_editar = bool(permissao and utilizador.is_authenticated and permissao(utilizador))
    identificacao = getattr(pessoa.user, 'pessoa_vinculada_identificacao', None)
    forma = getattr(getattr(identificacao, 'forma_prestacao_servico', None), 'abreviatura', '')
    fotos = list(contexto['fotos'])
    fotografia = getattr(pessoa.user, 'pessoa_vinculada_foto', None)
    if fotografia and fotografia.foto_lateral:
        fotos.append({'titulo': 'Fotografia lateral', 'url': fotografia.url_lateral})
    secoes = []
    for secao in contexto['secoes']:
        blocos = []
        for bloco in secao['blocos']:
            if bloco['titulo'] == 'Colocação geral e GMP/AGPS':
                blocos.extend(_separar_colocacao(bloco, forma))
            else:
                blocos.append(dict(bloco))
            if bloco['titulo'] == 'Identificação':
                blocos.append({'titulo': 'Fotografia', 'registos': [], 'fotos': fotos})
        if secao['titulo'] == 'Carreira':
            blocos.append(
                _justica_disciplina(pessoa.user_id)
                if mostrar_resumo_justica
                else {'titulo': 'Justiça e Disciplina', 'pagina_edicao': True}
            )
        for bloco in blocos:
            titulo = bloco['titulo']
            if titulo == 'Documentos e outros dados':
                bloco['verificacoes'] = _verificacoes_documentos(pessoa.user)
            bloco['incompleto'] = _bloco_incompleto(pessoa, titulo)
            if titulo not in EDICOES or (titulo == 'Formação académica' and area != 'em_secpes'):
                continue
            if area != 'em_secpes' and (secao['titulo'] == 'Colocação' or titulo in {'Dados gerais', 'Identificação'}):
                continue
            if titulo in ('GMP', 'AGPS') and forma not in ('QP', 'RC', 'RCE', 'RV'):
                continue
            pode_editar_bloco = area == 'em_secpes' if bloco.get('pagina_edicao') else pode_editar
            if pode_editar_bloco:
                bloco['editar_url'] = reverse(f'{area}_{EDICOES[titulo]}', kwargs={'pk': pessoa.user_id})
        secoes.append({**secao, 'blocos': blocos})
    return {
        'detalhe_secoes': secoes,
        'ficha_individual_url': reverse(ficha_url_name, kwargs={'pk': pessoa.pk}),
    }


def render_justica_perfil(request, template, context, *, area):
    pessoa = context['pessoa_vinculada']
    perfil = contexto_detalhe_pessoa(
        pessoa, request.user, f'{area}_pessoa_ficha_individual', mostrar_resumo_justica=False
    )
    return render_secretaria(request, template, {
        **context,
        **perfil,
        'justica_em_edicao': True,
        'detalhe_url': reverse(f'{area}_pessoas_vinculadas_detalhe', kwargs={'pk': pessoa.user_id}),
    }, area=area)
