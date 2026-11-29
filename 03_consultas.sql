-- 
-- Projeto de Banco de Dados I - Inadimplência no crédito brasileiro
-- Consultas sobre o banco scr_inadimplencia (SQLite)
--
--
-- Taxa de inadimplência = carteira_inadimplencia / carteira_ativa (em %).
-- A taxa de um grupo é sempre calculada somando as carteiras do grupo e só
-- depois dividindo (e não pela média das taxas de cada linha).
--
-- Como executar: abra scr_inadimplencia.db no "DB Browser for SQLite"
-- (ou use o terminal: sqlite3 banco_de_dados/scr_inadimplencia.db) e rode
-- uma consulta por vez.
-- 


-- 
-- PERGUNTA 1: Como os indicadores de inadimplência variam ao longo do
-- tempo entre as diferentes modalidades de crédito?
--

-- 1.1 Taxa de inadimplência por modalidade e mês
SELECT
    p.data_base                                   AS mes,
    m.nome                                        AS modalidade,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN periodo       p  ON p.id  = c.periodo_id
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
GROUP BY p.data_base, m.nome
ORDER BY m.nome, p.data_base;

-- 1.2 Mesma informação em formato de tabela (uma coluna por mês)
SELECT
    m.nome AS modalidade,
    ROUND(100.0 * SUM(CASE WHEN p.mes = 1  THEN c.carteira_inadimplencia END) / NULLIF(SUM(CASE WHEN p.mes = 1  THEN c.carteira_ativa END), 0), 2) AS jan,
    ROUND(100.0 * SUM(CASE WHEN p.mes = 3  THEN c.carteira_inadimplencia END) / NULLIF(SUM(CASE WHEN p.mes = 3  THEN c.carteira_ativa END), 0), 2) AS mar,
    ROUND(100.0 * SUM(CASE WHEN p.mes = 6  THEN c.carteira_inadimplencia END) / NULLIF(SUM(CASE WHEN p.mes = 6  THEN c.carteira_ativa END), 0), 2) AS jun,
    ROUND(100.0 * SUM(CASE WHEN p.mes = 9  THEN c.carteira_inadimplencia END) / NULLIF(SUM(CASE WHEN p.mes = 9  THEN c.carteira_ativa END), 0), 2) AS set_,
    ROUND(100.0 * SUM(CASE WHEN p.mes = 12 THEN c.carteira_inadimplencia END) / NULLIF(SUM(CASE WHEN p.mes = 12 THEN c.carteira_ativa END), 0), 2) AS dez
FROM carteira c
JOIN periodo       p  ON p.id  = c.periodo_id
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
GROUP BY m.nome
ORDER BY dez DESC;

-- 1.3 Variação da taxa entre o primeiro e o último mês, por modalidade
--     (em pontos percentuais), da que mais subiu para a que mais caiu
WITH taxa AS (
    SELECT m.nome AS modalidade, p.data_base,
           100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0) AS taxa
    FROM carteira c
    JOIN periodo       p  ON p.id  = c.periodo_id
    JOIN submodalidade sm ON sm.id = c.submodalidade_id
    JOIN modalidade    m  ON m.id  = sm.modalidade_id
    GROUP BY m.nome, p.data_base
)
SELECT
    ini.modalidade,
    ROUND(ini.taxa, 2)            AS taxa_primeiro_mes,
    ROUND(fim.taxa, 2)            AS taxa_ultimo_mes,
    ROUND(fim.taxa - ini.taxa, 2) AS variacao_pontos_percentuais
FROM taxa ini
JOIN taxa fim ON fim.modalidade = ini.modalidade
WHERE ini.data_base = (SELECT MIN(data_base) FROM periodo)
  AND fim.data_base = (SELECT MAX(data_base) FROM periodo)
ORDER BY variacao_pontos_percentuais DESC;


-- 
-- PERGUNTA 2: Como o volume da carteira de crédito e os valores
-- inadimplidos se comportam ao longo do tempo entre as diferentes
-- modalidades de crédito?
-- 

