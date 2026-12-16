from django import forms
from modulos.pessoas.vinculadas.models import FormacaoEmCurso


def titulo_curso(curso):
    """Texto comum ao filtro de cursos e aos nomes dos documentos exportados."""
    pfa = curso.pfa
    if not pfa:
        return f'{curso.codigo_curso or ""} · {getattr(curso.oferta_formativa, "designacao", "") or "Formação"}'
    oferta = pfa.oferta_formativa
    inicio = pfa.data_inicio.strftime('%d/%m/%Y') if pfa.data_inicio else 'Sem data'
    # Edição do curso no PFA (ex.: «04 Curso de Promoção a Cabo»), como na lista de cursos do PFA
    edicao = (pfa.numero or '').strip()
    edicao = edicao.zfill(2) if edicao.isdigit() else edicao
    designacao = getattr(oferta, "designacao", "") or "Curso"
    designacao = f'{edicao} {designacao}' if edicao else designacao
    return f'{inicio} · {curso.codigo_curso or pfa.numero or ""} · {designacao} · PFA {pfa.pfa.ano}'


class RelatorioFinalForm(forms.Form):
    """Edit only the report's three fields, preserving every other course value."""
    objetivos_aprendizagem = forms.ChoiceField(required=False, choices=FormacaoEmCurso.OBJETIVOS_RELATORIO,
                                              widget=forms.Select(attrs={'class': 'form-control'}))
    objetivos_finais = forms.ChoiceField(required=False, choices=FormacaoEmCurso.OBJETIVOS_RELATORIO,
                                       widget=forms.Select(attrs={'class': 'form-control'}))
    proposta_sugestoes = forms.CharField(required=False, max_length=1000,
                                       widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2}))

    def __init__(self, *args, instance, **kwargs):
        self.instance = instance
        kwargs['initial'] = {name: getattr(instance, name) for name in self.base_fields}
        super().__init__(*args, **kwargs)

    def save(self):
        if not self.is_valid():
            raise ValueError('Corrija os campos do relatório antes de guardar.')
        for name, value in self.cleaned_data.items():
            setattr(self.instance, name, value)
        # The unrelated period fields can be incomplete in courses managed through PFA.
        self.instance.save(update_fields=list(self.fields))
        return self.instance
