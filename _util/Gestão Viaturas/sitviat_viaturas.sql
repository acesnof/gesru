-- ============================================================================
-- Gestão de Viaturas — carga completa a partir do SITVIAT (RTm, Dez26)
-- Origem: SITVIAT_RTm_DEC26.xlsx (folha «SITVIAT (RTm)») + marca/modelo/lugares/combustível
--         deduzidos da nomenclatura do Exército e de fichas técnicas.
-- Executar no pgAdmin (Query Tool) depois da migração unidade.0078_gestao_viaturas.
--
-- Pode correr numa base vazia OU por cima da carga anterior:
--   * categorias, subcategorias e viaturas que faltem são criadas;
--   * nas viaturas que já existem (mesma matrícula) só são preenchidos os campos VAZIOS
--     (marca, modelo, lugares, combustível, NNA, atribuição, observações) — o que já foi
--     preenchido ou corrigido à mão na aplicação NÃO é alterado.
-- Atribuição: coluna ECOSF com 1 -> 'ECOSF'; coluna CF com 1 -> 'CF'; sem nenhum -> NULL.
-- Lugares: lotação indicada na própria nomenclatura (ex.: «AU TG 4 TON 19 IVECO» = 19).
-- Foto e Parque Auto ficam por preencher na aplicação.
-- ============================================================================

BEGIN;

-- 1) Categorias
INSERT INTO unidade_viaturacategoria (nome, ordem) VALUES

    ('Tácticas', 1),
    ('Especiais', 2),
    ('Administrativas', 3),
    ('Outros Equipamentos', 4)
ON CONFLICT (nome) DO NOTHING;

-- 2) Subcategorias
INSERT INTO unidade_viaturasubcategoria (categoria_id, nome, ordem)
SELECT c.id, v.nome, v.ordem
FROM (VALUES
    ('Tácticas', 'Tácticas Ligeiras', 1),
    ('Tácticas', 'Tácticas Médias', 2),
    ('Tácticas', 'Tácticas Pesadas', 3),
    ('Tácticas', 'Blindadas de Rodas', 4),
    ('Tácticas', 'Blindadas de Lagartas', 5),
    ('Especiais', 'Ambulâncias TT', 1),
    ('Especiais', 'Ambulâncias Citadinas', 2),
    ('Especiais', 'Tanques Água', 3),
    ('Especiais', 'Tanques Combustível', 4),
    ('Especiais', 'Pronto Socorro', 5),
    ('Especiais', 'Basculantes', 6),
    ('Especiais', 'Tractores', 7),
    ('Administrativas', 'Tipo A', 1),
    ('Administrativas', 'Tipo B', 2),
    ('Administrativas', 'Tipo C', 3),
    ('Administrativas', 'Tipo D', 4),
    ('Administrativas', 'Tipo E', 5),
    ('Outros Equipamentos', 'Atrelados de Cargas Gerais', 1),
    ('Outros Equipamentos', 'Atrelados Tanques de Água', 2),
    ('Outros Equipamentos', 'Atrelados Geradores', 3),
    ('Outros Equipamentos', 'Empilhadores', 4),
    ('Outros Equipamentos', 'Motociclos', 5),
    ('Outros Equipamentos', 'Outros', 6)
) AS v(categoria, nome, ordem)
JOIN unidade_viaturacategoria c ON c.nome = v.categoria
ON CONFLICT ON CONSTRAINT unidade_viatura_subcategoria_unica DO NOTHING;

