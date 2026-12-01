-- Carga inicial do PGMUn a partir do Anexo A da NEP 4.06.
-- Executar o ficheiro completo no Query Tool do pgAdmin.
-- * = periodicidade anual proposta, pois a NEP não especifica frequência.
-- «Utentes» representa a responsabilidade genérica prevista na NEP.
-- A Sec Logística fica como responsável por coordenar a intervenção externa.

BEGIN;

-- Os catálogos e os planos não têm chaves únicas para estes nomes.
-- O bloqueio impede escritas concorrentes entre a verificação e a inserção.
LOCK TABLE public.unidade_matrizgut,
           public.unidade_pgmunatribuicoes,
           public.unidade_pgmunequipamentos,
           public.unidade_pgmunniveiscomprometimento,
           public.unidade_pgmunperiodicidades,
           public.unidade_planogeralmanutencaounidade
IN SHARE ROW EXCLUSIVE MODE;

INSERT INTO public.unidade_pgmunatribuicoes (nome)
SELECT 'Utentes'
WHERE NOT EXISTS (
    SELECT 1 FROM public.unidade_pgmunatribuicoes WHERE nome = 'Utentes'
);

CREATE TEMP TABLE pgmun_nep_406 (
    referencia text PRIMARY KEY,
    equipamento text NOT NULL,
    designacao varchar(255) NOT NULL,
    periodicidade text NOT NULL,
    atribuicao text NOT NULL,
    UNIQUE (equipamento, designacao)
) ON COMMIT DROP;

INSERT INTO pgmun_nep_406 VALUES
    -- 1. Edifícios
    ('1.a.1', 'Edifícios', 'Limpeza de telhados', 'Anual', 'Utentes'),
    ('1.a.2', 'Edifícios', 'Limpeza e reparação de algerozes e caleiras', 'Anual', 'Utentes'),
    ('1.a.3', 'Edifícios', 'Limpeza e reparação de tubos de ventilação', 'Anual', 'Utentes'),
    ('1.b.1', 'Edifícios', 'Limpeza, pintura e reparação de paredes exteriores', 'Anual', 'Utentes'),
    ('1.b.2', 'Edifícios', 'Limpeza de caixilharias exteriores', 'Anual', 'Utentes'),
    ('1.b.3', 'Edifícios', 'Reparação ou substituição de ferragens exteriores', 'Anual', 'Utentes'),
    ('1.b.4', 'Edifícios', 'Manutenção de estores', 'Anual', 'Utentes'),
    ('1.c.1', 'Edifícios', 'Limpeza e pintura de paredes interiores e tetos', 'Anual', 'Utentes'),
    ('1.c.2', 'Edifícios', 'Limpeza e manutenção de pavimentos interiores', 'Anual', 'Utentes'),
    ('1.c.3', 'Edifícios', 'Limpeza e manutenção de portas e ferragens interiores', 'Anual', 'Utentes'),
    ('1.d', 'Distribuição de Águas', 'Limpeza dos troços visíveis ou acessíveis das canalizações interiores de água', 'Anual', 'Utentes'),
    ('1.e', 'Saneamento', 'Limpeza de sifões, ralos e caixas de visita das redes interiores de esgotos', 'Anual', 'Utentes'),
    ('1.f.1', 'Edifícios', 'Manutenção de autoclismos', 'Mensal', 'Utentes'),
    ('1.f.2', 'Edifícios', 'Substituição de chuveiros e ralos', 'Mensal', 'Utentes'),
    ('1.f.3', 'Edifícios', 'Reparação de lavatórios', 'Mensal', 'Utentes'),
    ('1.f.4', 'Edifícios', 'Substituição de louças sanitárias danificadas', 'Mensal', 'Utentes'),
    ('1.g.1', 'Sistemas elétricos', 'Reparação de interruptores e tomadas', 'Anual', 'CCS'), -- *
    ('1.g.2', 'Sistemas elétricos', 'Substituição de lâmpadas e armaduras', 'Anual', 'CCS'), -- *
    ('1.g.3', 'Sistemas elétricos', 'Pequenas reparações em circuitos elétricos interiores', 'Anual', 'CCS'), -- *
    ('1.h', 'Equipamentos mecânicos', 'Limpeza de aparelhos de ar condicionado', 'Anual', 'CCS'),
    ('1.i', 'Prevenção Incêndios', 'Manutenção de extintores', 'Anual', 'Utentes'),

    -- 2. Redes exteriores de água
    ('2.a', 'Distribuição de Águas', 'Limpeza e manutenção das caixas da rede exterior de água', 'Anual', 'CCS'), -- *
    ('2.b', 'Distribuição de Águas', 'Manutenção dos depósitos e do sistema de bombagem da rede exterior de água', 'Anual', 'CCS'), -- *

    -- 3. Redes exteriores de esgotos
    ('3.a', 'Saneamento', 'Limpeza das caixas de visita da rede exterior de esgotos', 'Anual', 'Utentes'), -- *
    ('3.b', 'Saneamento', 'Limpeza do separador de hidrocarbonetos por empresa especializada', 'Anual', 'Sec Logística'), -- *

    -- 4. Arranjos exteriores
    ('4.a.1', 'Arruamentos', 'Limpeza de passeios e arruamentos', 'Anual', 'Utentes'), -- *
    ('4.a.2', 'Águas Pluviais', 'Limpeza de sumidouros', 'Anual', 'Utentes'), -- *
    ('4.b.1', 'Arruamentos', 'Conservação de paradas e vedações', 'Anual', 'Utentes'), -- *
    ('4.b.2', 'Áreas verdes', 'Conservação de taludes, zonas ajardinadas e arborização', 'Anual', 'Utentes'), -- *
    ('4.c', 'Arruamentos', 'Manutenção de portões e acessos', 'Anual', 'Utentes'); -- *

