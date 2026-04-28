from modulos.pessoas.vinculadas.models import *
from modulos.unidade.models import *
from modulos.unidade.decorators import *
from django.db.models import Q


def pessoas_elegiveis_para_alojamento():
    """
    Devolve lista de pessoas elegíveis, ordenadas corretamente:
    - Ativo -> por código_antiguidade_relativa
    - Adidos / outros -> pelo posto (ordem)
    - Formandos -> mesma lógica
    """

    from datetime import date
    hoje = date.today()

    lista = []

    vinc = (
        PessoaVinculada.objects.filter(
            user__pessoa_vinculada__conta_administrativa=False,
            user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões",
            user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual__in=[
                "Ativo", "Adido", "Adido Permanente", "Soldado Recruta"
            ],
            user__pessoa_vinculada_colocacao__subunidade__abreviatura__in=[
                "CCS", "CompGE", "BTm/CCS", "BTm/CTm", "BTm/CTmAp"
            ]
        )
        .select_related(
            "user",
            "user__pessoa_vinculada_identificacao",
            "user__pessoa_vinculada_colocacao",
            "user__pessoa_vinculada_carreira_qualificacao",
            "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        )
    )

    for p in vinc:
        ident = p.user.pessoa_vinculada_identificacao

        ordem = ident.codigo_antiguidade_relativa
        if ordem is None:
            ordem = (
                ident.posto_categoria_civil.ordem
                if ident.posto_categoria_civil and ident.posto_categoria_civil.ordem is not None
                else 999999
            )

        lista.append({
            "texto": p.identificacao_ordem_servico(),
            "ordem": ordem,
        })

    formandos = FormandosFormacaoEmCurso.objects.filter(
        formacao_em_curso__pfa__data_fim__gte=hoje
    ).select_related(
        "user",
        "formacao_em_curso__pfa",
        "user__pessoa_vinculada_identificacao__posto_categoria_civil",
        "user__pessoa_vinculada_identificacao",
    )

    for f in formandos:
        if not f.user:
            continue

        pv = f.user.pessoa_vinculada
        ident = pv.user.pessoa_vinculada_identificacao

        ordem = ident.codigo_antiguidade_relativa
        if ordem is None:
            ordem = (
                ident.posto_categoria_civil.ordem
                if ident.posto_categoria_civil and ident.posto_categoria_civil.ordem is not None
                else 999999
            )

        lista.append({
            "texto": pv.identificacao_ordem_servico(),
            "ordem": ordem,
        })

    lista_ordenada = sorted(lista, key=lambda x: (x["ordem"] if x["ordem"] is not None else 9999999))
    return lista_ordenada


def pessoas_elegiveis_privilegios():
    return PessoaVinculada.objects.filter(
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CCS") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="CompGE") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CCS") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTm") |
            Q(user__pessoa_vinculada_colocacao__subunidade__abreviatura="BTm/CTmAp")
        ) &
        Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") &
        Q(user__pessoa_vinculada_identificacao__em_formacao="False")
    ).order_by("user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa")


def edificios_permitidos_para_user(user):
    """
    Devolve queryset de edifícios aos quais o utilizador tem permissão
    via grupos de privilégios.
    """
    if not user or not user.is_authenticated:
        return GestaoAlojamentoEdificios.objects.none()

    grupos = (
        GestaoAlojamentoPrivilegioPessoas.objects
        .filter(pessoas__user=user)
        .select_related("privilegio")
        .prefetch_related("privilegio__edificios")
    )

    edificios_ids = set()

    for g in grupos:
        # ✅ protege contra registos órfãos (privilegio = NULL)
        if not g.privilegio:
            continue

        edificios_ids.update(
            g.privilegio.edificios.all().values_list("id", flat=True)
        )

    return GestaoAlojamentoEdificios.objects.filter(id__in=edificios_ids).order_by("nome")


def user_has_acesso_edificio(user, edificio):
    if user.is_superuser or admin_gestao_alojamento_administracao(user):
        return True

    if not edificio:
        return False

    edificios_autorizados = edificios_permitidos_para_user(user)
    return edificios_autorizados.filter(id=edificio.id).exists()