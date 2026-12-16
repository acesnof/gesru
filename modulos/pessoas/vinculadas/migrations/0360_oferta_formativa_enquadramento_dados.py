"""Enquadramentos iniciais do Anuário e atribuição às ofertas formativas equivalentes aos cursos
do «ANUÁRIO 2024 SecForm» (comparação pela designação, ignorando o tipo de travessão e os espaços repetidos).
Uma oferta pode ter vários enquadramentos (ex.: a Promoção a Cabo está na Contínua e na Progressão na Carreira)."""
import re

from django.db import migrations


CONTINUA = 'Cursos de Formação Contínua'
INICIAL = 'Cursos de Formação Inicial'
PROGRESSAO = 'Cursos de Progressão na Carreira'

ENQUADRAMENTOS = (
    (1, CONTINUA),
    (2, INICIAL),
    (3, PROGRESSAO),
    (4, 'Outros'),
)

# Designação no GesRUD -> enquadramentos (curso equivalente no anuário de 2024 em comentário)
ATRIBUICOES = {
    'Curso IT-Essentials': (CONTINUA,),  # IT – Essentials
    'Curso de Configuração e Gestão do Sistema P/525': (CONTINUA,),  # Configuração e Gestão do Sistema P/PRC 525
    'Curso de Microsoft Office Specialist': (CONTINUA,),  # Microsoft Office Specialist
    'Curso Voice Over Internet Protocol': (CONTINUA,),  # CCNA – Voice Over Internet Protocol
    'Curso Fundamentos e Estrutura de Guerra Eletrónica': (CONTINUA,),
    'Curso de Material e Segurança Cripto': (CONTINUA,),  # Material e Segurança Cripto – Praças
    'Curso de Operação do Sistema P/525': (CONTINUA,),  # Operação do Sistema P/PRC 525
    'Curso Cisco Certified Network Associate - Routing & Switching': (CONTINUA,),
    'Curso Microsoft Technology Associate - Windows Server': (CONTINUA,),
    'Curso de Configuração e Gestão do Battlefield Managenemt System (BMS)': (CONTINUA,),
    'Curso Microsoft SharePoint': (CONTINUA,),
    'Curso de Operações de Guerra Eletrónica': (CONTINUA,),
    'Curso Cisco Certified Network Associate - Cybersecurity Operations': (CONTINUA,),
    'Curso de Instrução Complementar Específica de Transmissões - Praças': (INICIAL,),
    'Curso de Promoção a Cabo': (CONTINUA, PROGRESSAO),
}


def normalizar(texto):
    return re.sub(r'\s+', ' ', (texto or '').replace('–', '-').replace('—', '-')).strip().lower()


def criar(apps, schema_editor):
    Enquadramento = apps.get_model('vinculadas', 'OfertaFormativaEnquadramento')
    OfertaFormativa = apps.get_model('vinculadas', 'OfertaFormativa')
    enquadramentos = {nome: Enquadramento.objects.get_or_create(nome=nome, defaults={'ordem': ordem})[0]
                      for ordem, nome in ENQUADRAMENTOS}
    atribuicoes = {normalizar(designacao): nomes for designacao, nomes in ATRIBUICOES.items()}
    for oferta in OfertaFormativa.objects.all():
        nomes = atribuicoes.get(normalizar(oferta.designacao))
        if nomes and not oferta.enquadramentos.exists():
            oferta.enquadramentos.add(*(enquadramentos[nome] for nome in nomes))


class Migration(migrations.Migration):

    dependencies = [
        ('vinculadas', '0359_oferta_formativa_enquadramento'),
    ]

    operations = [
        migrations.RunPython(criar, migrations.RunPython.noop),
    ]
