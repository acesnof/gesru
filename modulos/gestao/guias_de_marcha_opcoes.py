"""Opções das Guias de Marcha (novo sistema), copiadas das guias antigas (modulos/gestao/forms.py), que ficam só para consulta."""


VIA = (
    # No novo modelo: VM = Viatura Militar e VP = Viatura Própria (nas guias antigas eram VAM/VAP)
    ("VM", "VM - Viatura Militar"),
    ("VP", "VP - Viatura Própria"),
    ("Via Férrea", "Via Férrea"),
    ("Rodoviária", "Rodoviária"),
    ("Aérea", "Aérea"),
    ("Meios Próprios", "Meios Próprios"),
)


SUPORTA_CUSTOS = (
    ("- Outro -", "- Outro -"),
    ("E001/Chefe do Estado-Maior do Exército (CEME)", "E001/Chefe do Estado-Maior do Exército (CEME)"),
    ("E002/Vice-Chefe do Estado-Maior do Exército (VCEME)", "E002/Vice-Chefe do Estado-Maior do Exército (VCEME)"),
    ("E003/Ajudante-General do Exército (Cmd Pess)", "E003/Ajudante-General do Exército (Cmd Pess)"),
    ("E004/Comandante da Logística (Cmd Log)", "E004/Comandante da Logística (Cmd Log)"),
    ("E005/Diretor de Finanças (DFin)", "E005/Diretor de Finanças (DFin)"),
    ("E006/Comandante das Forças Terrestres (CFT)", "E006/Comandante das Forças Terrestres (CFT)"),
    ("E007/Presidente do Conselho Sup. de Disciplina do Exército", "E007/Presidente do Conselho Sup. de Disciplina do Exército"),
    ("E008/Inspetor Geral do Exército (IGE)", "E008/Inspetor Geral do Exército (IGE)"),
    ("E009/Comandante da Academia Militar (AM)", "E009/Comandante da Academia Militar (AM)"),
    ("E010/Diretor da Formação (DF)", "E010/Diretor da Formação (DF)"),
    ("E011/Diretor da Direção de Admin. de Recursos Humanos (DARH)", "E011/Diretor da Direção de Admin. de Recursos Humanos (DARH)"),
    ("E012/Chefe Rep. Pessoal Militar/Direção de Admin. de Rec. Humanos", "E012/Chefe Rep. Pessoal Militar/Direção de Admin. de Rec. Humanos"),
)


