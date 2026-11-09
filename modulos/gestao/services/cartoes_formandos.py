from django import forms
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from modulos.pessoas.vinculadas.models import FormandosGestaoCartoes, FormandosControloRequisicoes
from .listagem_formandos import inscricoes_no_dia, linhas_listagem


class GestaoCartoesForm(forms.ModelForm):
    class Meta:
        model = FormandosGestaoCartoes
        fields = ('numero_inicial', 'numero_final')
        widgets = {name: forms.NumberInput(attrs={'class': 'form-control', 'min': 1})
                   for name in fields}

    def clean(self):
        data = super().clean()
        inicio, fim = data.get('numero_inicial'), data.get('numero_final')
        if inicio is not None and fim is not None:
            if inicio < 1 or fim < inicio:
                self.add_error('numero_final', 'Indique um intervalo válido, com o número final igual ou superior ao inicial.')
            elif FormandosControloRequisicoes.objects.filter(cartao_acesso=True, ca_devolvido=False).filter(
                    Q(numero_cartao__lt=inicio) | Q(numero_cartao__gt=fim)).exists():
                self.add_error(None, 'O intervalo não pode excluir cartões ainda atribuídos. Registe primeiro a sua devolução.')
        return data


def disponibilidade_cartoes(pagina=1):
    config = FormandosGestaoCartoes.objects.filter(pk=1).first()
    if not config:
        return {'configurado': False}
    page = Paginator(range(config.numero_inicial, config.numero_final + 1), 200).get_page(pagina)
    # Include every outstanding issue, including courses from inactive PFA.
    inscricoes = inscricoes_no_dia(timezone.localdate(), filtrar_data=False).filter(
        controlo_requisicoes__cartao_acesso=True, controlo_requisicoes__ca_devolvido=False,
        controlo_requisicoes__numero_cartao__range=(config.numero_inicial, config.numero_final))
    usados, em_uso, em_falta = {}, 0, 0
    for linha in linhas_listagem(inscricoes):
        inscricao = linha['inscricao']
        cartao = next(c for c in linha['material']['cartoes'] if c['categoria'] == 'acesso')
        falta = cartao['tipo'] == 'danger'
        em_falta += falta
        em_uso += not falta
        inicio = inscricao.inicio_listagem.strftime('%d/%m/%Y') if inscricao.inicio_listagem else 'Sem data'
        fim = inscricao.fim_listagem.strftime('%d/%m/%Y') if inscricao.fim_listagem else 'Sem data'
        usados[cartao['numero']] = {'estado': 'falta' if falta else 'uso',
            'titulo': f"{cartao['estado']} · {inscricao.curso_nome_listagem} · {inicio} a {fim} · {linha['identificacao']}"}
    return {'configurado': True, 'config': config, 'pagina': page,
            'em_uso': em_uso, 'em_falta': em_falta, 'livres': page.paginator.count - len(usados),
            'cartoes': [{'numero': numero, **usados.get(numero, {'estado': 'livre', 'titulo': 'Livre'})}
                        for numero in page.object_list]}
