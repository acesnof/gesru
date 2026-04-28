from modulos.infoboard.models import *
from django.shortcuts import get_object_or_404, render
from modulos.gestao.filters import *
from django.db.models import Q
import os
from django.conf import settings
from openpyxl import load_workbook


def infoboard_visualizacao(request):
    feriados = set(FeriadosGlobal.objects.values_list('data', flat=True))
    hoje = timezone.now().date()

    escalas = EscalasServico.objects.filter(
        Q(ativa=True) & Q(infoboard=True)
    ).order_by('infoboard_posicao')

    # Caminho absoluto para o Excel
    filename = 'previsao_escalas_servico_trocas_destrocas.xlsx'
    path = os.path.join(settings.MEDIA_ROOT, 'excel_files', filename)

    # Contexto base em modo “manutenção”
    erro_sheetnames = 1

    # Defaults seguros (o template espera todas estas variáveis)
    def _defaults_manutencao():
        base = {
            # flags de erro de data
            'd1c_erro_data': 0, 'd2c_erro_data': 0, 'd3c_erro_data': 0, 'd4c_erro_data': 0, 'd5c_erro_data': 0,
            'd6c_erro_data': 0, 'd7c_erro_data': 0, 'd8c_erro_data': 0, 'd9c_erro_data': 0, 'd10c_erro_data': 0,
        }
        # datas (usa hoje)
        for k in ('d1c', 'd2c', 'd3c', 'd4c', 'd5c', 'd6c', 'd7c', 'd8c', 'd9c', 'd10c',
                  'd1b', 'd2b', 'd3b', 'd4b', 'd5b', 'd6b', 'd7b', 'd8b', 'd9b', 'd10b'):
            base[k] = hoje
        # ar_* (fim‑de‑semana/feriado)
        for i in range(1, 11):
            d = base[f'd{i}c']
            base[f'ar_d{i}c'] = (d.isoweekday() in (6, 7)) or (d in feriados)

        # efetivo/reserva = "N/A"
        def set_na(prefix):
            for i in range(1, 11):
                base[f'd{i}e_{prefix}'] = "N/A"
                base[f'd{i}r_{prefix}'] = "N/A"

        for p in ('of_sup_ass', 'grad_dia', 'of_dia',
                  'cmdt_guarda_sarg_dia', 'cmdt_guarda',
                  'sarg_dia', 'pl_guarda', 'cond_dia',
                  'socor_dia', 'quart_amg'):
            set_na(p)
        return base

    ctx_calc = _defaults_manutencao()

    # Se o ficheiro existir, tenta carregar
    if os.path.exists(path):
        try:
            wb = load_workbook(path, data_only=True)
            required = {
                'Oficial Sup Assistência',
                'Graduado de Dia',
                'Oficial de Dia',
                'Cmdt Guarda_Sarg Dia',
                'Comandante da Guarda',
                'Sargento de Dia',
                'Plantão da Guarda',
                'Condutor de Dia',
                'Socorrista de Dia',
                'Quarteleiro AMG',
            }
            if required.issubset(set(wb.sheetnames)):
                erro_sheetnames = 0

                ws_of_sup_ass = wb['Oficial Sup Assistência']
                ws_grad_dia = wb['Graduado de Dia']
                ws_of_dia = wb['Oficial de Dia']
                ws_cmdt_guarda_sarg_dia = wb['Cmdt Guarda_Sarg Dia']
                ws_cmdt_guarda = wb['Comandante da Guarda']
                ws_sarg_dia = wb['Sargento de Dia']
                ws_pl_guarda = wb['Plantão da Guarda']
                ws_cond_dia = wb['Condutor de Dia']
                ws_socor_dia = wb['Socorrista de Dia']
                ws_quart_amg = wb['Quarteleiro AMG']

                # Helper para ler e normalizar datas (A2..A11)
                def norm_date(v):
                    if v is None or v == '':
                        return None, 1  # erro
                    if isinstance(v, datetime.datetime):
                        d = v.date()
                    elif isinstance(v, datetime.date):
                        d = v
                    else:
                        return None, 1
                    return d, 0

                # Lê 10 dias da coluna A (linhas 2..11) e calcula flags AR + erro
                for idx, row in enumerate(range(2, 12), start=1):
                    val = ws_of_sup_ass[f'A{row}'].value
                    d, erro = norm_date(val)
                    if d is None:
                        d = hoje
                    ctx_calc[f'd{idx}c'] = d
                    ctx_calc[f'd{idx}c_erro_data'] = erro
                    # “b” é igual a “c” no teu template
                    ctx_calc[f'd{idx}b'] = d
                    ctx_calc[f'ar_d{idx}c'] = (d.isoweekday() in (6, 7)) or (d in feriados)

                # Helper para carregar pares Efetivo/Reserva B/F (ou B/C em algumas sheets)
                def read_ef_res(ws, ef_col, res_col, prefix):
                    for idx, row in enumerate(range(2, 12), start=1):
                        ctx_calc[f'd{idx}e_{prefix}'] = ws[f'{ef_col}{row}'].value
                        ctx_calc[f'd{idx}r_{prefix}'] = ws[f'{res_col}{row}'].value

                # Preenche todos os blocos
                read_ef_res(ws_of_sup_ass, 'B', 'F', 'of_sup_ass')
                read_ef_res(ws_grad_dia, 'B', 'F', 'grad_dia')
                read_ef_res(ws_of_dia, 'B', 'F', 'of_dia')
                read_ef_res(ws_cmdt_guarda_sarg_dia, 'B', 'F', 'cmdt_guarda_sarg_dia')
                read_ef_res(ws_cmdt_guarda, 'B', 'F', 'cmdt_guarda')
                read_ef_res(ws_sarg_dia, 'B', 'F', 'sarg_dia')
                read_ef_res(ws_pl_guarda, 'B', 'F', 'pl_guarda')
                read_ef_res(ws_cond_dia, 'B', 'F', 'cond_dia')
                read_ef_res(ws_socor_dia, 'B', 'C', 'socor_dia')  # esta usa C para reserva
                read_ef_res(ws_quart_amg, 'B', 'C', 'quart_amg')  # esta usa C para reserva
            # se faltar alguma folha, mantemos erro_sheetnames=1 e ctx_calc default
        except Exception:
            # se falhar a leitura, mantém manutenção
            erro_sheetnames = 1
    # se não existir o ficheiro, fica em manutenção (defaults já definidos)

    # ————— resto exatamente como no teu código —————
    servicos = Servicos.objects.all()
    informacao_ativa = InformacaoImportante.objects.filter(
        Q(data_inicio__lte=timezone.now()) & Q(data_fim__gte=timezone.now())
    )
    em_visualizacao = ControloVisualizacaoFotos.objects.filter(controlo=True)
    fotos = Fotos.objects.all()
    noticias = Noticias.objects.filter(atividade="1")
    for noticia in noticias:
        noticia.fotos_list = [foto for foto in [noticia.foto1, noticia.foto2, noticia.foto3] if foto]

    estado_alerta = get_object_or_404(SOISEstadoAlerta, id=1)
    pameex = get_object_or_404(SOISEstadoPameex, id=1)

    aniversarios = PessoaVinculadaNaturalidade.objects.filter(
        Q(data_nascimento__day=timezone.now().day) &
        Q(data_nascimento__month=timezone.now().month) &
        Q(user__pessoa_vinculada__conta_administrativa=False) &
        Q(user__pessoa_vinculada_colocacao__unidade_estabelecimento_orgao__extenso="Regimento de Transmissões") &
        (Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Ativo") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Adido Permanente") |
         Q(user__pessoa_vinculada_identificacao__situacao_atual__situacao_atual="Soldado Recruta"))
    ).order_by('user__pessoa_vinculada_identificacao__codigo_antiguidade_relativa')

    ementa = Ementa.objects.all()

    context = {
        'hoje': hoje,
        'escalas': escalas,
        "servicos": servicos,
        "em_visualizacao": em_visualizacao,
        "fotos": fotos,
        "noticias": noticias,
        "estado_alerta": estado_alerta,
        "pameex": pameex,
        "aniversarios": aniversarios,
        "ementa": ementa,
        "informacao_ativa": informacao_ativa,

        'erro_sheetnames': erro_sheetnames,

        # flags de erro
        'd1c_erro_data': ctx_calc['d1c_erro_data'],
        'd2c_erro_data': ctx_calc['d2c_erro_data'],
        'd3c_erro_data': ctx_calc['d3c_erro_data'],
        'd4c_erro_data': ctx_calc['d4c_erro_data'],
        'd5c_erro_data': ctx_calc['d5c_erro_data'],
        'd6c_erro_data': ctx_calc['d6c_erro_data'],
        'd7c_erro_data': ctx_calc['d7c_erro_data'],
        'd8c_erro_data': ctx_calc['d8c_erro_data'],
        'd9c_erro_data': ctx_calc['d9c_erro_data'],
        'd10c_erro_data': ctx_calc['d10c_erro_data'],

        # datas coluna C e B (B = igual à C)
        "d1c": ctx_calc['d1c'], "d2c": ctx_calc['d2c'], "d3c": ctx_calc['d3c'], "d4c": ctx_calc['d4c'], "d5c": ctx_calc['d5c'],
        "d6c": ctx_calc['d6c'], "d7c": ctx_calc['d7c'], "d8c": ctx_calc['d8c'], "d9c": ctx_calc['d9c'], "d10c": ctx_calc['d10c'],
        "d1b": ctx_calc['d1b'], "d2b": ctx_calc['d2b'], "d3b": ctx_calc['d3b'], "d4b": ctx_calc['d4b'], "d5b": ctx_calc['d5b'],
        "d6b": ctx_calc['d6b'], "d7b": ctx_calc['d7b'], "d8b": ctx_calc['d8b'], "d9b": ctx_calc['d9b'], "d10b": ctx_calc['d10b'],

        # AR flags
        "ar_d1c": ctx_calc['ar_d1c'], "ar_d2c": ctx_calc['ar_d2c'], "ar_d3c": ctx_calc['ar_d3c'], "ar_d4c": ctx_calc['ar_d4c'], "ar_d5c": ctx_calc['ar_d5c'],
        "ar_d6c": ctx_calc['ar_d6c'], "ar_d7c": ctx_calc['ar_d7c'], "ar_d8c": ctx_calc['ar_d8c'], "ar_d9c": ctx_calc['ar_d9c'], "ar_d10c": ctx_calc['ar_d10c'],

        # Efetivo/Reserva por escala (10 linhas)
        # Oficial Sup. Assistência
        "d1e_of_sup_ass": ctx_calc['d1e_of_sup_ass'], "d1r_of_sup_ass": ctx_calc['d1r_of_sup_ass'],
        "d2e_of_sup_ass": ctx_calc['d2e_of_sup_ass'], "d2r_of_sup_ass": ctx_calc['d2r_of_sup_ass'],
        "d3e_of_sup_ass": ctx_calc['d3e_of_sup_ass'], "d3r_of_sup_ass": ctx_calc['d3r_of_sup_ass'],
        "d4e_of_sup_ass": ctx_calc['d4e_of_sup_ass'], "d4r_of_sup_ass": ctx_calc['d4r_of_sup_ass'],
        "d5e_of_sup_ass": ctx_calc['d5e_of_sup_ass'], "d5r_of_sup_ass": ctx_calc['d5r_of_sup_ass'],
        "d6e_of_sup_ass": ctx_calc['d6e_of_sup_ass'], "d6r_of_sup_ass": ctx_calc['d6r_of_sup_ass'],
        "d7e_of_sup_ass": ctx_calc['d7e_of_sup_ass'], "d7r_of_sup_ass": ctx_calc['d7r_of_sup_ass'],
        "d8e_of_sup_ass": ctx_calc['d8e_of_sup_ass'], "d8r_of_sup_ass": ctx_calc['d8r_of_sup_ass'],
        "d9e_of_sup_ass": ctx_calc['d9e_of_sup_ass'], "d9r_of_sup_ass": ctx_calc['d9r_of_sup_ass'],
        "d10e_of_sup_ass": ctx_calc['d10e_of_sup_ass'], "d10r_of_sup_ass": ctx_calc['d10r_of_sup_ass'],

        # Graduado de Dia
        "d1e_grad_dia": ctx_calc['d1e_grad_dia'], "d1r_grad_dia": ctx_calc['d1r_grad_dia'],
        "d2e_grad_dia": ctx_calc['d2e_grad_dia'], "d2r_grad_dia": ctx_calc['d2r_grad_dia'],
        "d3e_grad_dia": ctx_calc['d3e_grad_dia'], "d3r_grad_dia": ctx_calc['d3r_grad_dia'],
        "d4e_grad_dia": ctx_calc['d4e_grad_dia'], "d4r_grad_dia": ctx_calc['d4r_grad_dia'],
        "d5e_grad_dia": ctx_calc['d5e_grad_dia'], "d5r_grad_dia": ctx_calc['d5r_grad_dia'],
        "d6e_grad_dia": ctx_calc['d6e_grad_dia'], "d6r_grad_dia": ctx_calc['d6r_grad_dia'],
        "d7e_grad_dia": ctx_calc['d7e_grad_dia'], "d7r_grad_dia": ctx_calc['d7r_grad_dia'],
        "d8e_grad_dia": ctx_calc['d8e_grad_dia'], "d8r_grad_dia": ctx_calc['d8r_grad_dia'],
        "d9e_grad_dia": ctx_calc['d9e_grad_dia'], "d9r_grad_dia": ctx_calc['d9r_grad_dia'],
        "d10e_grad_dia": ctx_calc['d10e_grad_dia'], "d10r_grad_dia": ctx_calc['d10r_grad_dia'],

        # Oficial de Dia
        "d1e_of_dia": ctx_calc['d1e_of_dia'], "d1r_of_dia": ctx_calc['d1r_of_dia'],
        "d2e_of_dia": ctx_calc['d2e_of_dia'], "d2r_of_dia": ctx_calc['d2r_of_dia'],
        "d3e_of_dia": ctx_calc['d3e_of_dia'], "d3r_of_dia": ctx_calc['d3r_of_dia'],
        "d4e_of_dia": ctx_calc['d4e_of_dia'], "d4r_of_dia": ctx_calc['d4r_of_dia'],
        "d5e_of_dia": ctx_calc['d5e_of_dia'], "d5r_of_dia": ctx_calc['d5r_of_dia'],
        "d6e_of_dia": ctx_calc['d6e_of_dia'], "d6r_of_dia": ctx_calc['d6r_of_dia'],
        "d7e_of_dia": ctx_calc['d7e_of_dia'], "d7r_of_dia": ctx_calc['d7r_of_dia'],
        "d8e_of_dia": ctx_calc['d8e_of_dia'], "d8r_of_dia": ctx_calc['d8r_of_dia'],
        "d9e_of_dia": ctx_calc['d9e_of_dia'], "d9r_of_dia": ctx_calc['d9r_of_dia'],
        "d10e_of_dia": ctx_calc['d10e_of_dia'], "d10r_of_dia": ctx_calc['d10r_of_dia'],

        # Cmdt Guarda / Sarg Dia
        "d1e_cmdt_guarda_sarg_dia": ctx_calc['d1e_cmdt_guarda_sarg_dia'], "d1r_cmdt_guarda_sarg_dia": ctx_calc['d1r_cmdt_guarda_sarg_dia'],
        "d2e_cmdt_guarda_sarg_dia": ctx_calc['d2e_cmdt_guarda_sarg_dia'], "d2r_cmdt_guarda_sarg_dia": ctx_calc['d2r_cmdt_guarda_sarg_dia'],
        "d3e_cmdt_guarda_sarg_dia": ctx_calc['d3e_cmdt_guarda_sarg_dia'], "d3r_cmdt_guarda_sarg_dia": ctx_calc['d3r_cmdt_guarda_sarg_dia'],
        "d4e_cmdt_guarda_sarg_dia": ctx_calc['d4e_cmdt_guarda_sarg_dia'], "d4r_cmdt_guarda_sarg_dia": ctx_calc['d4r_cmdt_guarda_sarg_dia'],
        "d5e_cmdt_guarda_sarg_dia": ctx_calc['d5e_cmdt_guarda_sarg_dia'], "d5r_cmdt_guarda_sarg_dia": ctx_calc['d5r_cmdt_guarda_sarg_dia'],
        "d6e_cmdt_guarda_sarg_dia": ctx_calc['d6e_cmdt_guarda_sarg_dia'], "d6r_cmdt_guarda_sarg_dia": ctx_calc['d6r_cmdt_guarda_sarg_dia'],
        "d7e_cmdt_guarda_sarg_dia": ctx_calc['d7e_cmdt_guarda_sarg_dia'], "d7r_cmdt_guarda_sarg_dia": ctx_calc['d7r_cmdt_guarda_sarg_dia'],
        "d8e_cmdt_guarda_sarg_dia": ctx_calc['d8e_cmdt_guarda_sarg_dia'], "d8r_cmdt_guarda_sarg_dia": ctx_calc['d8r_cmdt_guarda_sarg_dia'],
        "d9e_cmdt_guarda_sarg_dia": ctx_calc['d9e_cmdt_guarda_sarg_dia'], "d9r_cmdt_guarda_sarg_dia": ctx_calc['d9r_cmdt_guarda_sarg_dia'],
        "d10e_cmdt_guarda_sarg_dia": ctx_calc['d10e_cmdt_guarda_sarg_dia'], "d10r_cmdt_guarda_sarg_dia": ctx_calc['d10r_cmdt_guarda_sarg_dia'],

        "d1e_cmdt_guarda": ctx_calc['d1e_cmdt_guarda'], "d1r_cmdt_guarda": ctx_calc['d1r_cmdt_guarda'],
        "d2e_cmdt_guarda": ctx_calc['d2e_cmdt_guarda'], "d2r_cmdt_guarda": ctx_calc['d2r_cmdt_guarda'],
        "d3e_cmdt_guarda": ctx_calc['d3e_cmdt_guarda'], "d3r_cmdt_guarda": ctx_calc['d3r_cmdt_guarda'],
        "d4e_cmdt_guarda": ctx_calc['d4e_cmdt_guarda'], "d4r_cmdt_guarda": ctx_calc['d4r_cmdt_guarda'],
        "d5e_cmdt_guarda": ctx_calc['d5e_cmdt_guarda'], "d5r_cmdt_guarda": ctx_calc['d5r_cmdt_guarda'],
        "d6e_cmdt_guarda": ctx_calc['d6e_cmdt_guarda'], "d6r_cmdt_guarda": ctx_calc['d6r_cmdt_guarda'],
        "d7e_cmdt_guarda": ctx_calc['d7e_cmdt_guarda'], "d7r_cmdt_guarda": ctx_calc['d7r_cmdt_guarda'],
        "d8e_cmdt_guarda": ctx_calc['d8e_cmdt_guarda'], "d8r_cmdt_guarda": ctx_calc['d8r_cmdt_guarda'],
        "d9e_cmdt_guarda": ctx_calc['d9e_cmdt_guarda'], "d9r_cmdt_guarda": ctx_calc['d9r_cmdt_guarda'],
        "d10e_cmdt_guarda": ctx_calc['d10e_cmdt_guarda'], "d10r_cmdt_guarda": ctx_calc['d10r_cmdt_guarda'],

        # Sargento de Dia
        "d1e_sarg_dia": ctx_calc['d1e_sarg_dia'], "d1r_sarg_dia": ctx_calc['d1r_sarg_dia'],
        "d2e_sarg_dia": ctx_calc['d2e_sarg_dia'], "d2r_sarg_dia": ctx_calc['d2r_sarg_dia'],
        "d3e_sarg_dia": ctx_calc['d3e_sarg_dia'], "d3r_sarg_dia": ctx_calc['d3r_sarg_dia'],
        "d4e_sarg_dia": ctx_calc['d4e_sarg_dia'], "d4r_sarg_dia": ctx_calc['d4r_sarg_dia'],
        "d5e_sarg_dia": ctx_calc['d5e_sarg_dia'], "d5r_sarg_dia": ctx_calc['d5r_sarg_dia'],
        "d6e_sarg_dia": ctx_calc['d6e_sarg_dia'], "d6r_sarg_dia": ctx_calc['d6r_sarg_dia'],
        "d7e_sarg_dia": ctx_calc['d7e_sarg_dia'], "d7r_sarg_dia": ctx_calc['d7r_sarg_dia'],
        "d8e_sarg_dia": ctx_calc['d8e_sarg_dia'], "d8r_sarg_dia": ctx_calc['d8r_sarg_dia'],
        "d9e_sarg_dia": ctx_calc['d9e_sarg_dia'], "d9r_sarg_dia": ctx_calc['d9r_sarg_dia'],
        "d10e_sarg_dia": ctx_calc['d10e_sarg_dia'], "d10r_sarg_dia": ctx_calc['d10r_sarg_dia'],

        # Plantão da Guarda
        "d1e_pl_guarda": ctx_calc['d1e_pl_guarda'], "d1r_pl_guarda": ctx_calc['d1r_pl_guarda'],
        "d2e_pl_guarda": ctx_calc['d2e_pl_guarda'], "d2r_pl_guarda": ctx_calc['d2r_pl_guarda'],
        "d3e_pl_guarda": ctx_calc['d3e_pl_guarda'], "d3r_pl_guarda": ctx_calc['d3r_pl_guarda'],
        "d4e_pl_guarda": ctx_calc['d4e_pl_guarda'], "d4r_pl_guarda": ctx_calc['d4r_pl_guarda'],
        "d5e_pl_guarda": ctx_calc['d5e_pl_guarda'], "d5r_pl_guarda": ctx_calc['d5r_pl_guarda'],
        "d6e_pl_guarda": ctx_calc['d6e_pl_guarda'], "d6r_pl_guarda": ctx_calc['d6r_pl_guarda'],
        "d7e_pl_guarda": ctx_calc['d7e_pl_guarda'], "d7r_pl_guarda": ctx_calc['d7r_pl_guarda'],
        "d8e_pl_guarda": ctx_calc['d8e_pl_guarda'], "d8r_pl_guarda": ctx_calc['d8r_pl_guarda'],
        "d9e_pl_guarda": ctx_calc['d9e_pl_guarda'], "d9r_pl_guarda": ctx_calc['d9r_pl_guarda'],
        "d10e_pl_guarda": ctx_calc['d10e_pl_guarda'], "d10r_pl_guarda": ctx_calc['d10r_pl_guarda'],

        # Condutor de Dia
        "d1e_cond_dia": ctx_calc['d1e_cond_dia'], "d1r_cond_dia": ctx_calc['d1r_cond_dia'],
        "d2e_cond_dia": ctx_calc['d2e_cond_dia'], "d2r_cond_dia": ctx_calc['d2r_cond_dia'],
        "d3e_cond_dia": ctx_calc['d3e_cond_dia'], "d3r_cond_dia": ctx_calc['d3r_cond_dia'],
        "d4e_cond_dia": ctx_calc['d4e_cond_dia'], "d4r_cond_dia": ctx_calc['d4r_cond_dia'],
        "d5e_cond_dia": ctx_calc['d5e_cond_dia'], "d5r_cond_dia": ctx_calc['d5r_cond_dia'],
        "d6e_cond_dia": ctx_calc['d6e_cond_dia'], "d6r_cond_dia": ctx_calc['d6r_cond_dia'],
        "d7e_cond_dia": ctx_calc['d7e_cond_dia'], "d7r_cond_dia": ctx_calc['d7r_cond_dia'],
        "d8e_cond_dia": ctx_calc['d8e_cond_dia'], "d8r_cond_dia": ctx_calc['d8r_cond_dia'],
        "d9e_cond_dia": ctx_calc['d9e_cond_dia'], "d9r_cond_dia": ctx_calc['d9r_cond_dia'],
        "d10e_cond_dia": ctx_calc['d10e_cond_dia'], "d10r_cond_dia": ctx_calc['d10r_cond_dia'],

        # Socorrista de Dia (usa col C para reserva)
        "d1e_socor_dia": ctx_calc['d1e_socor_dia'], "d1r_socor_dia": ctx_calc['d1r_socor_dia'],
        "d2e_socor_dia": ctx_calc['d2e_socor_dia'], "d2r_socor_dia": ctx_calc['d2r_socor_dia'],
        "d3e_socor_dia": ctx_calc['d3e_socor_dia'], "d3r_socor_dia": ctx_calc['d3r_socor_dia'],
        "d4e_socor_dia": ctx_calc['d4e_socor_dia'], "d4r_socor_dia": ctx_calc['d4r_socor_dia'],
        "d5e_socor_dia": ctx_calc['d5e_socor_dia'], "d5r_socor_dia": ctx_calc['d5r_socor_dia'],
        "d6e_socor_dia": ctx_calc['d6e_socor_dia'], "d6r_socor_dia": ctx_calc['d6r_socor_dia'],
        "d7e_socor_dia": ctx_calc['d7e_socor_dia'], "d7r_socor_dia": ctx_calc['d7r_socor_dia'],
        "d8e_socor_dia": ctx_calc['d8e_socor_dia'], "d8r_socor_dia": ctx_calc['d8r_socor_dia'],
        "d9e_socor_dia": ctx_calc['d9e_socor_dia'], "d9r_socor_dia": ctx_calc['d9r_socor_dia'],
        "d10e_socor_dia": ctx_calc['d10e_socor_dia'], "d10r_socor_dia": ctx_calc['d10r_socor_dia'],

        # Quarteleiro AMG (usa col C para reserva)
        "d1e_quart_amg": ctx_calc['d1e_quart_amg'], "d1r_quart_amg": ctx_calc['d1r_quart_amg'],
        "d2e_quart_amg": ctx_calc['d2e_quart_amg'], "d2r_quart_amg": ctx_calc['d2r_quart_amg'],
        "d3e_quart_amg": ctx_calc['d3e_quart_amg'], "d3r_quart_amg": ctx_calc['d3r_quart_amg'],
        "d4e_quart_amg": ctx_calc['d4e_quart_amg'], "d4r_quart_amg": ctx_calc['d4r_quart_amg'],
        "d5e_quart_amg": ctx_calc['d5e_quart_amg'], "d5r_quart_amg": ctx_calc['d5r_quart_amg'],
        "d6e_quart_amg": ctx_calc['d6e_quart_amg'], "d6r_quart_amg": ctx_calc['d6r_quart_amg'],
        "d7e_quart_amg": ctx_calc['d7e_quart_amg'], "d7r_quart_amg": ctx_calc['d7r_quart_amg'],
        "d8e_quart_amg": ctx_calc['d8e_quart_amg'], "d8r_quart_amg": ctx_calc['d8r_quart_amg'],
        "d9e_quart_amg": ctx_calc['d9e_quart_amg'], "d9r_quart_amg": ctx_calc['d9r_quart_amg'],
        "d10e_quart_amg": ctx_calc['d10e_quart_amg'], "d10r_quart_amg": ctx_calc['d10r_quart_amg'],
    }

    return render(request, 'infoboard/visualizacao/infoboard.html', context)
