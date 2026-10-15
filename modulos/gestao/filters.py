from modulos.pessoas.vinculadas.models import *
from modulos.alimentacao.models import *
import django_filters
from django.forms import *
from gesru import settings
from django_filters import DateRangeFilter, DateFilter, DateTimeFilter
from modulos.gestao.cartas_conducao import cursos_cartas_conducao, designacao_carta


class CampoCartasConducao(ModelMultipleChoiceField):
    def label_from_instance(self, obj):
        return designacao_carta(obj)


class FiltroCartasConducao(django_filters.ModelMultipleChoiceFilter):
    field_class = CampoCartasConducao


class UserFilter(django_filters.FilterSet):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', ]


class PessoaVinculadaFilter(django_filters.FilterSet):
    class Meta:
        model = PessoaVinculada
        fields = ['user', 'nome', ]


class AlimentacaoMarcacoesDiariasFilter(django_filters.FilterSet):
    subunidade = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.all(),
                                                          field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
                                                          widget=CheckboxSelectMultiple)

    class Meta:
        model = AlimentacaoMarcacoesSemanais
        fields = ['subunidade']


class PessoasVinculadasFilter(django_filters.FilterSet):
    SITUACOES_DIARIAS = (
        ("Serviço", "Serviço"),
        ("Licença", "Licença"),
        ("Dispensa", "Dispensa"),
        ("Guia de Marcha", "Guia de Marcha"),
        ("Diligência", "Diligência"),
        ("Consulta", "Consulta"),
        ("Convalescença", "Convalescença"),
        ("CIT", "CIT"),
        ("Ausente", "Ausente"),
    )
    SITUACOES_DIARIAS_PRESENTES = (
        ("Serviço", "Serviço"),
        ("Curso/Estágio", "Curso/Estágio"),
        ("Convalescença", "Convalescença"),
        ("Preso/Detido", "Preso/Detido"),
    )
    SUBUNIDADE_RTM = (
        ("CCS", "CCS"),
        ("CompGE", "CompGE"),
        ("CCS/BTm", "CCS/BTm"),
        ("CTm/BTm", "CTm"),
        ("CTmAp/BTm", "CTmAp"),
    )
    SUBUNIDADE_BTM = (
        ("CCS/BTm", "CCS/BTm"),
        ("CTm/BTm", "CTm"),
        ("CTmAp/BTm", "CTmAp"),
    )
    ORGANICO = (
        ("False", "Sim"),
        ("True", "Não"),
    )
    ALIMENTACAO_DINHEIRO = (
        ("True", "Sim"),
        ("False", "Não"),
    )

    subunidade_rtm_v1 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_BTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
        widget=CheckboxSelectMultiple)

    subunidade = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.all(),
                                                          field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
                                                          widget=CheckboxSelectMultiple)

    subunidade_rtm_v2 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_RTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
        widget=CheckboxSelectMultiple)

    subunidade_rtm = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.filter(
        ordem__in=[2, 3, 4, 5, 6]),
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxSelectMultiple)

    forma_prestacao_servico = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.all(),
                                                                       field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
                                                                       widget=CheckboxSelectMultiple)

    forma_prestacao_servico_so_militares = django_filters.ModelMultipleChoiceFilter(
        queryset=FormasPrestacaoServico.objects.filter(
            ordem__in=[1, 2, 3]),
        field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
        widget=CheckboxSelectMultiple)

    forma_prestacao_servico_so_militares_nao_qp = django_filters.ModelMultipleChoiceFilter(
        queryset=FormasPrestacaoServico.objects.filter(
            ordem__in=[2, 3]),
        field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29, 100, 101]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_sub_com_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29, 100, 101]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_sub_sem_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27,  28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_so_militares = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29,] ),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_so_militares_btm = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_so_militares_nao_qp = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[11, 12, 13, 19, 20, 21, 24, 25, 26, 27, 28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_so_militares_pameex = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[11, 12, 13, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    situacoes_gerais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesGerais.objects.filter(
        ordem__in=[1, 2]),
        field_name='user__pessoa_vinculada_identificacao__situacao_geral_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais_adidos = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_diarias = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS,
        field_name='user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    data_inicio = DateFilter(field_name='user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio',
                             lookup_expr=('gt'),
                             widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    data_fim = DateFilter(field_name='user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio',
                          lookup_expr=('lte'),
                          widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    estado_maior = django_filters.MultipleChoiceFilter(
        choices=ORGANICO,
        field_name='user__pessoa_vinculada_colocacao__cmd_seccmd',
        widget=CheckboxSelectMultiple)

    alimentacao_dinheiro = django_filters.MultipleChoiceFilter(
        choices=ALIMENTACAO_DINHEIRO,
        field_name='user__pessoa_vinculada_alimentacao_dinheiro__estado',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = PessoaVinculada
        fields = ['postos_categorias_civis',
                  'postos_categorias_civis_sub_com_civis',
                  'postos_categorias_civis_sub_sem_civis',
                  'postos_categorias_civis_so_militares',
                  'postos_categorias_civis_so_militares_nao_qp',
                  'postos_categorias_civis_so_militares_pameex',
                  'subunidade',
                  'subunidade_rtm',
                  'situacoes_gerais',
                  'situacoes_atuais',
                  'situacoes_atuais_adidos',
                  'forma_prestacao_servico',
                  'forma_prestacao_servico_so_militares',
                  'postos_categorias_civis_so_militares_btm',
                  'forma_prestacao_servico_so_militares_nao_qp',
                  'subunidade_rtm_v1',
                  'subunidade_rtm_v2',
                  'estado_maior',
                  'alimentacao_dinheiro',
                  ]


class PessoaVinculadaSituacaoDiariaIndividualFilter(django_filters.FilterSet):
    SITUACOES_DIARIAS = (
        ("Serviço", "Serviço"),
        ("Licença", "Licença"),
        ("Dispensa", "Dispensa"),
        ("Guia de Marcha", "Guia de Marcha"),
        ("Diligência", "Diligência"),
        ("Curso/Estágio", "Curso/Estágio"),
        ("Consulta", "Consulta"),
        ("Convalescença", "Convalescença"),
        ("CIT", "CIT"),
        ("Baixa Hospitalar", "Baixa Hospitalar"),
        ("Ausente", "Ausente"),
        ("Preso/Detido", "Preso/Detido"),
        ("Falta (Civis)", "Falta (Civis)"),
    )
    SITUACOES_DIARIAS_PRESENTES = (
        ("Serviço", "Serviço"),
        ("Curso/Estágio", "Curso/Estágio"),
        ("Convalescença", "Convalescença"),
        ("Preso/Detido", "Preso/Detido"),
    )
    ORGANICO = (
        ("False", "Sim"),
        ("True", "Não"),
    )
    SUBUNIDADE_RTM = (
        ("CCS", "CCS"),
        ("CompGE", "CompGE"),
        ("CCS/BTm", "CCS/BTm"),
        ("CTm/BTm", "CTm"),
        ("CTmAp/BTm", "CTmAp"),
    )
    SUBUNIDADE_BTM = (
        ("CCS/BTm", "CCS/BTm"),
        ("CTm/BTm", "CTm"),
        ("CTmAp/BTm", "CTmAp"),
    )
    MES_ANIVERSARIO = (
        ("1", "Jan"),
        ("2", "Fev"),
        ("3", "Mar"),
        ("4", "Abr"),
        ("5", "Mai"),
        ("6", "Jun"),
        ("7", "Jul"),
        ("8", "Ago"),
        ("9", "Set"),
        ("10", "Out"),
        ("11", "Nov"),
        ("12", "Dec"),
    )
    ESTUDA = (
        ("True", "Sim"),
        ("False", "Não"),
    )
    ESTATUTO = (
        ("True", "Sim"),
        ("False", "Não"),
    )
    DISPENSA_HORAS = (
        ("True", "Sim"),
        ("False", "Não"),
    )

    estuda = django_filters.MultipleChoiceFilter(
        choices=ESTUDA,
        field_name='user__pessoa_vinculada_formacao_academica__estuda',
        widget=CheckboxSelectMultiple)

    estatuto_trabalhador_estudante = django_filters.MultipleChoiceFilter(
        choices=ESTATUTO,
        field_name='user__pessoa_vinculada_formacao_academica__estatuto_trabalhador_estudante',
        widget=CheckboxSelectMultiple)

    dispensa_horas = django_filters.MultipleChoiceFilter(
        choices=DISPENSA_HORAS,
        field_name='user__pessoa_vinculada_formacao_academica__dispensa_horas',
        widget=CheckboxSelectMultiple)

    subunidade_rtm_v1 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_BTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
        widget=CheckboxSelectMultiple)

    subunidade = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.all(),
                                                          field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
                                                          widget=CheckboxSelectMultiple)

    categoria_carta_conducao = FiltroCartasConducao(
        queryset=cursos_cartas_conducao(),
        field_name='user__pessoa_vinculada_cursos__curso',
        widget=CheckboxSelectMultiple)

    mes_aniversario = django_filters.MultipleChoiceFilter(
        choices=MES_ANIVERSARIO,
        field_name='user__pessoa_vinculada_naturalidade__data_nascimento__month',
        widget=CheckboxSelectMultiple)

    subunidade_rtm_v2 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_RTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
        widget=CheckboxSelectMultiple)

    estado_maior = django_filters.MultipleChoiceFilter(
        choices=ORGANICO,
        field_name='user__pessoa_vinculada_colocacao__cmd_seccmd',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29, 100, 101]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple(attrs={'type': 'checkbox'}))

    postos_categorias_civis_so_militares = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_so_militares_btm = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_sub_com_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29, 100, 101]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_sub_sem_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    subunidade_rtm = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.filter(
        ordem__in=[2, 3, 4, 5, 6]),
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxInput)

    forma_prestacao_servico = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.all(),
                                                                       field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
                                                                       widget=CheckboxSelectMultiple)

    forma_prestacao_servico_so_militares = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.filter(
        ordem__in=[1, 2, 3]),
        field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
        widget=CheckboxSelectMultiple)

    situacoes_diarias = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS,
        field_name='situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    situacoes_diarias_presentes = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS_PRESENTES,
        field_name='situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    data_inicio = DateFilter(field_name='data_hora_inicio',
                             lookup_expr=('gt'),
                             widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    data_fim = DateFilter(field_name='data_hora_inicio',
                          lookup_expr=('lte'),
                          widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    situacoes_atuais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais_adidos = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    curso = django_filters.ModelChoiceFilter(
        queryset=Cursos.objects.all(),
        field_name='user__pessoa_vinculada_cursos__curso',
        widget=Select)

    curso_pameex = django_filters.ModelChoiceFilter(
        queryset=Cursos.objects.exclude(id__in=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]),
        field_name='user__pessoa_vinculada_cursos__curso',
        widget=Select)

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = ['postos_categorias_civis',
                  'postos_categorias_civis_so_militares',
                  'postos_categorias_civis_so_militares_btm',
                  'postos_categorias_civis_sub_com_civis',
                  'postos_categorias_civis_sub_sem_civis',
                  'subunidade_rtm',
                  'forma_prestacao_servico',
                  'forma_prestacao_servico_so_militares',
                  'situacoes_diarias',
                  'situacoes_atuais',
                  'situacoes_atuais_adidos',
                  'estado_maior',
                  'subunidade_rtm_v1',
                  'subunidade_rtm_v2',
                  'categoria_carta_conducao',
                  'mes_aniversario',
                  'curso',
                  'curso_pameex',
                  'estuda',
                  'estatuto_trabalhador_estudante',
                  'dispensa_horas',
                  ]


