from collections import defaultdict
from datetime import datetime

from django.core.exceptions import EmptyResultSet, FullResultSet
from django.db import connections
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from modulos.pessoas.vinculadas.models import PessoaVinculada


def data_referencia_mdu(request):
    if request.GET.get("formato") == "excel" and request.GET.get("instante"):
        try:
            instante = parse_datetime(request.GET["instante"])
            if instante is not None:
                return instante
        except ValueError:
            pass

    data = request.GET.get("data")
    if data:
        try:
            return datetime.strptime(data, "%d/%m/%Y %H:%M")
        except ValueError:
            pass
    return timezone.now()


def contar_pessoas_mdu(filtros):
    """Conta métricas em conjunto quando as consultas usam os mesmos JOINs."""
    alias = PessoaVinculada.objects.db
    grupos = defaultdict(lambda: defaultdict(list))
    resultados = {}

    for nome, filtro in filtros.items():
        query = PessoaVinculada.objects.filter(filtro).order_by().values("pk").query
        compiler = query.get_compiler(using=alias)
        try:
            compiler.pre_sql_setup()
            from_sql, from_params = compiler.get_from_clause()
            try:
                condicao, params = compiler.compile(compiler.where)
            except FullResultSet:
                condicao, params = "1=1", ()
        except EmptyResultSet:
            resultados[nome] = 0
            continue

        # Os JOINs vêm da consulta original. Assim as situações repetidas contam
        # da mesma forma que no .count() individual.
        grupos[(" ".join(from_sql), tuple(from_params))][(condicao or "1=1", tuple(params))].append(nome)

    with connections[alias].cursor() as cursor:
        for (from_sql, from_params), metricas in grupos.items():
            selecao = ", ".join(f"COUNT(CASE WHEN {condicao} THEN 1 END)" for condicao, _ in metricas)
            params = [valor for _, valores in metricas for valor in valores]
            cursor.execute(f"SELECT {selecao} FROM {from_sql}", (*params, *from_params))
            for nomes, total in zip(metricas.values(), cursor.fetchone()):
                resultados.update(dict.fromkeys(nomes, total))

    return resultados