ATIVIDADE_PA = (
    ("- Outro -", "- Outro -"),
    ("A001/Movimentos Administrativos / Logísticos", "A001/Movimentos Administrativos / Logísticos"),
    ("A002/Cerimónias", "A002/Cerimónias"),
    ("A003/Reuniões de Comando", "A003/Reuniões de Comando"),
    ("A004/Reuniões Case", "A004/Reuniões Case"),
    ("A005/Inspeções / Creval", "A005/Inspeções / Creval"),
    ("A006/Relações Publicas", "A006/Relações Publicas"),
    ("A007/Escoltas", "A007/Escoltas"),
    ("A008/Atividades de Educação Física Militar", "A008/Atividades de Educação Física Militar"),
    ("A009/Realização Testes Linguísticos", "A009/Realização Testes Linguísticos"),
    ("A010/Apoio Às Populações - Anepc", "A010/Apoio Às Populações - Anepc"),
    ("A011/Apoio Às Populações - Icnf", "A011/Apoio Às Populações - Icnf"),
    ("A012/Apoio Às Populações - Frentes de Trabalho", "A012/Apoio Às Populações - Frentes de Trabalho"),
    ("A013/Apoio Às Populações - Municipios", "A013/Apoio Às Populações - Municipios"),
    ("A014/Exercício Nível Exército", "A014/Exercício Nível Exército"),
    ("A015/Exercício Nível Brigada", "A015/Exercício Nível Brigada"),
    ("A016/Exercício Nível Zm", "A016/Exercício Nível Zm"),
    ("A017/Exercício Nível Ueb e Uec Brig", "A017/Exercício Nível Ueb e Uec Brig"),
    ("A018/Exercícios de Âmbito Nacional - Outros", "A018/Exercícios de Âmbito Nacional - Outros"),
    ("A019/Exercícios Conjuntos e Combinados", "A019/Exercícios Conjuntos e Combinados"),
    ("A020/Exercícios Internacionais", "A020/Exercícios Internacionais"),
    ("A021/Plano de Missões Ao Estrangeiro", "A021/Plano de Missões Ao Estrangeiro"),
    ("A022/Mobilização e Convocação", "A022/Mobilização e Convocação"),
    ("A023/Curso Formação Praças", "A023/Curso Formação Praças"),
    ("A024/Curso Formação Sargentos", "A024/Curso Formação Sargentos"),
    ("A025/Curso Formação Oficiais", "A025/Curso Formação Oficiais"),
    ("A026/Curso Promoção a Cabo", "A026/Curso Promoção a Cabo"),
    ("A027/Curso Promoção a Sargento-Ajudante", "A027/Curso Promoção a Sargento-Ajudante"),
    ("A028/Curso Promoção a Sargento-Chefe", "A028/Curso Promoção a Sargento-Chefe"),
    ("A029/Curso Promoção a Capitão", "A029/Curso Promoção a Capitão"),
    ("A030/Curso Promoção a Oficial Superior", "A030/Curso Promoção a Oficial Superior"),
    ("A031/Curso de Estado-Maior (Capmt/ Cem-C)", "A031/Curso de Estado-Maior (Capmt/ Cem-C)"),
    ("A032/Curso de Promoção a Oficial General", "A032/Curso de Promoção a Oficial General"),
    ("A033/Cursos PFA - Oficiais", "A033/Cursos PFA - Oficiais"),
    ("A034/Cursos PFA - Sargentos", "A034/Cursos PFA - Sargentos"),
    ("A035/Cursos PFA - Praças", "A035/Cursos PFA - Praças"),
    ("A036/Cursos PFA - Civis", "A036/Cursos PFA - Civis"),
    ("A037/Cursos no Estrangeiro - Oficiais", "A037/Cursos no Estrangeiro - Oficiais"),
    ("A038/Cursos no Estrangeiro - Sargentos", "A038/Cursos no Estrangeiro - Sargentos"),
    ("A039/Cursos no Estrangeiro - Praças", "A039/Cursos no Estrangeiro - Praças"),
    ("A040/Cursos no Estrangeiro - Civis", "A040/Cursos no Estrangeiro - Civis"),
    ("A041/Hospitalização", "A041/Hospitalização"),
    ("A042/Desinfeção e Desinfestação", "A042/Desinfeção e Desinfestação"),
    ("A043/Higiene e Segurança Alimentar", "A043/Higiene e Segurança Alimentar"),
    ("A044/Veterinária", "A044/Veterinária"),
)


FUNCAO_DE_QUEM_ASSINA = (
    ("(j) O Comandante", "(j) O Comandante"),
    ("(j) O 2º Comandante", "(j) O 2º Comandante"),
    ("(j) O Comandante em exercício de funções", "(j) O Comandante em exercício de funções"),
    ("(j) O Comandante em suplência", "(j) O Comandante em suplência"),
    ("(j) O 2º Comandante em suplência", "(j) O 2º Comandante em suplência"),
)


DELEGACAO = (
    ("", ""),
    ("Por delegação do Comandante", "Por delegação do Comandante"),
)


POSTO_DE_QUEM_ASSINA = (
    ("Cor Tm (Engº)", "Cor Tm (Engº)"),
    ("Cor Tm", "Cor Tm"),
    ("TCor Tm (Engº)", "TCor Tm (Engº)"),
    ("TCor Tm", "TCor Tm"),
)