class PessoaVinculadaSituacaoDiariaIndividualSubunidadesSemCivisFilter(django_filters.FilterSet):
    SITUACOES_DIARIAS = (
        ("Serviço", "Serviço"),
        ("Licença", "Licença"),
        ("Dispensa", "Dispensa"),
        ("Guia de Marcha", "Guia de Marcha"),
        ("Diligência", "Diligência"),
        ("Curso/Estágio", "Curso/Estágio"),
        ("Consulta", "Consulta"),
        ("Convalescença", "Convalescença"),
        ("CIT", "CIT"),
        ("Baixa Hospitalar", "Baixa Hospitalar"),
        ("Ausente", "Ausente"),
    )
    SITUACOES_DIARIAS_AUSENTES = (
        ("Licença", "Licença"),
        ("Dispensa", "Dispensa"),
        ("Guia de Marcha", "Guia de Marcha"),
        ("Diligência", "Diligência"),
        ("Consulta", "Consulta"),
        ("Convalescença", "Convalescença"),
        ("CIT", "CIT"),
        ("Baixa Hospitalar", "Baixa Hospitalar"),
        ("Ausente", "Ausente"),
    )

    postos_categorias_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[10, 11, 12, 13, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple(attrs={'type': 'checkbox'}))

    subunidade_rtm = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.filter(
        ordem__in=[2, 3, 4, 5, 6]),
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxSelectMultiple)

    forma_prestacao_servico = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.filter(
        ordem__in=[1, 2, 3]),
        field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
        widget=CheckboxSelectMultiple)

    situacoes_diarias = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS,
        field_name='situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    situacoes_diarias_ausentes = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS_AUSENTES,
        field_name='situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    data_inicio = DateFilter(field_name='data_hora_inicio',
                             lookup_expr=('gt'),
                             widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    data_fim = DateFilter(field_name='data_hora_inicio',
                          lookup_expr=('lte'),
                          widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    situacoes_atuais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais_adidos = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = PessoaVinculadaSituacaoDiariaIndividual
        fields = ['postos_categorias_civis',
                  'subunidade_rtm',
                  'forma_prestacao_servico',
                  'situacoes_diarias',
                  'situacoes_diarias_ausentes',
                  'situacoes_atuais',
                  'situacoes_atuais_adidos',
                  ]


class PessoasVinculadasGestaoPAFFilter(django_filters.FilterSet):
    SITUACOES_DIARIAS = (
        ("Serviço", "Serviço"),
        ("Licença", "Licença"),
        ("Dispensa", "Dispensa"),
        ("Guia de Marcha", "Guia de Marcha"),
        ("Diligência", "Diligência"),
        ("Curso/Estágio", "Curso/Estágio"),
        ("Consulta", "Consulta"),
        ("Convalescença", "Convalescença"),
        ("CIT", "CIT"),
        ("Ausente", "Ausente"),
    )
    SUBUNIDADE_RTM = (
        ("CCS", "CCS"),
        ("CompGE", "CompGE"),
        ("BTm/CCS", "BTm/CCS"),
        ("BTm/CTm", "BTm/CTm"),
        ("BTm/CTmAp", "BTm/CTmAp"),
    )
    SUBUNIDADE_BTM = (
        ("BTm/CCS", "BTm/CCS"),
        ("BTm/CTm", "BTm/CTm"),
        ("BTm/CTmAp", "BTm/CTmAp"),
    )
    ANO = (
        ("2020", "2020"),
        ("2021", "2021"),
        ("2022", "2022"),
        ("2023", "2023"),
        ("2024", "2024"),
        ("2025", "2025"),
        ("2026", "2026"),
        ("2027", "2027"),
        ("2028", "2028"),
        ("2029", "2029"),
        ("2030", "2030"),
    )
    SEMESTRE = (
        (1, "1º Semestre"),
        (2, "2º Semestre"),
    )

    ano = django_filters.ChoiceFilter(
        choices=ANO,
        field_name='ano',
        widget=Select

    )

    semestre = django_filters.ChoiceFilter(
        choices=SEMESTRE,
        field_name='semestre',
        widget=Select

    )

    subunidade_rtm_v1 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_BTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxSelectMultiple)

    subunidade = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.all(),
                                                          field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
                                                          widget=CheckboxSelectMultiple)

    subunidade_rtm_v2 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_RTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxSelectMultiple)

    subunidade_rtm = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.filter(
        ordem__in=[2, 3, 4, 5, 6]),
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxSelectMultiple)

    forma_prestacao_servico = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.all(),
                                                                       field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
                                                                       widget=CheckboxSelectMultiple)

    forma_prestacao_servico_so_militares = django_filters.ModelMultipleChoiceFilter(
        queryset=FormasPrestacaoServico.objects.filter(
            ordem__in=[1, 2, 3]),
        field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis = django_filters.ModelMultipleChoiceFilter(queryset=PostosCategoriasCivis.objects.filter(
        ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29, 100, 101]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    postos_categorias_civis_so_militares = django_filters.ModelMultipleChoiceFilter(
        queryset=PostosCategoriasCivis.objects.filter(
            ordem__in=[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27, 28, 29,]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    situacoes_gerais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesGerais.objects.filter(
        ordem__in=[1, 2]),
        field_name='user__pessoa_vinculada_identificacao__situacao_geral_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais_adidos = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_diarias = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS,
        field_name='user__pessoa_vinculada_situacao_diaria_individual__situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    data_inicio = DateFilter(field_name='user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio',
                             lookup_expr=('gt'),
                             widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    data_fim = DateFilter(field_name='user__pessoa_vinculada_situacao_diaria_individual__data_hora_inicio',
                          lookup_expr=('lte'),
                          widget=DateInput(attrs={'class': 'datepicker', 'autocomplete': 'off'}))

    class Meta:
        model = PessoaVinculadaGestaoPAF
        fields = ['postos_categorias_civis',
                  'postos_categorias_civis_so_militares',
                  'subunidade',
                  'subunidade_rtm',
                  'situacoes_gerais',
                  'situacoes_atuais',
                  'situacoes_atuais_adidos',
                  'forma_prestacao_servico',
                  'forma_prestacao_servico_so_militares',
                  'subunidade_rtm_v1',
                  'subunidade_rtm_v2',
                  'ano',
                  'semestre',
                  ]


class FormacaoEmCursoFilter(django_filters.FilterSet):
    formacao = django_filters.ModelChoiceFilter(queryset=FormacaoEmCurso.objects.filter(Q(pfa__pfa__ativo=True)),
                                                field_name='user__formando_formacao_em_curso__formacao_em_curso',
                                                widget=Select(attrs={'autocomplete': 'off',
                                                                     'class': 'formandos_formacao_em_curso',
                                                                     'style': 'width: 100%;'}))

    class Meta:
        model = PessoaVinculada
        fields = [
            'formacao',
        ]


class PessoaVinculadaCondecoracoesMedalhasFilter(django_filters.FilterSet):
    SIM_NAO = (
        ("True", "Sim"),
        ("False", "Não"),
    )

    medalha = django_filters.ModelMultipleChoiceFilter(queryset=CondecoracoesMedalha.objects.all(),
                                                       field_name='medalha',
                                                       widget=CheckboxSelectMultiple)

    impor_dia_unidade = django_filters.MultipleChoiceFilter(
        choices=SIM_NAO,
        field_name='impor_dia_unidade',
        widget=CheckboxSelectMultiple(attrs={'autocomplete': 'off', 'class': 'dia_unidade'}))

    notificacao = django_filters.MultipleChoiceFilter(
        choices=SIM_NAO,
        field_name='notificacao',
        widget=CheckboxSelectMultiple(attrs={'autocomplete': 'off', 'class': 'notificacao'}))

    class Meta:
        model = PessoaVinculadaCondecoracoesMedalhas
        fields = [
            'medalha',
            'impor_dia_unidade',
            'notificacao',
        ]