-- 2.1 Carteira ativa, carteira vencida e inadimplência (em R$ bilhões)
--     por modalidade e mês
SELECT
    p.data_base                                   AS mes,
    m.nome                                        AS modalidade,
    ROUND(SUM(c.carteira_ativa)          / 1e9, 2) AS carteira_ativa_bi,
    ROUND(SUM(c.carteira_vencida)        / 1e9, 2) AS carteira_vencida_bi,
    ROUND(SUM(c.carteira_inadimplencia)  / 1e9, 2) AS inadimplencia_bi,
    ROUND(SUM(c.ativo_problematico)      / 1e9, 2) AS ativo_problematico_bi
FROM carteira c
JOIN periodo       p  ON p.id  = c.periodo_id
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
GROUP BY p.data_base, m.nome
ORDER BY m.nome, p.data_base;

-- 2.2 Total do sistema por mês, com a variação em relação ao mês anterior
SELECT
    mes,
    carteira_ativa_bi,
    inadimplencia_bi,
    taxa_pct,
    ROUND(carteira_ativa_bi - LAG(carteira_ativa_bi) OVER (ORDER BY mes), 2) AS var_carteira_bi,
    ROUND(inadimplencia_bi  - LAG(inadimplencia_bi)  OVER (ORDER BY mes), 2) AS var_inadimplencia_bi,
    ROUND(taxa_pct          - LAG(taxa_pct)          OVER (ORDER BY mes), 2) AS var_taxa_pp
FROM (
    SELECT
        p.data_base                                   AS mes,
        ROUND(SUM(c.carteira_ativa) / 1e9, 2)         AS carteira_ativa_bi,
        ROUND(SUM(c.carteira_inadimplencia) / 1e9, 2) AS inadimplencia_bi,
        ROUND(100.0 * SUM(c.carteira_inadimplencia) / SUM(c.carteira_ativa), 2) AS taxa_pct
    FROM carteira c
    JOIN periodo p ON p.id = c.periodo_id
    GROUP BY p.data_base
)
ORDER BY mes;

-- 2.3 Participação de cada modalidade na carteira ativa e na inadimplência
--     do último mês (quanto pesa no volume x quanto pesa no problema)
WITH ultimo AS (
    SELECT m.nome AS modalidade,
           SUM(c.carteira_ativa)         AS ativa,
           SUM(c.carteira_inadimplencia) AS inad
    FROM carteira c
    JOIN submodalidade sm ON sm.id = c.submodalidade_id
    JOIN modalidade    m  ON m.id  = sm.modalidade_id
    WHERE c.periodo_id = (SELECT id FROM periodo ORDER BY data_base DESC LIMIT 1)
    GROUP BY m.nome
)
SELECT
    modalidade,
    ROUND(100.0 * ativa / (SELECT SUM(ativa) FROM ultimo), 2) AS pct_da_carteira_ativa,
    ROUND(100.0 * inad  / (SELECT SUM(inad)  FROM ultimo), 2) AS pct_da_inadimplencia
FROM ultimo
ORDER BY pct_da_inadimplencia DESC;


-- 
-- OUTROS RECORTES (tipo de cliente, estado, porte)
-- 

-- 3.1 Pessoa física x pessoa jurídica, por mês
SELECT
    p.data_base AS mes,
    t.sigla     AS tipo_cliente,
    ROUND(SUM(c.carteira_ativa) / 1e9, 2)         AS carteira_ativa_bi,
    ROUND(SUM(c.carteira_inadimplencia) / 1e9, 2) AS inadimplencia_bi,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN periodo      p ON p.id = c.periodo_id
JOIN tipo_cliente t ON t.id = c.tipo_cliente_id
GROUP BY p.data_base, t.sigla
ORDER BY t.sigla, p.data_base;

