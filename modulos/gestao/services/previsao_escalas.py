from collections import defaultdict
from datetime import datetime, time, timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from modulos.administracao.models import FeriadosGlobal
from modulos.pessoas.vinculadas.models import (
    PessoaVinculadaEscalasServico,
    PessoaVinculadaEscalasServicoDispensas,
    PessoaVinculadaEscalasServicoPrevisao,
    PessoaVinculadaEscalasServicoPrevisaoTroca,
    PessoaVinculadaSituacaoDiariaIndividual,
)


DIAS = ('seg', 'ter', 'qua', 'qui', 'sex', 'sab', 'dom')


def tipo_dia(data, feriados):
    return 'B' if data.weekday() >= 5 or data in feriados else 'A'


def escala_funciona_no_dia(escala, data, feriados):
    tipo = tipo_dia(data, feriados)
    if escala.escala_a or escala.escala_b:
        return (tipo == 'A' and escala.escala_a) or (tipo == 'B' and escala.escala_b)
    dias_marcados = [getattr(escala, campo) for campo in DIAS]
    return dias_marcados[data.weekday()] if any(dias_marcados) else False


def inscricao_permite_dia(inscricao, data, feriados):
    dias_ate_primeiro_servico = getattr(inscricao, 'dias_ate_primeiro_servico', None)
    if dias_ate_primeiro_servico is None:
        dias_ate_primeiro_servico = 7
    if not inscricao.data_inicio or data < inscricao.data_inicio + timedelta(days=dias_ate_primeiro_servico):
        return False
    if inscricao.data_fim and data > inscricao.data_fim:
        return False

    tipo = tipo_dia(data, feriados)
    if inscricao.escala_a or inscricao.escala_b:
        if tipo == 'A' and not inscricao.escala_a:
            return False
        if tipo == 'B' and not inscricao.escala_b:
            return False

    dias_marcados = [getattr(inscricao, campo) for campo in DIAS]
    if any(dias_marcados) and not dias_marcados[data.weekday()]:
        return False
    return True


def _instante(data, hora):
    valor = datetime.combine(data, hora)
    return timezone.make_aware(valor) if timezone.is_aware(timezone.now()) else valor