DO $$
DECLARE
    erro record;
BEGIN
    SELECT v.componente, v.nome, v.total INTO erro
    FROM (
        SELECT 'Equipamento' AS componente, n.nome, count(e.id) AS total
        FROM (SELECT DISTINCT equipamento AS nome FROM pgmun_nep_406) n
        LEFT JOIN public.unidade_pgmunequipamentos e USING (nome)
        GROUP BY n.nome
        UNION ALL
        SELECT 'Atribuição', n.nome, count(a.id)
        FROM (SELECT DISTINCT atribuicao AS nome FROM pgmun_nep_406) n
        LEFT JOIN public.unidade_pgmunatribuicoes a USING (nome)
        GROUP BY n.nome
        UNION ALL
        SELECT 'Periodicidade', n.nome, count(p.id)
        FROM (VALUES ('Anual', 1), ('Mensal', 12)) n(nome, repeticoes)
        LEFT JOIN public.unidade_pgmunperiodicidades p
            ON p.nome = n.nome AND p.repeticoes_por_ano = n.repeticoes
        GROUP BY n.nome
        UNION ALL
        SELECT 'Nível', 'Nível 2 (Preventiva Simples)', count(*)
        FROM public.unidade_pgmunniveiscomprometimento
        WHERE nome = 'Nível 2 (Preventiva Simples)'
        UNION ALL
        SELECT 'Criticidade', '2 x 2 x 2 (8)', count(*)
        FROM public.unidade_matrizgut
        WHERE gravidade = 2 AND urgencia = 2 AND tendencia = 2 AND pontuacao_gut = 8
    ) v
    WHERE v.total <> 1
    LIMIT 1;

    IF FOUND THEN
        RAISE EXCEPTION 'Esperava um registo para % «%», encontrei %.',
            erro.componente, erro.nome, erro.total;
    END IF;
END
$$;

WITH inseridos AS (
    INSERT INTO public.unidade_planogeralmanutencaounidade (
        equipamento_id, designacao, imagem, periodicidade_id, criticidade_id,
        nivel_comprometimento_id, atribuicao_id, inativo, data_inativo
    )
    SELECT e.id, origem.designacao, NULL, p.id, g.id, n.id, a.id, FALSE, NULL
    FROM pgmun_nep_406 origem
    JOIN public.unidade_pgmunequipamentos e ON e.nome = origem.equipamento
    JOIN public.unidade_pgmunatribuicoes a ON a.nome = origem.atribuicao
    JOIN public.unidade_pgmunperiodicidades p
        ON p.nome = origem.periodicidade
        AND p.repeticoes_por_ano = CASE origem.periodicidade WHEN 'Mensal' THEN 12 ELSE 1 END
    JOIN public.unidade_pgmunniveiscomprometimento n ON n.nome = 'Nível 2 (Preventiva Simples)'
    JOIN public.unidade_matrizgut g
        ON g.gravidade = 2 AND g.urgencia = 2 AND g.tendencia = 2 AND g.pontuacao_gut = 8
    WHERE NOT EXISTS (
        SELECT 1
        FROM public.unidade_planogeralmanutencaounidade existente
        WHERE existente.equipamento_id = e.id
          AND existente.designacao = origem.designacao
    )
    ORDER BY origem.referencia
    RETURNING id
)
SELECT total.planos_previstos,
       novos.planos_inseridos,
       total.planos_previstos - novos.planos_inseridos AS planos_ja_existentes
FROM (SELECT count(*) AS planos_previstos FROM pgmun_nep_406) total
CROSS JOIN (SELECT count(*) AS planos_inseridos FROM inseridos) novos;

COMMIT;
