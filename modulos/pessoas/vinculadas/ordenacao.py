from django.db.models import Case, F, IntegerField, Value, When
from django.db.models.functions import Lower


def ordenar_pessoas_por_situacao(queryset):
    return queryset.annotate(
        ordem_situacao_lista=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo', then=Value(0)),
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Adido', then=Value(1)),
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Colaborador', then=Value(2)),
            default=Value(3), output_field=IntegerField(),
        ),
        antiguidade_ativos_lista=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo',
                 then=F('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')),
        ),
        posto_restantes_lista=Case(
            When(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual='Ativo', then=Value(None)),
            default=F('user__pessoa_vinculada_identificacao__posto_categoria_civil__ordem'),
        ),
    ).order_by(
        'ordem_situacao_lista', F('antiguidade_ativos_lista').asc(nulls_last=True),
        F('posto_restantes_lista').asc(nulls_last=True), Lower('nome'), 'pk',
    )