class MotorPrevisao:
    def __init__(self, escala, data_inicio, data_fim):
        self.escala = escala
        self.data_inicio = data_inicio
        self.data_fim = data_fim
        # O histórico A/B pode recuar vários anos; os feriados antigos também
        # têm de manter a classificação B correta.
        self.feriados = set(FeriadosGlobal.objects.values_list('data', flat=True))
        self.inscricoes = list(PessoaVinculadaEscalasServico.objects.filter(
            escala_servico=escala,
            data_inicio__lte=data_fim,
        ).filter(
            Q(data_fim__isnull=True) | Q(data_fim__gte=data_inicio)
        ).select_related(
            'pessoa_vinculada',
            'pessoa_vinculada__user',
            'pessoa_vinculada__user__pessoa_vinculada_identificacao',
            'pessoa_vinculada__user__pessoa_vinculada_colocacao',
            'pessoa_vinculada__user__pessoa_vinculada_colocacao__subunidade',
            'pessoa_vinculada__user__pessoa_vinculada_carreira_qualificacao',
        ).order_by('pessoa_vinculada_id', '-data_inicio', '-pk'))
        self.inscricoes.sort(key=lambda item: (
            getattr(item.pessoa_vinculada.user.pessoa_vinculada_identificacao, 'codigo_antiguidade_relativa', None) is None,
            getattr(item.pessoa_vinculada.user.pessoa_vinculada_identificacao, 'codigo_antiguidade_relativa', 0) or 0,
        ))
        self.pessoas = {i.pessoa_vinculada_id: i.pessoa_vinculada for i in self.inscricoes if i.pessoa_vinculada_id}
        ids_inscricoes = [i.pk for i in self.inscricoes]
        ids_users = [p.user_id for p in self.pessoas.values()]
        self.dispensas = defaultdict(list)
        for item in PessoaVinculadaEscalasServicoDispensas.objects.filter(
            escalamento_id__in=ids_inscricoes,
            dispensa_data_inicio__lte=data_fim,
            dispensa_data_fim__gte=data_inicio - timedelta(days=100),
        ):
            self.dispensas[item.escalamento_id].append(item)
        self.situacoes = defaultdict(list)
        limite_inicio = _instante(data_inicio - timedelta(days=100), time(0, 0))
        limite_fim = _instante(data_fim + timedelta(days=2), time(23, 59, 59))
        for item in PessoaVinculadaSituacaoDiariaIndividual.objects.filter(
            user_id__in=ids_users, anulado=False,
            data_hora_inicio__lte=limite_fim,
            data_hora_fim__gte=limite_inicio,
        ):
            self.situacoes[item.user_id].append(item)

    def dias_servico(self):
        atual = self.data_inicio
        while atual <= self.data_fim:
            if escala_funciona_no_dia(self.escala, atual, self.feriados):
                yield atual
            atual += timedelta(days=1)

    def _indisponivel(self, inscricao, data):
        inicio_servico = _instante(data, time(9, 30))
        fim_servico = inicio_servico + timedelta(days=1)

        for dispensa in self.dispensas[inscricao.pk]:
            if dispensa.dispensa_data_inicio <= data <= dispensa.dispensa_data_fim:
                return True
            duracao = (dispensa.dispensa_data_fim - dispensa.dispensa_data_inicio).days + 1
            if duracao >= 180 and dispensa.dispensa_data_fim < data < dispensa.dispensa_data_fim + timedelta(days=7):
                return True

        for situacao in self.situacoes[inscricao.pessoa_vinculada.user_id]:
            # Intervalos que tocam o serviço também impedem a nomeação.
            if situacao.data_hora_inicio <= fim_servico and situacao.data_hora_fim >= inicio_servico:
                return True
            duracao = situacao.data_hora_fim - situacao.data_hora_inicio
            fim_data = timezone.localtime(situacao.data_hora_fim).date() if timezone.is_aware(situacao.data_hora_fim) else situacao.data_hora_fim.date()
            if duracao >= timedelta(days=180) and fim_data < data < fim_data + timedelta(days=7):
                return True
        return False

    def elegiveis(self, data):
        resultado = []
        for inscricao in self.inscricoes_ativas(data):
            pessoa_id = inscricao.pessoa_vinculada_id
            if inscricao_permite_dia(inscricao, data, self.feriados) and not self._indisponivel(inscricao, data):
                resultado.append(self.pessoas[pessoa_id])
        return resultado

    def inscricoes_ativas(self, data):
        """Última inscrição de cada pessoa que esteja ativa na data indicada."""
        ativas = {}
        for inscricao in self.inscricoes:
            if not inscricao.pessoa_vinculada_id or not inscricao.data_inicio:
                continue
            if inscricao.data_inicio > data:
                continue
            if inscricao.data_fim and inscricao.data_fim < data:
                continue
            atual = ativas.get(inscricao.pessoa_vinculada_id)
            if atual is None or inscricao.data_inicio > atual.data_inicio:
                ativas[inscricao.pessoa_vinculada_id] = inscricao
        return sorted(ativas.values(), key=lambda item: (
            getattr(item.pessoa_vinculada.user.pessoa_vinculada_identificacao, 'codigo_antiguidade_relativa', None) is None,
            getattr(item.pessoa_vinculada.user.pessoa_vinculada_identificacao, 'codigo_antiguidade_relativa', 0) or 0,
        ))

    def pessoas_inscritas(self, data):
        return [inscricao.pessoa_vinculada for inscricao in self.inscricoes_ativas(data)]

    def recalcular(self):
        historico = list(PessoaVinculadaEscalasServicoPrevisao.objects.filter(
            escala_servico=self.escala, data_servico__lt=self.data_inicio,
        ).filter(
            Q(validado=True) | Q(origem='MANUAL')
        ).exclude(efetivo=None).order_by('data_servico', 'indice'))
        nomeacoes = defaultdict(list)
        nomeacoes_por_tipo = {
            'A': defaultdict(list),
            'B': defaultdict(list),
        }
        for linha in historico:
            nomeacoes[linha.efetivo_id].append(linha.data_servico)
            nomeacoes_por_tipo[tipo_dia(linha.data_servico, self.feriados)][linha.efetivo_id].append(
                linha.data_servico
            )

        dias = list(self.dias_servico())
        linhas_por_dia = {}
        resultado = []

        def ultima_antes(pessoa_id, data, tipo):
            anteriores = [dia for dia in nomeacoes_por_tipo[tipo][pessoa_id] if dia < data]
            return max(anteriores) if anteriores else None

        def tem_servico_adjacente(pessoa_id, data):
            return any(abs((dia - data).days) == 1 for dia in nomeacoes[pessoa_id])

        def ordenar(candidatos, data, tipo):
            datas_inscricao_ativas = {
                item.pessoa_vinculada_id: item.data_inicio
                for item in self.inscricoes_ativas(data)
            }
            candidatos.sort(key=lambda pessoa: (
                ultima_antes(pessoa.pk, data, tipo) is not None,
                ultima_antes(pessoa.pk, data, tipo)
                or datas_inscricao_ativas.get(pessoa.pk)
                or data.min,
                getattr(
                    pessoa.user.pessoa_vinculada_identificacao,
                    'codigo_antiguidade_relativa',
                    None,
                ) is None,
                getattr(
                    pessoa.user.pessoa_vinculada_identificacao,
                    'codigo_antiguidade_relativa',
                    0,
                ) or 0,
            ))
            return candidatos

        with transaction.atomic():
            # Cria e saneia primeiro todas as linhas, para os dias B poderem ter
            # prioridade sobre os dias A anteriores e posteriores.
            for data in dias:
                elegiveis_ids = {p.pk for p in self.elegiveis(data)}
                linhas = []
                for indice in range(1, (self.escala.total_efetivo or 0) + 1):
                    linha, _ = PessoaVinculadaEscalasServicoPrevisao.objects.get_or_create(
                        escala_servico=self.escala, data_servico=data, indice=indice
                    )
                    if not linha.validado and linha.origem == 'MANUAL' and linha.efetivo_id not in elegiveis_ids:
                        linha.efetivo = None
                        linha.reserva = None
                        linha.pt_pd = ''
                        linha.efetivo_pt_pd = None
                        linha.origem = 'AUTOMATICA'
                        linha.save()
                    linhas.append(linha)
                linhas_por_dia[data] = linhas
                resultado.extend(linhas)

            # Regista âncoras validadas/manuais antes do planeamento automático.
            for data, linhas in linhas_por_dia.items():
                for linha in linhas:
                    if linha.efetivo_id and (linha.validado or linha.origem == 'MANUAL'):
                        nomeacoes[linha.efetivo_id].append(data)
                        nomeacoes_por_tipo[tipo_dia(data, self.feriados)][linha.efetivo_id].append(data)

            # Escala B primeiro; assim uma A nunca lhe retira a pessoa mais folgada.
            for tipo_planeado in ('B', 'A'):
                for data in dias:
                    if tipo_dia(data, self.feriados) != tipo_planeado:
                        continue
                    linhas = linhas_por_dia[data]
                    elegiveis = self.elegiveis(data)
                    ocupados = {
                        linha.efetivo_id for linha in linhas
                        if linha.efetivo_id and (linha.validado or linha.origem == 'MANUAL')
                    }
                    for linha in linhas:
                        if linha.validado or (linha.origem == 'MANUAL' and linha.efetivo_id):
                            continue
                        candidatos = [
                            pessoa for pessoa in elegiveis
                            if pessoa.pk not in ocupados
                            and not tem_servico_adjacente(pessoa.pk, data)
                        ]
                        ordenar(candidatos, data, tipo_planeado)
                        linha.efetivo = candidatos[0] if candidatos else None
                        linha.pt_pd = ''
                        linha.efetivo_pt_pd = None
                        linha.origem = 'AUTOMATICA'
                        linha.save()
                        if linha.efetivo_id:
                            ocupados.add(linha.efetivo_id)
                            nomeacoes[linha.efetivo_id].append(data)
                            nomeacoes_por_tipo[tipo_planeado][linha.efetivo_id].append(data)
        self._aplicar_trocas_persistentes(resultado)
        self._aplicar_reservas(resultado)
        return resultado

    def _aplicar_reservas(self, linhas):
        """Reserva normal: próximo efetivo previsto que esteja disponível."""
        linhas = sorted(
            {linha.pk: linha for linha in linhas}.values(),
            key=lambda linha: (linha.data_servico, linha.indice),
        )
        for posicao, linha in enumerate(linhas):
            if linha.validado or linha.pt_pd in ('PT', 'PD'):
                continue
            tipo_linha = tipo_dia(linha.data_servico, self.feriados)
            ids_disponiveis = {p.pk for p in self.elegiveis(linha.data_servico)}
            efetivo_atual_id = linha.efetivo_pt_pd_id if linha.pt_pd else linha.efetivo_id
            reserva_id = None
            for seguinte in linhas[posicao + 1:]:
                if seguinte.data_servico <= linha.data_servico:
                    continue
                if tipo_dia(seguinte.data_servico, self.feriados) != tipo_linha:
                    continue
                candidato_id = seguinte.efetivo_pt_pd_id if seguinte.pt_pd else seguinte.efetivo_id
                if candidato_id and candidato_id != efetivo_atual_id and candidato_id in ids_disponiveis:
                    reserva_id = candidato_id
                    break
            linha.reserva_id = reserva_id
            linha.save(update_fields=['reserva', 'atualizado_em'])

    def _aplicar_trocas_persistentes(self, linhas):
        """Reposiciona cadeias e materializa PT, destrocas e reservas."""
        linhas = sorted(
            {linha.pk: linha for linha in linhas}.values(),
            key=lambda linha: (linha.data_servico, linha.indice),
        )
        if not linhas:
            return

        trocas = list(PessoaVinculadaEscalasServicoPrevisaoTroca.objects.filter(
            escala_servico=self.escala,
        ).select_related(
            'previsao', 'titular_servico',
            'interveniente_origem', 'interveniente_substituto',
        ).order_by('previsao_id', 'ordem'))

        # Remove apenas marcações calculadas; escolhas históricas/manuais sem o
        # novo registo de troca continuam intactas.
        ids_com_troca = {troca.previsao_id for troca in trocas}
        for linha in linhas:
            if not linha.validado and linha.origem == 'AUTOMATICA' and linha.pk not in ids_com_troca:
                if linha.pt_pd:
                    linha.pt_pd = ''
                    linha.efetivo_pt_pd = None
                    linha.save(update_fields=['pt_pd', 'efetivo_pt_pd', 'atualizado_em'])

        cadeias = defaultdict(list)
        for troca in trocas:
            cadeias[troca.previsao_id].append(troca)

        destinos_usados = set()
        cadeias_posicionadas = []
        for previsao_id, cadeia in cadeias.items():
            atual = cadeia[0].previsao
            titular_id = cadeia[0].titular_servico_id
            destino = next((linha for linha in linhas if linha.pk == previsao_id), atual)
            if not destino.validado and destino.efetivo_id != titular_id:
                candidatos = [
                    linha for linha in linhas
                    if not linha.validado
                    and linha.efetivo_id == titular_id
                    and linha.pk not in destinos_usados
                    and linha.pk not in ids_com_troca
                ]
                if candidatos:
                    destino = min(candidatos, key=lambda linha: (
                        abs((linha.data_servico - atual.data_servico).days),
                        linha.data_servico,
                        linha.indice,
                    ))
                    PessoaVinculadaEscalasServicoPrevisaoTroca.objects.filter(
                        pk__in=[troca.pk for troca in cadeia]
                    ).update(previsao=destino)
                    for troca in cadeia:
                        troca.previsao = destino
            destinos_usados.add(destino.pk)
            cadeias_posicionadas.append((destino, cadeia))
        cadeias_posicionadas.sort(key=lambda item: (
            item[0].data_servico, item[0].indice,
        ))

        def reserva_para(linha, preferido_id, executor_id):
            """Prefere o titular nominal; usa a reserva normal se estiver impedido."""
            ids_disponiveis = {p.pk for p in self.elegiveis(linha.data_servico)}
            if preferido_id in ids_disponiveis and preferido_id != executor_id:
                return preferido_id
            tipo_linha = tipo_dia(linha.data_servico, self.feriados)
            for seguinte in linhas:
                if seguinte.data_servico <= linha.data_servico:
                    continue
                if tipo_dia(seguinte.data_servico, self.feriados) != tipo_linha:
                    continue
                candidato_id = seguinte.efetivo_id
                if candidato_id and candidato_id != executor_id and candidato_id in ids_disponiveis:
                    return candidato_id
            return None

        # Primeiro fixa o resultado final de cada cadeia no serviço de origem.
        for linha, cadeia in cadeias_posicionadas:
            if linha.validado or linha.efetivo_id != cadeia[0].titular_servico_id:
                continue
            ultimo = cadeia[-1]
            linha.pt_pd = 'PT'
            linha.efetivo_pt_pd_id = ultimo.interveniente_substituto_id
            # Na origem, o titular nominal mantém-se como reserva mesmo quando
            # a troca tem vários elos (A PT B PT C).
            linha.reserva_id = reserva_para(
                linha,
                cadeia[0].titular_servico_id,
                ultimo.interveniente_substituto_id,
            )
            linha.save(update_fields=['pt_pd', 'efetivo_pt_pd', 'reserva', 'atualizado_em'])

        # Cada elo cria a respetiva destroca na próxima nomeação do substituto.
        pd_usadas = set()
        for linha_origem, cadeia in cadeias_posicionadas:
            for troca in cadeia:
                candidatos = [
                    linha for linha in linhas
                    if not linha.validado
                    and linha.data_servico > linha_origem.data_servico
                    and linha.efetivo_id == troca.interveniente_substituto_id
                    and linha.pk not in pd_usadas
                ]
                if not candidatos:
                    continue
                destino = candidatos[0]
                cadeia_destino = cadeias.get(destino.pk, [])
                if cadeia_destino:
                    # Uma troca feita sobre uma PD começa em quem executaria
                    # essa PD, nunca no titular nominal da linha.
                    origem_cadeia_id = troca.interveniente_origem_id
                    for elo_destino in cadeia_destino:
                        if elo_destino.interveniente_origem_id != origem_cadeia_id:
                            elo_destino.interveniente_origem_id = origem_cadeia_id
                            elo_destino.save(update_fields=[
                                'interveniente_origem', 'atualizado_em',
                            ])
                        origem_cadeia_id = elo_destino.interveniente_substituto_id
                executor_id = (
                    cadeia_destino[-1].interveniente_substituto_id
                    if cadeia_destino else troca.interveniente_origem_id
                )
                destino.pt_pd = 'PD'
                destino.efetivo_pt_pd_id = executor_id
                # Na PD executa o interveniente original; o substituto, que é o
                # outro interveniente da troca, fica como reserva.
                destino.reserva_id = reserva_para(
                    destino,
                    destino.efetivo_id,
                    executor_id,
                )
                destino.save(update_fields=['pt_pd', 'efetivo_pt_pd', 'reserva', 'atualizado_em'])
                pd_usadas.add(destino.pk)


def pessoas_sem_referencia(escala):
    inscritas = PessoaVinculadaEscalasServico.objects.filter(
        escala_servico=escala, data_fim__isnull=True, pessoa_vinculada__isnull=False
    ).values_list('pessoa_vinculada_id', flat=True).distinct()
    com_servico = PessoaVinculadaEscalasServicoPrevisao.objects.filter(
        escala_servico=escala, validado=True, efetivo_id__in=inscritas
    ).values_list('efetivo_id', flat=True)
    return PessoaVinculadaEscalasServico.objects.filter(
        escala_servico=escala, pessoa_vinculada_id__in=set(inscritas) - set(com_servico)
    ).select_related(
        'pessoa_vinculada',
        'pessoa_vinculada__user__pessoa_vinculada_identificacao__posto_categoria_civil',
        'pessoa_vinculada__user__pessoa_vinculada_identificacao__forma_prestacao_servico',
        'pessoa_vinculada__user__pessoa_vinculada_carreira_qualificacao__arma_servico',
        'pessoa_vinculada__user__pessoa_vinculada_colocacao__subunidade',
    ).distinct()
