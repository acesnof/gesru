import re
from datetime import date
from types import SimpleNamespace

from django.test import SimpleTestCase

from modulos.gestao.services import folha_matricula as fm


def _partir_em_blocos_sig(texto):
    """Simula o SIG: blocos de 72 caracteres juntos por um espaço (e espaços duplos colapsados)."""
    blocos = [texto[i:i + fm.TAMANHO_BLOCO_SIG] for i in range(0, len(texto), fm.TAMANHO_BLOCO_SIG)]
    return re.sub(r' {2,}', ' ', ' '.join(blocos)).strip()


ORIGINAL = (
    'Louvo a Soldado RV NIM 00220802 VÂNIA ISABEL OLIVEIRA FERREIRA porque ao longo de cerca de dezanove '
    'meses em que prestou serviço na Companhia de Comando e Serviços do Presídio Militar, revelou sempre muita '
    'dedicação, zelo, competência, disponibilidade e empenho permanente no cumprimento das tarefas de que foi '
    'incumbida. Colocada no Pelotão de Guarda e Segurança, cumpriu com particular eficácia as tarefas que lhe '
    'foram atribuídas no âmbito da sua especialidade de PE, quer no dispositivo de segurança e controlo prisional, '
    'quer nas diversas escoltas a reclusos em que participou.'
)


class LimpezaTextoSIGTests(SimpleTestCase):
    def test_reconstitui_palavras_partidas_pelos_blocos(self):
        partido = _partir_em_blocos_sig(ORIGINAL)
        self.assertNotEqual(partido, ORIGINAL)
        vocabulario = fm.vocabulario_de_textos([ORIGINAL], minimo=1)
        limpo, correcoes = fm.limpar_texto_sig(partido, vocabulario)
        self.assertEqual(limpo, ORIGINAL)
        self.assertGreater(correcoes, 0)

    def test_texto_sem_blocos_fica_igual(self):
        vocabulario = fm.vocabulario_de_textos([ORIGINAL], minimo=1)
        limpo, correcoes = fm.limpar_texto_sig(ORIGINAL, vocabulario)
        self.assertEqual(limpo, ORIGINAL)
        self.assertEqual(correcoes, 0)

    def test_aspas_duplicadas_e_espacos_junto_as_aspas(self):
        limpo, _ = fm.limpar_texto_sig('" Louvo no exercício ""RAIO 2019"" com mérito . "')
        self.assertEqual(limpo, '"Louvo no exercício "RAIO 2019" com mérito."')

    def test_juntar_linhas_mantem_hifen(self):
        self.assertEqual(fm.juntar_linhas(['é a Sargento-', 'Ajudante Vânia', 'Ferreira']), 'é a Sargento-Ajudante Vânia Ferreira')


class SeccaoLouvoresTests(SimpleTestCase):
    LINHAS = [
        'NIM: 00220802',
        'c. Louvores [SIG] - IT9012',
        'Última sincronização: 2026-10-26 10:32:01',
        'Tipo: Louvor Nacional Entidade: Capitão-de-mar-e-guerra/Coronel Data Publicação:24-07-2020',
        'Documento: OS Nº 141/24-07-2020/RI 13 Data Homologação:24-07-2020',
        'Texto: Cativação para Medalha:S Relevante SAMMFA:X',
        'Louvo a Primeiro Sargento pela lealdade',
        'Processado pela aplicação Portal Pessoal por 18365599 em 17-12-2026 12:11:27',
        'Pág. 7 de 9',
        'NIM: 00220802',
        'FOLHA',
        'c. Louvores [SIG] - IT9012',
        'e competência demonstradas.',
        'd. Referências Elogiosas e Menções Honrosas [SIG] - IT9012',
        'Tipo: Menção Honrosa Nacional Entidade: Contra-almirante/Major-general Data: 24-05-2010',
    ]

    def test_extrai_louvor_que_muda_de_pagina(self):
        louvores = fm.extrair_louvores(self.LINHAS)
        self.assertEqual(len(louvores), 1)
        louvor = louvores[0]
        self.assertEqual(louvor['texto'], 'Louvo a Primeiro Sargento pela lealdade e competência demonstradas.')
        self.assertEqual(louvor['data_publicacao'], date(2020, 7, 24))
        self.assertEqual(louvor['documento'], 'OS Nº 141/24-07-2020/RI 13')
        self.assertEqual(louvor['cativacao'], 'S')
        self.assertEqual(fm.nim_da_folha(self.LINHAS), '00220802')

    def test_pdf_invalido(self):
        with self.assertRaises(fm.FolhaMatriculaErro):
            fm.ler_linhas_pdf(b'nao e um pdf')


