from modulos.infoboard.models_cv19 import *
import django_filters
from django.forms import *
from django_filters import DateRangeFilter, DateFilter, DateTimeFilter


class CV19_CamasOcupacoesFilter(django_filters.FilterSet):
    CASERNA = (
        ("M", "M"),
        ("F", "F"),
    )

    caserna = django_filters.MultipleChoiceFilter(
        choices=CASERNA,
        field_name='cama__caserna',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = CV19_CamasOcupacoes
        fields = ['caserna',
                  'cama',
                  ]


class CV19_CasosFilter(django_filters.FilterSet):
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
        ("CTm", "CTm"),
        ("CTmAp", "CTmAp"),
    )
    SUBUNIDADE_BTM = (
        ("CCS/BTm", "CCS/BTm"),
        ("CTm", "CTm"),
        ("CTmAp", "CTmAp"),
    )
    CATEGORIAS_CARTA_CONDUCAO = (
        ("A", "A"),
        ("B", "B"),
        ("C", "C"),
        ("C+E", "C+E"),
        ("D", "D"),
        ("C+E FND", "C+E FND"),
        ("D+E", "D+E"),
        ("VBR PANDUR", "VBR PANDUR"),
        ("ADR", "ADR"),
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
    CASO = (
        ('Contacto', 'Contacto'),
        ('Suspeito', 'Suspeito'),
        ('Suspeito Validado', 'Suspeito Validado'),
        ('Infirmado', 'Infirmado'),
        ('Confirmado', 'Confirmado'),
        ('Recuperado', 'Recuperado'),
    )
    CASO_LOCAL = (
        ('Domicílio', 'Domicílio'),
        ('Unidade', 'Unidade'),
    )
    INDICACAO_CURSO = (
        ("8º CFGCPE", "8º CFGCPE"),
        ("9º CFGCPE", "9º CFGCPE"),
        ("4º CPCB", "4º CPCB"),
        ("IT-E", "IT-E"),
        ("CCNA R&S", "CCNA R&S"),
        ("CCNA-V", "CCNA-Voice"),
        ("MTA-WS", "MTA-WS"),
        ("MTA-SP", "MTA-ShPoint"),
        ("MSC-Pr", "MSC-Praças"),
        ("MOS", "MOfficeSpec"),
        ("Oper525", "Oper525"),
        ("CGSis525", "CGSis525"),
        ("OperBMS", "OperBMS"),
        ("ConfBMS", "ConfBMS"),
        ("OpGE", "OperadorGE"),
        ("FEGE", "FEGE"),
    )

    indicacao_curso = django_filters.MultipleChoiceFilter(
        choices=INDICACAO_CURSO,
        field_name='indicacao_curso',
        widget=CheckboxSelectMultiple)

    caso = django_filters.MultipleChoiceFilter(
        choices=CASO,
        field_name='caso',
        widget=CheckboxSelectMultiple)

    caso_local = django_filters.MultipleChoiceFilter(
        choices=CASO_LOCAL,
        field_name='caso_local',
        widget=CheckboxSelectMultiple)

    subunidade_rtm_v1 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_BTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
        widget=CheckboxSelectMultiple)

    subunidade = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.all(),
                                                          field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
                                                          widget=CheckboxSelectMultiple)

    categoria_carta_conducao = django_filters.MultipleChoiceFilter(
        choices=CATEGORIAS_CARTA_CONDUCAO,
        field_name='user__pessoa_vinculada_cursos__curso__abreviatura_interna',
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

    subunidade_rtm = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.filter(
        ordem__in=[2, 3, 4, 5, 6]),
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxInput)

    forma_prestacao_servico = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.all(),
                                                                       field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
                                                                       widget=CheckboxSelectMultiple)

    situacoes_atuais = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    situacoes_atuais_adidos = django_filters.ModelMultipleChoiceFilter(queryset=SituacoesAtuais.objects.filter(
        ordem__in=[1, 6, 7]),
        field_name='user__pessoa_vinculada_identificacao__situacao_atual_id',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = CV19_Casos
        fields = ['postos_categorias_civis',
                  'caso',
                  'caso_local',
                  'postos_categorias_civis_so_militares',
                  'postos_categorias_civis_so_militares_btm',
                  'subunidade_rtm',
                  'forma_prestacao_servico',
                  'situacoes_atuais',
                  'situacoes_atuais_adidos',
                  'estado_maior',
                  'subunidade_rtm_v1',
                  'subunidade_rtm_v2',
                  'categoria_carta_conducao',
                  'mes_aniversario',
                  ]