-- 3.2 Ranking dos estados no último mês
SELECT
    u.sigla AS uf,
    ROUND(SUM(c.carteira_ativa) / 1e9, 2)         AS carteira_ativa_bi,
    ROUND(SUM(c.carteira_inadimplencia) / 1e9, 2) AS inadimplencia_bi,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN uf u ON u.id = c.uf_id
WHERE c.periodo_id = (SELECT id FROM periodo ORDER BY data_base DESC LIMIT 1)
GROUP BY u.sigla
ORDER BY taxa_inadimplencia_pct DESC;

-- 3.3 Modalidade x tipo de cliente (todo o período)
SELECT
    m.nome  AS modalidade,
    t.sigla AS tipo_cliente,
    ROUND(SUM(c.carteira_ativa) / 1e9, 2) AS carteira_ativa_bi,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
JOIN tipo_cliente  t  ON t.id  = c.tipo_cliente_id
GROUP BY m.nome, t.sigla
ORDER BY m.nome, t.sigla;

-- 3.4 Submodalidades com maior taxa no último mês
--     (só as que têm carteira ativa acima de R$ 1 bilhão, para evitar casos pequenos)
SELECT
    m.nome  AS modalidade,
    sm.nome AS submodalidade,
    ROUND(SUM(c.carteira_ativa) / 1e9, 2) AS carteira_ativa_bi,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
WHERE c.periodo_id = (SELECT id FROM periodo ORDER BY data_base DESC LIMIT 1)
GROUP BY m.nome, sm.nome
HAVING SUM(c.carteira_ativa) > 1e9
ORDER BY taxa_inadimplencia_pct DESC
LIMIT 10;

-- 3.5 Taxa por porte e tipo de cliente (todo o período)
--     (para PJ o porte é Micro/Pequeno/Médio/Grande; para PF são faixas de renda)
SELECT
    t.sigla AS tipo_cliente,
    po.nome AS porte,
    ROUND(SUM(c.carteira_ativa) / 1e9, 2) AS carteira_ativa_bi,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN tipo_cliente t  ON t.id  = c.tipo_cliente_id
JOIN porte        po ON po.id = c.porte_id
GROUP BY t.sigla, po.nome
ORDER BY t.sigla, taxa_inadimplencia_pct DESC;


-- 
-- CONFERÊNCIAS DE QUALIDADE

-- 4.1 Registros por mês (confere a carga)
SELECT p.data_base AS mes, COUNT(*) AS registros
FROM carteira c
JOIN periodo p ON p.id = c.periodo_id
GROUP BY p.data_base
ORDER BY p.data_base;

-- 4.2 Registros com número de operações não informado (-1 no CSV, NULL no banco)
SELECT
    COUNT(*)                                                        AS registros_sem_numero_operacoes,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM carteira), 2)    AS pct_dos_registros,
    ROUND(100.0 * SUM(carteira_ativa) / (SELECT SUM(carteira_ativa) FROM carteira), 2) AS pct_da_carteira_ativa
FROM carteira
WHERE numero_operacoes IS NULL;

-- 4.3 Regras de consistência dos valores
--     As duas primeiras colunas devem ser 0 (valem para todos os registros).
--     A terceira tem pouquíssimas exceções que vêm da própria fonte
--     (81 linhas de 3.764.967, ou 0,002%): vale citar no relatório.
SELECT
    SUM(CASE WHEN ABS(carteira_ativa - (carteira_a_vencer + carteira_vencida)) > 0.05 THEN 1 ELSE 0 END) AS ativa_diferente_de_a_vencer_mais_vencida,
    SUM(CASE WHEN carteira_inadimplencia < vencido_acima_de_90_dias - 0.05             THEN 1 ELSE 0 END) AS inadimplencia_menor_que_vencido_acima_90,
    SUM(CASE WHEN ativo_problematico < carteira_inadimplencia - 0.05                    THEN 1 ELSE 0 END) AS excecoes_ativo_problematico_menor_que_inadimplencia
FROM carteira;
