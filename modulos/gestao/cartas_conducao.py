from django.db.models import F

from modulos.administracao.models import Cursos


def designacao_carta(curso):
    return next(
        (valor.strip() for valor in (curso.abreviatura_interna, curso.abreviatura, curso.nome) if valor and valor.strip()),
        "Sem designação",
    )


def cursos_cartas_conducao():
    return Cursos.objects.filter(carta_curso_viaturas=True).order_by(
        F("ordenacao_carta_curso_viaturas").asc(nulls_last=True), "nome", "id"
    )
