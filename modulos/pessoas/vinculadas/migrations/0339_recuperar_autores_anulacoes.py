import json
from bisect import bisect_right
from collections import defaultdict
from datetime import timedelta
from itertools import islice
from operator import itemgetter

from django.db import migrations, models


def recuperar_autores(apps, schema_editor):
    using = schema_editor.connection.alias
    Anulacao = apps.get_model('vinculadas', 'AnulacaoLicencaSecretaria')
    LogEntry = apps.get_model('auditlog', 'LogEntry')
    ContentType = apps.get_model('contenttypes', 'ContentType')
    content_type_id = ContentType.objects.using(using).filter(
        app_label='vinculadas', model='pessoavinculadasituacaodiariaindividual',
    ).values_list('pk', flat=True).first()
    if not content_type_id:
        return

    registos = Anulacao.objects.using(using).filter(
        anulada_em__isnull=False, anulada_por__isnull=True,
    ).order_by('pk').iterator(chunk_size=400)
    while lote := list(islice(registos, 400)):
        alteracoes = defaultdict(list)
        logs = LogEntry.objects.using(using).filter(
            models.Q(changes__has_key='anulado') | models.Q(changes_text__contains='"anulado"'),
            content_type_id=content_type_id, object_id__in={registo.licenca_id for registo in lote},
        ).order_by('object_id', 'timestamp', 'pk').values_list(
            'object_id', 'timestamp', 'actor_id', 'changes', 'changes_text',
        )
        for licenca_id, timestamp, autor, changes, changes_text in logs.iterator():
            if not isinstance(changes, dict):
                try:
                    changes = json.loads(changes_text or '{}')
                except (TypeError, ValueError):
                    continue
            valores = changes.get('anulado') if isinstance(changes, dict) else None
            if isinstance(valores, (list, tuple)) and len(valores) == 2:
                alteracoes[licenca_id].append((timestamp, autor, str(valores[1]).lower() == 'true'))

        atualizados = []
        for registo in lote:
            historico = alteracoes[registo.licenca_id]
            posicao = bisect_right(historico, registo.anulada_em, key=itemgetter(0))
            if not posicao:
                continue
            timestamp, autor, anulado = historico[posicao - 1]
            # Os importados já usam a data da auditoria. Antes deste campo, os novos
            # registos recebiam a hora logo após a gravação da situação diária.
            tolerancia = timedelta(0) if registo.importada else timedelta(seconds=5)
            if autor and anulado and registo.anulada_em - timestamp <= tolerancia:
                registo.anulada_por_id = autor
                atualizados.append(registo)
        Anulacao.objects.using(using).bulk_update(atualizados, ['anulada_por'], batch_size=400)


class Migration(migrations.Migration):
    dependencies = [
        ('vinculadas', '0338_autor_anulacao_licenca'),
    ]

    operations = [
        migrations.RunPython(recuperar_autores, migrations.RunPython.noop),
    ]
