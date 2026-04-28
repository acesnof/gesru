from modulos.unidade.models import *
import django_filters
from django.forms import *
from django_filters import DateRangeFilter, DateFilter, DateTimeFilter


class AtribuicaoAlojamentoFilter(django_filters.FilterSet):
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
    SUBUNIDADE = (
        ("CCS", "CCS"),
        ("CompGE", "CompGE"),
        ("CCS/BTm", "CCS/BTm"),
        ("CTm", "CTm"),
        ("CTmAp", "CTmAp"),
        ("BE", "BE"),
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
    ANDAR = (
        ("RC", "Rés-do-Chão"),
        ("1A", "1º Andar"),
    )
    QUARTO_CCTM = (
        ("01", "01"),
        ("02", "02"),
        ("03", "03"),
        ("04", "04"),
        ("05", "05"),
        ("06", "06"),
        ("07", "07"),
        ("08", "08"),
        ("09", "09"),
        ("10", "10"),
    )
    QUARTO_CNR8 = (
        ("01", "01"),
        ("02", "02"),
        ("03", "03"),
        ("04", "04"),
        ("05", "05"),
        ("06", "06"),
        ("07", "07"),
        ("08", "08"),
    )
    LOCAL = (
        ('MOFI', 'Messe de Oficiais'),
        ('MSAR', 'Messe de Sargentos'),
        ('CCCS', 'Caserna da CCS'),
        ('CNR8', 'Caserna Nº8'),
        ('CCTM', 'Caserna da CTm'),
        ('CCTMAP', 'Caserna da CTmAp'),
    )

    subunidade_rtm_v1 = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE_BTM,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
        widget=CheckboxSelectMultiple)

    subunidade = django_filters.MultipleChoiceFilter(
        choices=SUBUNIDADE,
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura_interna',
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
            ordem__in=[8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 24, 25, 26, 27,  28, 29]),
        field_name='user__pessoa_vinculada_identificacao__posto_categoria_civil_id',
        widget=CheckboxSelectMultiple)

    subunidade_rtm = django_filters.ModelMultipleChoiceFilter(queryset=Subunidades.objects.filter(
        ordem__in=[2, 3, 4, 5, 6]),
        field_name='user__pessoa_vinculada_colocacao__subunidade__abreviatura',
        widget=CheckboxInput)

    forma_prestacao_servico = django_filters.ModelMultipleChoiceFilter(queryset=FormasPrestacaoServico.objects.all(),
                                                                       field_name='user__pessoa_vinculada_identificacao__forma_prestacao_servico__abreviatura',
                                                                       widget=CheckboxSelectMultiple)

    situacoes_diarias = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS,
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

    situacoes_diarias_presentes = django_filters.MultipleChoiceFilter(
        choices=SITUACOES_DIARIAS_PRESENTES,
        field_name='situacao_diaria__situacao',
        widget=CheckboxSelectMultiple)

    andar = django_filters.MultipleChoiceFilter(
        choices=ANDAR,
        field_name='alojamento__andar',
        widget=CheckboxSelectMultiple)

    quarto_cctm = django_filters.MultipleChoiceFilter(
        choices=QUARTO_CCTM,
        field_name='alojamento__quarto',
        widget=CheckboxSelectMultiple)

    quarto_cnr8 = django_filters.MultipleChoiceFilter(
        choices=QUARTO_CNR8,
        field_name='alojamento__quarto',
        widget=CheckboxSelectMultiple)

    messes_casernas = django_filters.MultipleChoiceFilter(
        choices=LOCAL,
        field_name='alojamento__local',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = AtribuicaoAlojamento
        fields = ['postos_categorias_civis',
                  'postos_categorias_civis_so_militares',
                  'postos_categorias_civis_so_militares_btm',
                  'subunidade_rtm',
                  'forma_prestacao_servico',
                  'situacoes_diarias',
                  'situacoes_atuais',
                  'situacoes_atuais_adidos',
                  'estado_maior',
                  'subunidade_rtm_v1',
                  'subunidade_rtm_v2',
                  'categoria_carta_conducao',
                  'mes_aniversario',
                  ]


class MaterialInformaticoFilter(django_filters.FilterSet):
    TIPO_PI = (
        ("DESKTOP", "DESKTOP"),
        ("PORTÁTIL", "PORTÁTIL"),
        ("MONITOR", "MONITOR"),
        ("PROJETOR", "PROJETOR"),
        ("IMPRESSORA", "IMPRESSORA"),
        ("SCAN", "SCAN"),
        ("UPS", "UPS"),
        ("ACCESS POINT", "ACCESS POINT"),
        ("OUTRO", "OUTRO"),
    )

    ESTADO_PI = (
        ("OP", "OP"),
        ("INOP", "INOP"),
    )

    SITUACAO_ATUAL_PI = (
        ("EM USO", "EM USO"),
        ("EM RESERVA", "EM RESERVA"),
        ("EM REPARAÇÃO", "EM REPARAÇÃO"),
        ("PARA ABATE", "PARA ABATE"),
        ("COM PROPOSTA DE ABATE", "COM PROPOSTA DE ABATE"),
        ("OUTRO", "OUTRO"),
    )

    CARGA_PI = (
        ("False", "NÂO"),
        ("True", "SIM"),
    )

    tipo = django_filters.MultipleChoiceFilter(
        choices=TIPO_PI,
        field_name='tipo',
        widget=CheckboxSelectMultiple)

    estado = django_filters.MultipleChoiceFilter(
        choices=ESTADO_PI,
        field_name='estado',
        widget=CheckboxSelectMultiple)

    situacao_atual = django_filters.MultipleChoiceFilter(
        choices=SITUACAO_ATUAL_PI,
        field_name='situacao_atual',
        widget=CheckboxSelectMultiple)

    carga = django_filters.MultipleChoiceFilter(
        choices=CARGA_PI,
        field_name='carga',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = MaterialInformatico
        fields = ['tipo',
                  'estado',
                  'situacao_atual',
                  'carga',
                  ]


class MaterialInformaticoGlobalFilter(django_filters.FilterSet):
    TIPO_PI = (
        ("DESKTOP", "DESKTOP"),
        ("PORTÁTIL", "PORTÁTIL"),
        ("MONITOR", "MONITOR"),
        ("PROJETOR", "PROJETOR"),
        ("IMPRESSORA", "IMPRESSORA"),
        ("SCAN", "SCAN"),
        ("UPS", "UPS"),
        ("ACCESS POINT", "ACCESS POINT"),
        ("OUTRO", "OUTRO"),
    )

    ESTADO_PI = (
        ("OP", "OP"),
        ("INOP", "INOP"),
    )

    SITUACAO_ATUAL_PI = (
        ("EM USO", "EM USO"),
        ("EM RESERVA", "EM RESERVA"),
        ("EM REPARAÇÃO", "EM REPARAÇÃO"),
        ("PARA ABATE", "PARA ABATE"),
        ("COM PROPOSTA DE ABATE", "COM PROPOSTA DE ABATE"),
        ("ABATIDO", "ABATIDO"),
        ("DESTRUÍDO", "DESTRUÍDO"),
        ("OUTRO", "OUTRO"),
    )

    CARGA_PI = (
        ("False", "NÂO"),
        ("True", "SIM"),
    )

    tipo = django_filters.MultipleChoiceFilter(
        choices=TIPO_PI,
        field_name='tipo',
        widget=CheckboxSelectMultiple)

    estado = django_filters.MultipleChoiceFilter(
        choices=ESTADO_PI,
        field_name='estado',
        widget=CheckboxSelectMultiple)

    situacao_atual = django_filters.MultipleChoiceFilter(
        choices=SITUACAO_ATUAL_PI,
        field_name='situacao_atual',
        widget=CheckboxSelectMultiple)

    carga = django_filters.MultipleChoiceFilter(
        choices=CARGA_PI,
        field_name='carga',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = MaterialInformatico
        fields = ['tipo',
                  'estado',
                  'situacao_atual',
                  'carga',
                  ]


class MaterialInformaticoComputadoresFilter(django_filters.FilterSet):
    TIPO_PI = (
        ("DESKTOP", "DESKTOP"),
        ("PORTÁTIL", "PORTÁTIL"),
    )

    ESTADO_PI = (
        ("OP", "OP"),
        ("INOP", "INOP"),
    )

    SITUACAO_ATUAL_PI = (
        ("EM USO", "EM USO"),
        ("EM RESERVA", "EM RESERVA"),
        ("EM REPARAÇÃO", "EM REPARAÇÃO"),
        ("PARA ABATE", "PARA ABATE"),
        ("COM PROPOSTA DE ABATE", "COM PROPOSTA DE ABATE"),
        ("OUTRO", "OUTRO"),
    )

    CARGA_PI = (
        ("False", "NÂO"),
        ("True", "SIM"),
    )

    tipo = django_filters.MultipleChoiceFilter(
        choices=TIPO_PI,
        field_name='tipo',
        widget=CheckboxSelectMultiple)

    estado = django_filters.MultipleChoiceFilter(
        choices=ESTADO_PI,
        field_name='estado',
        widget=CheckboxSelectMultiple)

    situacao_atual = django_filters.MultipleChoiceFilter(
        choices=SITUACAO_ATUAL_PI,
        field_name='situacao_atual',
        widget=CheckboxSelectMultiple)

    carga = django_filters.MultipleChoiceFilter(
        choices=CARGA_PI,
        field_name='carga',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = MaterialInformatico
        fields = ['tipo',
                  'estado',
                  'situacao_atual',
                  'carga',
                  ]


class DistribuicaoMaterialInformaticoFilter(django_filters.FilterSet):
    TIPO_PI = (
        ("DESKTOP", "DESKTOP"),
        ("PORTÁTIL", "PORTÁTIL"),
        ("MONITOR", "MONITOR"),
        ("PROJETOR", "PROJETOR"),
        ("IMPRESSORA", "IMPRESSORA"),
        ("SCAN", "SCAN"),
        ("UPS", "UPS"),
        ("ACCESS POINT", "ACCESS POINT"),
        ("OUTRO", "OUTRO"),
    )

    ESTADO_PI = (
        ("OP", "OP"),
        ("INOP", "INOP"),
    )

    SITUACAO_ATUAL_PI = (
        ("EM USO", "EM USO"),
        ("EM RESERVA", "EM RESERVA"),
        ("EM REPARAÇÃO", "EM REPARAÇÃO"),
        ("PARA ABATE", "PARA ABATE"),
        ("COM PROPOSTA DE ABATE", "COM PROPOSTA DE ABATE"),
        ("OUTRO", "OUTRO"),
    )

    CARGA_PI = (
        ("False", "NÂO"),
        ("True", "SIM"),
    )

    local_atribuicao = django_filters.ModelMultipleChoiceFilter(queryset=LocaisAtribuicao.objects.all(),
                                                                field_name='local_atribuicao__local',
                                                                widget=SelectMultiple(attrs={'autocomplete': 'off',
                                                                                             'class': 'gestao_parque_informatico_distribuicao',
                                                                                             'style': 'width: 100%'}))

    tipo = django_filters.MultipleChoiceFilter(
        choices=TIPO_PI,
        field_name='material__tipo',
        widget=CheckboxSelectMultiple)

    estado = django_filters.MultipleChoiceFilter(
        choices=ESTADO_PI,
        field_name='material__estado',
        widget=CheckboxSelectMultiple)

    situacao_atual = django_filters.MultipleChoiceFilter(
        choices=SITUACAO_ATUAL_PI,
        field_name='material__situacao_atual',
        widget=CheckboxSelectMultiple)

    carga = django_filters.MultipleChoiceFilter(
        choices=CARGA_PI,
        field_name='material__carga',
        widget=CheckboxSelectMultiple)

    em_falta = django_filters.MultipleChoiceFilter(
        choices=CARGA_PI,
        field_name='em_falta',
        widget=CheckboxSelectMultiple)

    class Meta:
        model = DistribuicaoMaterialInformatico
        fields = [
            'local_atribuicao',
            'tipo',
            'estado',
            'situacao_atual',
            'carga',
            'em_falta',
        ]
