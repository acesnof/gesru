from django.urls import reverse
from django.db.models import Max
from modulos.pessoas.vinculadas.models import FormandosFormacaoEmCurso


def dados_curso_certificado(inscricao):
    curso = inscricao.formacao_em_curso
    plano = curso.pfa if curso else None
    oferta = (plano.oferta_formativa if plano else None) or (curso.oferta_formativa if curso else None)
    inicio = plano.data_inicio if plano else (curso.p1_data_inicio if curso else None)
    fim = plano.data_fim if plano else (curso.p1_data_fim if curso else None)
    return curso, plano, oferta, inicio, fim


def estado_certificado(inscricao):
    curso, plano, oferta, inicio, fim = dados_curso_certificado(inscricao)
    faltam = []
    if not inscricao.user_id:
        faltam.append('militar vinculado')
    if not inscricao.diploma_certificado:
        faltam.append('tipo de diploma/certificado')
    if inscricao.diploma_certificado == 'Nota Classificativa' and inscricao.classificacao is None:
        faltam.append('classificação')
    if not oferta:
        faltam.append('oferta formativa do curso')
    if not inicio or not fim:
        faltam.append('datas de início e fim do curso')
    if inicio and fim and inicio > fim:
        faltam.append('datas válidas do curso')
    if faltam:
        return {'url': '', 'erro': 'Preencha: ' + ', '.join(faltam) + '.'}
    return {'url': reverse('em_secform_formandos_formando_diploma_certificado', kwargs={
        'pk': inscricao.user_id, 'pkk': curso.pk, 'pkkk': oferta.pk}), 'erro': ''}


def certificado_melhor_classificado(inscricao, melhor_nota=None):
    curso, plano, oferta, inicio, fim = dados_curso_certificado(inscricao)
    if not oferta:
        return ''
    if inscricao.diploma_certificado != 'Nota Classificativa' or inscricao.classificacao is None:
        return ''
    if melhor_nota is None:
        melhor_nota = FormandosFormacaoEmCurso.objects.filter(
            formacao_em_curso_id=curso.pk, diploma_certificado='Nota Classificativa'
        ).aggregate(nota=Max('classificacao'))['nota']
    if inscricao.classificacao != melhor_nota or not estado_certificado(inscricao)['url']:
        return ''
    return reverse('em_secform_formandos_formando_diploma_certificado_melhor_classificado_geral', kwargs={
        'pk': inscricao.user_id, 'pkk': curso.pk, 'pkkk': oferta.pk})


def estados_certificados(inscricoes):
    inscricoes = list(inscricoes)
    notas = [r.classificacao for r in inscricoes if r.diploma_certificado == 'Nota Classificativa' and r.classificacao is not None]
    melhor_nota = max(notas) if notas else None
    return {str(r.pk): {**estado_certificado(r), 'melhor_url': certificado_melhor_classificado(r, melhor_nota)} for r in inscricoes}