class CorrespondenciaTests(SimpleTestCase):
    ENTIDADES = [SimpleNamespace(pk=i, entidade=nome) for i, nome in enumerate(
        ['Secretário de Estado da Defesa Nacional / General', 'Tenente-General', 'Major-General',
         'Brigadeiro-General', 'Coronel', 'Tenente-Coronel', 'Major', 'Outros'], start=1)]

    def test_entidade_usa_posto_do_exercito(self):
        casos = {
            'Contra-almirante/Major-general': 'Major-General',
            'Comodoro/Brigadeiro-general': 'Brigadeiro-General',
            'Capitão-de-fragata/Tenente-coronel': 'Tenente-Coronel',
            'Capitão-tenente/Major': 'Major',
            'Almirante/General': 'Secretário de Estado da Defesa Nacional / General',
            'Vice-almirante/Tenente-general': 'Tenente-General',
        }
        for fm_entidade, esperado in casos.items():
            entidade, exata = fm.corresponder_entidade(fm_entidade, self.ENTIDADES)
            self.assertEqual(entidade.entidade, esperado)
            self.assertTrue(exata)
        entidade, exata = fm.corresponder_entidade('Guarda-marinha/Alferes', self.ENTIDADES)
        self.assertEqual(entidade.entidade, 'Outros')
        self.assertFalse(exata)

    def test_chave_ordem_servico(self):
        self.assertEqual(fm.chave_ordem_servico('OS Nº 141/24-07-2020/RI 13'), ('141', '2020'))
        self.assertEqual(fm.chave_ordem_servico('OS N.º151 DO CMDPESS DE 14-08-2024'), ('151', '2024'))
        self.assertEqual(fm.chave_ordem_servico('OS 70/2005'), ('70', '2005'))

    def test_duplicado_por_texto_com_palavras_partidas(self):
        existente = SimpleNamespace(data=date(2005, 9, 22), ordem_servico='OS 70', texto=_partir_em_blocos_sig(ORIGINAL))
        louvor = {'data_publicacao': date(2005, 9, 22), 'data_homologacao': None,
                  'documento': 'OS Nº 70/22-09-2005/PM', 'texto': ORIGINAL}
        self.assertEqual(fm.avaliar_duplicado(louvor, [existente])['estado'], 'existe')
        outro = SimpleNamespace(data=date(2019, 1, 1), ordem_servico='OS 5/2019', texto='Outro texto completamente diferente.')
        self.assertEqual(fm.avaliar_duplicado(louvor, [outro])['estado'], 'novo')


class FichaPessoalTests(SimpleTestCase):
    LINHAS = [
        'NIM: 01508298',
        'VI REGISTO DISCIPLINAR',
        'a. Condecorações',
        'Sargento-Ajudante Medalha de Mérito Militar - 4.ª classe 07.06.2018',
        'b. Louvores',
        'Data Entidade Rel. SIAMMFA ECOSF END/FND Campanha Combate Cmd Tropas',
        '15.07.2010 Coronel X X X',
        'Louvado pelo Comandante da EPT pela forma',
        'Data Entidade Rel. SIAMMFA ECOSF END/FND Campanha Combate Cmd Tropas',
        '17.12.2026 Página 5 de 12',
        'Reservado',
        'EXÉRCITO FOLHA DE MATRICULA',
        '01508298 SCH FILIPE MIGUEL DA COSTA OLIVEIRA DA',
        '05.06.2026 General X X X',
        'Louvo o 01508298 pela competência profissional. (Ordem de Serviço n.º 23 de',
        '05JUN26 do EMGFA)',
        'c. Menções Honrosas/Prémios',
        'Data Entidade',
        '26.03.2015 Coronel',
    ]

    def test_extrai_louvores_da_ficha_pessoal(self):
        self.assertEqual(fm.modelo_documento(self.LINHAS), fm.MODELO_FICHA_PESSOAL)
        louvores = fm.extrair_louvores(self.LINHAS)
        self.assertEqual(len(louvores), 2)
        self.assertEqual(louvores[0]['data_publicacao'], date(2010, 7, 15))
        self.assertEqual(louvores[0]['entidade_fm'], 'Coronel')
        self.assertEqual(louvores[0]['texto'], 'Louvado pelo Comandante da EPT pela forma')
        self.assertEqual(louvores[0]['documento'], '')
        self.assertEqual(louvores[1]['entidade_fm'], 'General')
        self.assertEqual(louvores[1]['documento'], 'Ordem de Serviço n.º 23 de 05JUN26 do EMGFA')
        self.assertEqual(louvores[1]['cativacao'], '')

    def test_ordem_servico_no_texto_usa_a_ultima(self):
        texto = 'blá (Transcrição da OS n.º 29/QGBrigInt/Cmd de 06Out16) (OS n.º 192 do RTm de 11Out16)'
        self.assertEqual(fm.ordem_servico_no_texto(texto), 'OS n.º 192 do RTm de 11Out16')
        self.assertEqual(fm.ordem_servico_no_texto('serviço ao longo de os 2 anos'), '')
