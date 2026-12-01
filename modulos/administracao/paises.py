"""Países (ISO 3166-1 alfa-2) com o nome em português e a bandeira correspondente.

As bandeiras vêm do Inspinia 4.1 (static/templates/inspinia_410/assets/images/flags/<código>.svg),
todas no mesmo estilo e com o mesmo nome de ficheiro que o código do país.
"""

PASTA_BANDEIRAS = 'templates/inspinia_410/assets/images/flags/'

_PAISES = {
    'af': 'Afeganistão', 'za': 'África do Sul', 'ax': 'Alanda', 'al': 'Albânia', 'de': 'Alemanha',
    'ad': 'Andorra', 'ao': 'Angola', 'ai': 'Anguila', 'aq': 'Antártida', 'ag': 'Antígua e Barbuda',
    'sa': 'Arábia Saudita', 'dz': 'Argélia', 'ar': 'Argentina', 'am': 'Arménia', 'aw': 'Aruba',
    'au': 'Austrália', 'at': 'Áustria', 'az': 'Azerbaijão', 'bs': 'Baamas', 'bh': 'Barém',
    'bd': 'Bangladexe', 'bb': 'Barbados', 'be': 'Bélgica', 'bz': 'Belize', 'bj': 'Benim',
    'bm': 'Bermudas', 'by': 'Bielorrússia', 'bo': 'Bolívia', 'bq': 'Bonaire, Santo Eustáquio e Saba',
    'ba': 'Bósnia e Herzegovina', 'bw': 'Botsuana', 'bv': 'Ilha Bouvet', 'br': 'Brasil', 'bn': 'Brunei',
    'bg': 'Bulgária', 'bf': 'Burquina Faso', 'bi': 'Burúndi', 'bt': 'Butão', 'cv': 'Cabo Verde',
    'cm': 'Camarões', 'kh': 'Camboja', 'ca': 'Canadá', 'qa': 'Catar', 'kz': 'Cazaquistão',
    'td': 'Chade', 'cl': 'Chile', 'cn': 'China', 'cy': 'Chipre', 'va': 'Santa Sé (Vaticano)',
    'co': 'Colômbia', 'km': 'Comores', 'cg': 'Congo', 'cd': 'Congo (República Democrática)',
    'kp': 'Coreia do Norte', 'kr': 'Coreia do Sul', 'ci': 'Costa do Marfim', 'cr': 'Costa Rica',
    'hr': 'Croácia', 'cu': 'Cuba', 'cw': 'Curaçau', 'dk': 'Dinamarca', 'dj': 'Djibuti',
    'dm': 'Domínica', 'eg': 'Egito', 'sv': 'El Salvador', 'ae': 'Emirados Árabes Unidos',
    'ec': 'Equador', 'er': 'Eritreia', 'sk': 'Eslováquia', 'si': 'Eslovénia', 'es': 'Espanha',
    'us': 'Estados Unidos', 'ee': 'Estónia', 'sz': 'Essuatíni', 'et': 'Etiópia', 'fj': 'Fiji',
    'ph': 'Filipinas', 'fi': 'Finlândia', 'fr': 'França', 'ga': 'Gabão', 'gm': 'Gâmbia',
    'gh': 'Gana', 'ge': 'Geórgia', 'gs': 'Geórgia do Sul e Sandwich do Sul', 'gi': 'Gibraltar',
    'gd': 'Granada', 'gr': 'Grécia', 'gl': 'Gronelândia', 'gp': 'Guadalupe', 'gu': 'Guame',
    'gt': 'Guatemala', 'gg': 'Guernsey', 'gy': 'Guiana', 'gf': 'Guiana Francesa', 'gn': 'Guiné',
    'gq': 'Guiné Equatorial', 'gw': 'Guiné-Bissau', 'ht': 'Haiti', 'hm': 'Ilha Heard e Ilhas McDonald',
    'hn': 'Honduras', 'hk': 'Hong Kong', 'hu': 'Hungria', 'ye': 'Iémen', 'cx': 'Ilha do Natal',
    'im': 'Ilha de Man', 'nf': 'Ilha Norfolk', 'ky': 'Ilhas Caimão', 'cc': 'Ilhas Cocos (Keeling)',
    'ck': 'Ilhas Cook', 'fo': 'Ilhas Faroé', 'fk': 'Ilhas Malvinas', 'mp': 'Ilhas Marianas do Norte',
    'mh': 'Ilhas Marshall', 'um': 'Ilhas Menores Afastadas dos EUA', 'pn': 'Ilhas Pitcairn',
    'sb': 'Ilhas Salomão', 'tc': 'Ilhas Turcas e Caicos', 'vg': 'Ilhas Virgens Britânicas',
    'vi': 'Ilhas Virgens Americanas', 'in': 'Índia', 'id': 'Indonésia', 'ir': 'Irão', 'iq': 'Iraque',
    'ie': 'Irlanda', 'is': 'Islândia', 'il': 'Israel', 'it': 'Itália', 'jm': 'Jamaica', 'jp': 'Japão',
    'je': 'Jersey', 'jo': 'Jordânia', 'xk': 'Kosovo', 'kw': 'Kuwait', 'la': 'Laos', 'ls': 'Lesoto',
    'lv': 'Letónia', 'lb': 'Líbano', 'lr': 'Libéria', 'ly': 'Líbia', 'li': 'Listenstaine',
    'lt': 'Lituânia', 'lu': 'Luxemburgo', 'mo': 'Macau', 'mk': 'Macedónia do Norte', 'mg': 'Madagáscar',
    'my': 'Malásia', 'mw': 'Maláui', 'mv': 'Maldivas', 'ml': 'Mali', 'mt': 'Malta', 'ma': 'Marrocos',
    'mq': 'Martinica', 'mu': 'Maurícia', 'mr': 'Mauritânia', 'yt': 'Maiote', 'mx': 'México',
    'mm': 'Mianmar', 'fm': 'Micronésia', 'mz': 'Moçambique', 'md': 'Moldávia', 'mc': 'Mónaco',
    'mn': 'Mongólia', 'me': 'Montenegro', 'ms': 'Monserrate', 'na': 'Namíbia', 'nr': 'Nauru',
    'np': 'Nepal', 'ni': 'Nicarágua', 'ne': 'Níger', 'ng': 'Nigéria', 'nu': 'Niuê', 'no': 'Noruega',
    'nc': 'Nova Caledónia', 'nz': 'Nova Zelândia', 'om': 'Omã', 'nl': 'Países Baixos', 'pw': 'Palau',
    'ps': 'Palestina', 'pa': 'Panamá', 'pg': 'Papua-Nova Guiné', 'pk': 'Paquistão', 'py': 'Paraguai',
    'pe': 'Peru', 'pf': 'Polinésia Francesa', 'pl': 'Polónia', 'pr': 'Porto Rico', 'pt': 'Portugal',
    'ke': 'Quénia', 'kg': 'Quirguistão', 'ki': 'Quiribáti', 'gb': 'Reino Unido',
    'cf': 'República Centro-Africana', 'cz': 'Chéquia', 'do': 'República Dominicana', 're': 'Reunião',
    'ro': 'Roménia', 'rw': 'Ruanda', 'ru': 'Rússia', 'eh': 'Sara Ocidental', 'pm': 'São Pedro e Miquelão',
    'ws': 'Samoa', 'as': 'Samoa Americana', 'sm': 'São Marinho', 'sh': 'Santa Helena', 'lc': 'Santa Lúcia',
    'bl': 'São Bartolomeu', 'kn': 'São Cristóvão e Neves', 'mf': 'São Martinho (França)',
    'sx': 'São Martinho (Países Baixos)', 'st': 'São Tomé e Príncipe', 'vc': 'São Vicente e Granadinas',
    'sc': 'Seicheles', 'sn': 'Senegal', 'sl': 'Serra Leoa', 'rs': 'Sérvia', 'sg': 'Singapura',
    'sy': 'Síria', 'so': 'Somália', 'lk': 'Sri Lanca', 'sd': 'Sudão', 'ss': 'Sudão do Sul',
    'se': 'Suécia', 'ch': 'Suíça', 'sr': 'Suriname', 'sj': 'Svalbard e Jan Mayen', 'th': 'Tailândia',
    'tw': 'Taiwan', 'tj': 'Tajiquistão', 'tz': 'Tanzânia', 'io': 'Território Britânico do Oceano Índico',
    'tf': 'Territórios Austrais Franceses', 'tl': 'Timor-Leste', 'tg': 'Togo', 'tk': 'Toquelau',
    'to': 'Tonga', 'tt': 'Trindade e Tobago', 'tn': 'Tunísia', 'tm': 'Turquemenistão', 'tr': 'Turquia',
    'tv': 'Tuvalu', 'ua': 'Ucrânia', 'ug': 'Uganda', 'uy': 'Uruguai', 'uz': 'Usbequistão',
    'vu': 'Vanuatu', 've': 'Venezuela', 'vn': 'Vietname', 'wf': 'Wallis e Futuna', 'zm': 'Zâmbia',
    'zw': 'Zimbabué',
    # Organizações (bandeiras disponíveis no Inspinia)
    'eu': 'União Europeia', 'un': 'Nações Unidas',
}

PAISES = sorted(_PAISES.items(), key=lambda item: item[1].casefold().translate(str.maketrans('ÁÀÂÃÉÊÍÓÔÕÚÇ'.casefold(), 'AAAAEEIOOOUC'.casefold())))


def nome_pais(codigo):
    return _PAISES.get((codigo or '').lower(), '')


def bandeira_pais(codigo):
    """Caminho estático da bandeira (para usar com {% static %})."""
    return f'{PASTA_BANDEIRAS}{codigo.lower()}.svg' if codigo else ''
