import django.db.models.deletion
from django.db import migrations, models
from django.db.models import OuterRef, Subquery


def preencher_autores(apps, schema_editor):
    db = schema_editor.connection.alias
    Evento = apps.get_model('unidade', 'GestaoEventosTarefas')
    Pessoa = apps.get_model('vinculadas', 'PessoaVinculada')
    LogEntry = apps.get_model('auditlog', 'LogEntry')
    criacao = LogEntry.objects.using(db).filter(
        content_type__app_label='unidade',
        content_type__model='gestaoeventostarefas',
        action=0,
        object_id=OuterRef(OuterRef('pk')),
    ).order_by('timestamp', 'pk').values('actor_id')[:1]
    autor = Pessoa.objects.using(db).filter(user_id=Subquery(criacao)).values('pk')[:1]
    Evento.objects.using(db).filter(criado_por__isnull=True).update(criado_por=Subquery(autor))


class Migration(migrations.Migration):
    dependencies = [
        ('auditlog', '0017_add_actor_email'),
        ('unidade', '0076_lista_telefonica_editavel'),
    ]

    operations = [
        migrations.AddField(
            model_name='gestaoeventostarefas',
            name='criado_por',
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name='+', to='vinculadas.pessoavinculada', verbose_name='Criado por',
            ),
        ),
        migrations.RunPython(preencher_autores, migrations.RunPython.noop),
    ]