-- 3) Viaturas (102)
INSERT INTO unidade_viatura (subcategoria_id, nna, nomenclatura, matricula, atribuicao, marca, modelo, lugares, combustivel, observacoes)
SELECT s.id, v.nna, v.nomenclatura, v.matricula, v.atribuicao, v.marca, v.modelo, v.lugares, v.combustivel, v.observacoes
FROM (VALUES
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223833', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO TM 4X4 MF/01', 'MX-17-48', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo (TM)', NULL::smallint, 'Gasóleo', 'Viat Cmdt Bat (Repetidor V/UHF);'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223833', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO TM 4X4 MF/01', 'MX-17-52', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo (TM)', NULL, 'Gasóleo', 'Modulo SIC-T Companhia (CCC1)'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-39', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'C/Equipamento GE (PA1100) ;Está com PAV'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-40', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'C/Equipamento GE (PA1100)'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-43', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'C/Equip GE (PA1100);'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-44', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'C/Equipamento GE (PA1100)'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-46', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'Viatura Serviço Geral'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-47', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'C/Equipamento GE (PA1100)'),
    ('Tácticas', 'Tácticas Ligeiras', '2320MD0223834', 'AU TG 0.25 T TOYOTA LAND CRUISER HZJ78L LONGO D 4X4 MF/01', 'MX-17-49', 'ECOSF', 'Toyota', 'Land Cruiser HZJ78L Longo', 11, 'Gasóleo', 'C/Equipamento GE (PA1100) baterias e espelho retrovisor'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-18-63', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', 'Transposte Geral.'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-19-52', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-19-53', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-19-55', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-19-56', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-19-61', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-26-34', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-26-36', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', 'Transporte Geral.'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223609', 'AU TG 2 TON 9 UNIMOG 4X4 MF/79-80-82-84 U 1300L', 'MX-26-43', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L', 9, 'Gasóleo', 'Transporte Geral'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223684', 'AU TG 1.5 T 11 IVECO D 4X4 MA/89 40.10 WM', 'MX-67-74', 'ECOSF', 'Iveco', '40.10 WM', 11, 'Gasóleo', 'Transporte Geral'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223684', 'AU TG 1.5 T 11 IVECO D 4X4 MA/89 40.10 WM', 'MX-57-79', 'ECOSF', 'Iveco', '40.10 WM', 11, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223684', 'AU TG 1.5 T 11 IVECO D 4X4 MA/89 40.10 WM', 'MX-46-53', 'ECOSF', 'Iveco', '40.10 WM', 11, 'Gasóleo', 'Transporte Geral'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223843', 'AUTO TG 1,9 TON IVECO 40.12 WM D 4X4 MA/03 C Combate a incendios', 'MX-22-01', 'ECOSF', 'Iveco', '40.12 WM (Combate a incêndios)', NULL, 'Gasóleo', 'Combate a incendios'),
    ('Tácticas', 'Tácticas Médias', '2320MD0223610', 'AU TG 2 TON 9 UNIMOG 4X4 MF/80-82-84 U 1300L C/G', 'MX-23-95', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L c/ guincho', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223610', 'AU TG 2 TON 9 UNIMOG 4X4 MF/80-82-84 U 1300L C/G', 'MX-26-30', 'ECOSF', 'Mercedes-Benz', 'Unimog U1300L c/ guincho', 9, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223841', 'AUTO TG 1,9 TON IVECO 40.12 WM D 4X4 MA/01 C/G', 'MX-14-03', 'ECOSF', 'Iveco', '40.12 WM c/ guincho', 11, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223841', 'AUTO TG 1,9 TON IVECO 40.12 WM D 4X4 MA/01 C/G', 'MX-14-10', 'ECOSF', 'Iveco', '40.12 WM c/ guincho', 11, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223841', 'AUTO TG 1,9 TON IVECO 40.12 WM D 4X4 MA/01 C/G', 'MX-14-21', 'ECOSF', 'Iveco', '40.12 WM c/ guincho', 11, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320MD0223841', 'AUTO TG 1,9 TON IVECO 40.12 WM D 4X4 MA/01 C/G', 'MX-22-45', 'ECOSF', 'Iveco', '40.12 WM c/ guincho', 11, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-82', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-83', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-84', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-85', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-86', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-88', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', 'UAGME'),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-90', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', 'AGUARDA PARTICIPAÇÃO DE ESPELHO RETROVISOR'),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-99', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-01', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-02', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-03', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-06', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-07', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-08', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-09', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-10', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-11', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-12', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-13', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-14', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-15', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-16', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-18', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-91', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', 'WCR55-25'),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-19', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-05', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-04', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-89', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Médias', '2320332203058', 'VT TG 5Ton MAN 18.440 6x6 M24', 'MX-90-83', 'ECOSF', 'MAN', 'TGS 18.440 6x6', NULL, 'Gasóleo', 'MAN a reparar-Direção desalinhada'),
    ('Tácticas', 'Tácticas Pesadas', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-98-92', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Pesadas', '2320332203039', 'VT TG 5Ton MAN 18.440 4x4 M24', 'MX-99-17', 'ECOSF', 'MAN', 'TGS 18.440 4x4', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Tácticas Pesadas', '2320MD0223706', 'AU TG 4 TON 19 IVECO 4X4 D MA/91 90.17 WM', 'MX-60-32', 'ECOSF', 'Iveco', '90.17 WM', 19, 'Gasóleo', 'Cabine PA2000 Pedido de reserva 1544/22 de 08/09/2022 S/R'),
    ('Tácticas', 'Tácticas Pesadas', '2320MD0380341', 'AU TG 4 TON 19 IVECO 4X4 D MA/91 90.17 WM', 'MX-60-58', 'ECOSF', 'Iveco', '90.17 WM', 19, 'Gasóleo', 'C/Cabina Modulo SIC-T (CCB2_TX) "Gerador INOP para reparar na uagme"'),
    ('Tácticas', 'Tácticas Pesadas', '2320MD0380341', 'AU TG 4 TON 19 IVECO 4X4 D MA/91 90.17 WM', 'MX-65-07', 'ECOSF', 'Iveco', '90.17 WM', 19, 'Gasóleo', 'C/ Cabine odulo SIC -T (CCC3) Gerador inop'),
    ('Tácticas', 'Tácticas Pesadas', '2320MD0380344', 'AU TG 4T 19 IVECO 4X4 MA/91-95-97 90.17WM C/GUINCHO', 'MX-60-15', 'ECOSF', 'Iveco', '90.17 WM c/ guincho', 19, 'Gasóleo', 'Sic-T (LMS) (CCC5/R.Link) manutençao'),
    ('Tácticas', 'Tácticas Pesadas', '2220MD0223697', 'AUTO TG 5TON 20 UNIMOG D 4X4 MA/91U 1750 L', 'MX-59-86', 'ECOSF', 'Mercedes-Benz', 'Unimog U1750L', 20, 'Gasóleo', 'C/Cabina Mod SIC-T (CCB1_Gestão)'),
    ('Tácticas', 'Tácticas Pesadas', '2220MD0223697', 'AUTO TG 5TON 20 UNIMOG D 4X4 MA/91U 1750 L', 'MX-60-04', 'ECOSF', 'Mercedes-Benz', 'Unimog U1750L', 20, 'Gasóleo', '(T100)SIC-T NA_TX_Brigada'),
    ('Tácticas', 'Tácticas Pesadas', '2220MD0223697', 'AUTO TG 5TON 20 UNIMOG D 4X4 MA/91U 1750 L', 'MX-60-05', 'ECOSF', 'Mercedes-Benz', 'Unimog U1750L', 20, 'Gasóleo', 'C/Cabina Modulo SIC-T (CCB1_TX) manutençao'),
    ('Tácticas', 'Blindadas de Rodas', '2355410002137', 'AUTO BLINDADO VBR PANDUR II 8X8 PONTO ACESSO RÁDIO', 'MX-90-40', 'ECOSF', 'Steyr (GDELS)', 'Pandur II 8x8 — Ponto de Acesso Rádio', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Blindadas de Rodas', '2355410002137', 'AUTO BLINDADO VBR PANDUR II 8X8 PONTO ACESSO RÁDIO', 'MX-90-41', 'ECOSF', 'Steyr (GDELS)', 'Pandur II 8x8 — Ponto de Acesso Rádio', NULL, 'Gasóleo', 'Aguarda montagem de pneus. Fixação do banco do condutor'),
    ('Tácticas', 'Blindadas de Rodas', '2355410002137', 'AUTO BLINDADO VBR PANDUR II 8X8 PONTO ACESSO RÁDIO', 'MX-90-42', 'ECOSF', 'Steyr (GDELS)', 'Pandur II 8x8 — Ponto de Acesso Rádio', NULL, 'Gasóleo', 'Fugas de oleo'),
    ('Tácticas', 'Blindadas de Rodas', '2355410002137', 'AUTO BLINDADO VBR PANDUR II 8X8 PONTO ACESSO RÁDIO', 'MX-90-43', 'ECOSF', 'Steyr (GDELS)', 'Pandur II 8x8 — Ponto de Acesso Rádio', NULL, 'Gasóleo', NULL),
    ('Tácticas', 'Blindadas de Rodas', '2355410002137', 'AUTO BLINDADO VBR PANDUR II 8X8 PONTO ACESSO RÁDIO', 'MX-90-44', 'ECOSF', 'Steyr (GDELS)', 'Pandur II 8x8 — Ponto de Acesso Rádio', NULL, 'Gasóleo', 'Aguarda montagem de pneus'),
    ('Tácticas', 'Blindadas de Rodas', '2355410002137', 'AUTO BLINDADO VBR PANDUR II 8X8 PONTO ACESSO RÁDIO', 'MX-90-45', 'ECOSF', 'Steyr (GDELS)', 'Pandur II 8x8 — Ponto de Acesso Rádio', NULL, 'Gasóleo', NULL),
    ('Especiais', 'Ambulâncias Citadinas', '2310MD0223229', 'AU MACA 2M RENAULT TRAFIC TB 2G D 4X2', 'MX-73-60', 'CF', 'Renault', 'Trafic (ambulância 2 macas)', NULL, 'Gasóleo', 'Não Equipada (a orçamentar)'),
    ('Especiais', 'Pronto Socorro', '2320MD0223762', 'VIATURA AUTO PRONTO SOCORRO IVECO D 4X4 M796 90.17WM', 'MX-65-54', NULL, 'Iveco', '90.17 WM (Pronto-socorro)', NULL, 'Gasóleo', 'Rerema 01/10/21'),
    ('Especiais', 'Basculantes', '3805MD0043505', 'VAGONETE BASCULANTE RODAS', 'MX-22-92', 'CF', NULL, 'Vagonete basculante de rodas', NULL, NULL, 'Embraiagem'),
    ('Administrativas', 'Tipo B', '231014601502', 'AUTO TP 5 PEUGEOT E-208 136 CV 4X2', 'MX-83-50', 'CF', 'Peugeot', 'e-208 136 cv', 5, 'Elétrico', 'Viatura do Exmo Cmdt'),
    ('Administrativas', 'Tipo C', '2310145495599', 'AUTO MISTO CITROEN BERLINGO CONFORT 4', 'MX-53-50', 'CF', 'Citroën', 'Berlingo Confort', 5, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo C', '2310263011766', 'AUTO TG 4 MITSUBISHI 4x4 L 200 CABINE DUPLA S/GUINCHO MF/08', 'MX-41-71', 'ECOSF', 'Mitsubishi', 'L200 Cabine Dupla', 4, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo C', '2310263011766', 'AUTO TG 4 MITSUBISHI 4x4 L 200 CABINE DUPLA S/GUINCHO MF/08', 'MX-44-78', 'ECOSF', 'Mitsubishi', 'L200 Cabine Dupla', 4, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo C', '2310263011766', 'AUTO TG 4 MITSUBISHI 4X4 L200 CABINE DUPLA S/GUINCHO MF/08', 'MX-45-91', 'CF', 'Mitsubishi', 'L200 Cabine Dupla', 4, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo C', '2320MD0223823', 'AUTO TG 3,3 TON 22 MERCEDES-BENZ D 4X2 M', 'MX-11-95', 'CF', 'Mercedes-Benz', NULL, 22, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo C', '2310MD0223245', 'AU TP 7 MERCEDES-BENZ D 4X2 MF/99 VITO 110 CV', 'MX-07-85', 'CF', 'Mercedes-Benz', 'Vito 110', 7, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo D', '2310MD0223174', 'AUTO TP 27 TOYOTA BB 32 L 4X2 MF/89-91', 'MX-45-72', 'CF', 'Toyota', 'Coaster BB32L', 27, 'Gasóleo', NULL),
    ('Administrativas', 'Tipo D', '2310MD0223250', 'AU TP 51 IVECO D 4X2 MF/00 391E 12.35 EURORIDER', 'MX-08-40', 'CF', 'Iveco', 'EuroRider 391E.12.35', 51, 'Gasóleo', 'Aguarda troca pneus'),
    ('Outros Equipamentos', 'Atrelados de Cargas Gerais', '2330MD0020829', 'ATR.1.5 TON OGME 2 MA/01', '739-M', 'ECOSF', 'OGME', 'Atrelado de carga 1,5 ton M/01', NULL, 'Sem motor', 'capota'),
    ('Outros Equipamentos', 'Atrelados de Cargas Gerais', '2330MD0020830', 'ATR.1.5 TON OGME 2 MA/02', '785-M', 'ECOSF', 'OGME', 'Atrelado de carga 1,5 ton M/02', NULL, 'Sem motor', 'capota'),
    ('Outros Equipamentos', 'Atrelados Tanques de Água', '2330MD0020713', 'ATR. TANQUE AGUA 950 L 2 M/56 EUA', '402-A', 'CF', NULL, 'Atrelado tanque de água 950 L M/56 (EUA)', NULL, 'Sem motor', 'Peças Museologicas estacionadas junto ao Bar Geral'),
    ('Outros Equipamentos', 'Atrelados Tanques de Água', '2330MD0020714', 'ATR. TANQUE AGUA 800 L 2 M/43', '3806-A', 'CF', NULL, 'Atrelado tanque de água 800 L M/43', NULL, 'Sem motor', 'Peças Museologicas estacionadas junto ao Bar Geral'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136694', 'ATR.GR.GER.1.5 TON 2X5KVA 220V/50HZ', '635-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, '10820-Oper 10849 - Oper emprestado ao RI14'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136694', 'ATR.GR.GER.1.5 TON 2X5KVA 220V/50HZ', '636-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, '10845-Oper 10844 - Oper Falta T4 Abril 2025'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136694', 'ATR.GR.GER.1.5 TON 2X5KVA 220V/50HZ', '647-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, '113418-Oper GESAN/8KVa'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136694', 'ATR.GR.GER.1.5 TON 2X5KVA 220V/50HZ', '656-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, '113421- Oper GESAN/8KVa'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136694', 'ATR.GR.GER.1.5 TON 2X5KVA 220V/50HZ', '667-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, NULL),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136698', 'GER.1.5 TON 2X5KVA 220V/50HZ', '700-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, 'Cedido a Coimbra-UnAp dsd 2021'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136698', 'GER.1.5 TON 2X5KVA 220V/50HZ', '669-M', 'ECOSF', NULL, 'Grupo gerador 2x5 kVA 220 V', NULL, NULL, 'Cedido a Coimbra-UnAp dsd 2021'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136546', 'ATR. GR.ELECT 1.5TON 2X7 KVA 220V', '3420-MG', 'ECOSF', NULL, 'Grupo gerador 2x7 kVA 220 V', NULL, NULL, '4800543-Oper. 4800544 - Oper.'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136546', 'ATR. GR.ELECT 1.5TON 2X7 KVA 220V', '3421-MG', 'ECOSF', NULL, 'Grupo gerador 2x7 kVA 220 V', NULL, NULL, '4800479- 4800480 -'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136673', 'ATR. GR.ELECT 2.5TON 15KVA 380/220V', '826-MG', 'ECOSF', NULL, 'Grupo gerador 15 kVA 380/220 V', NULL, NULL, 'Faz Parte da Composição do PA-2000 da GE ped. De Reserva 0772 de 04/04/2022 S/R'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115151883524', 'ATRELADO GRUPO ELECTROGENEO 10 KVA TELEGI, MOD T.A.S2008', '961-MG', 'ECOSF', 'Telegi', 'T.A.S2008 — grupo gerador 10 kVA', NULL, 'Gasóleo', 'GAR-T INOP T2 Abril 2025'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136637', 'ATRELADO GRUPO ELECTROGENEO 10 KVA LISTER/MECC ACTE (D)', '1807E', 'ECOSF', 'Lister / Mecc Alte', 'Grupo gerador 10 kVA', NULL, 'Gasóleo', 'Radiador furado'),
    ('Outros Equipamentos', 'Atrelados Geradores', '6115MD0136638', 'ATRELADO GRUPO ELECTROGENEO 10 KVA LISTER/MECC ACTE (D)', '1810E', 'ECOSF', 'Lister / Mecc Alte', 'Grupo gerador 10 kVA', NULL, 'Gasóleo', NULL),
    ('Outros Equipamentos', 'Empilhadores', '3930MD0044245', 'AUTO EMPILHADOR 3 TON 4000 MM M/DATSUN', 'MX-03-69', 'CF', 'Datsun', 'Empilhador 3 ton (elevação 4000 mm)', NULL, NULL, NULL)
) AS v(categoria, subcategoria, nna, nomenclatura, matricula, atribuicao, marca, modelo, lugares, combustivel, observacoes)
JOIN unidade_viaturacategoria c ON c.nome = v.categoria
JOIN unidade_viaturasubcategoria s ON s.categoria_id = c.id AND s.nome = v.subcategoria
ON CONFLICT (matricula) DO UPDATE SET
    nna         = COALESCE(NULLIF(unidade_viatura.nna, ''), EXCLUDED.nna),
    atribuicao  = COALESCE(NULLIF(unidade_viatura.atribuicao, ''), EXCLUDED.atribuicao),
    marca       = COALESCE(NULLIF(unidade_viatura.marca, ''), EXCLUDED.marca),
    modelo      = COALESCE(NULLIF(unidade_viatura.modelo, ''), EXCLUDED.modelo),
    lugares     = COALESCE(unidade_viatura.lugares, EXCLUDED.lugares),
    combustivel = COALESCE(NULLIF(unidade_viatura.combustivel, ''), EXCLUDED.combustivel),
    observacoes = COALESCE(NULLIF(unidade_viatura.observacoes, ''), EXCLUDED.observacoes);

COMMIT;

-- Verificação:
-- SELECT c.nome AS categoria, s.nome AS subcategoria, v.matricula, v.marca, v.modelo, v.lugares, v.combustivel, v.atribuicao
-- FROM unidade_viatura v JOIN unidade_viaturasubcategoria s ON s.id = v.subcategoria_id JOIN unidade_viaturacategoria c ON c.id = s.categoria_id
-- ORDER BY c.ordem, s.ordem, v.nna, v.matricula;
