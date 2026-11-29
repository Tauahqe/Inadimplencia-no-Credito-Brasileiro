--
-- Projeto de Banco de Dados I - Inadimplência no crédito brasileiro
-- Banco: scr_inadimplencia (SQLite)
-- Fonte: SCR.data (Banco Central do Brasil), arquivos mensais de 2025
--

--
-- Modelo: esquema estrela normalizado.
--   * Tabela de fatos:  carteira (1 linha por registro do CSV)
--   * Dimensões:        periodo, uf, segmento, tipo_cliente, cnae_ocupacao,
--                       porte, modalidade, submodalidade, origem, indexador
--
-- Quem executa este arquivo é o 02_importar_dados.py. Ele roda a parte
-- ANTES da marca "@@INDICES@@" para criar as tabelas, carrega os dados e só
-- depois roda a parte DEPOIS da marca, porque criar índices com a tabela
-- já cheia é bem mais rápido do que inserir com os índices existindo.
-

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------
-- Dimensões
-- ---------------------------------------------------------------------
CREATE TABLE periodo (
    id        INTEGER PRIMARY KEY,
    data_base TEXT    NOT NULL UNIQUE,                       -- 'AAAA-MM-DD' (data de referência do arquivo)
    ano       INTEGER NOT NULL,
    mes       INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12)
);

CREATE TABLE uf (
    id    INTEGER PRIMARY KEY,
    sigla TEXT NOT NULL UNIQUE CHECK (length(sigla) = 2)
);

CREATE TABLE tipo_cliente (
    id    INTEGER PRIMARY KEY,
    sigla TEXT NOT NULL UNIQUE CHECK (sigla IN ('PF', 'PJ'))
);

CREATE TABLE segmento (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE cnae_ocupacao (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE porte (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE modalidade (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);

-- Algumas submodalidades aparecem em mais de uma modalidade,
-- por isso a unicidade é do par (modalidade, nome).
CREATE TABLE submodalidade (
    id            INTEGER PRIMARY KEY,
    modalidade_id INTEGER NOT NULL REFERENCES modalidade (id),
    nome          TEXT    NOT NULL,
    UNIQUE (modalidade_id, nome)
);

CREATE TABLE origem (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);

CREATE TABLE indexador (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);

-- ---------------------------------------------------------------------
-- Tabela de fatos
-- Valores monetários em reais (R$). numero_operacoes é NULL quando a
-- fonte informa -1 (número de operações não informado).
-- ---------------------------------------------------------------------
CREATE TABLE carteira (
    id                              INTEGER PRIMARY KEY,
    periodo_id                      INTEGER NOT NULL REFERENCES periodo (id),
    uf_id                           INTEGER NOT NULL REFERENCES uf (id),
    segmento_id                     INTEGER NOT NULL REFERENCES segmento (id),
    tipo_cliente_id                 INTEGER NOT NULL REFERENCES tipo_cliente (id),
    cnae_ocupacao_id                INTEGER NOT NULL REFERENCES cnae_ocupacao (id),
    porte_id                        INTEGER NOT NULL REFERENCES porte (id),
    submodalidade_id                INTEGER NOT NULL REFERENCES submodalidade (id),
    origem_id                       INTEGER NOT NULL REFERENCES origem (id),
    indexador_id                    INTEGER NOT NULL REFERENCES indexador (id),
    numero_operacoes                INTEGER CHECK (numero_operacoes IS NULL OR numero_operacoes >= 0),
    a_vencer_ate_90_dias            REAL NOT NULL,
    a_vencer_de_91_ate_360_dias     REAL NOT NULL,
    a_vencer_de_361_ate_1080_dias   REAL NOT NULL,
    a_vencer_de_1081_ate_1800_dias  REAL NOT NULL,
    a_vencer_de_1801_ate_5400_dias  REAL NOT NULL,
    a_vencer_acima_de_5400_dias     REAL NOT NULL,
    carteira_a_vencer               REAL NOT NULL,
    vencido_de_15_ate_90_dias       REAL NOT NULL,
    vencido_acima_de_90_dias        REAL NOT NULL,
    carteira_vencida                REAL NOT NULL,
    carteira_ativa                  REAL NOT NULL,
    carteira_inadimplencia          REAL NOT NULL,
    ativo_problematico              REAL NOT NULL
);

-- ---------------------------------------------------------------------
-- Visão com todas as dimensões já "traduzidas" (facilita consultas)
-- ---------------------------------------------------------------------
CREATE VIEW vw_carteira_detalhada AS
SELECT
    c.id,
    p.data_base,
    p.ano,
    p.mes,
    u.sigla  AS uf,
    sg.nome  AS segmento,
    t.sigla  AS tipo_cliente,
    co.nome  AS cnae_ocupacao,
    po.nome  AS porte,
    m.nome   AS modalidade,
    sm.nome  AS submodalidade,
    o.nome   AS origem,
    i.nome   AS indexador,
    c.numero_operacoes,
    c.a_vencer_ate_90_dias,
    c.a_vencer_de_91_ate_360_dias,
    c.a_vencer_de_361_ate_1080_dias,
    c.a_vencer_de_1081_ate_1800_dias,
    c.a_vencer_de_1801_ate_5400_dias,
    c.a_vencer_acima_de_5400_dias,
    c.carteira_a_vencer,
    c.vencido_de_15_ate_90_dias,
    c.vencido_acima_de_90_dias,
    c.carteira_vencida,
    c.carteira_ativa,
    c.carteira_inadimplencia,
    c.ativo_problematico
FROM carteira c
JOIN periodo       p  ON p.id  = c.periodo_id
JOIN uf            u  ON u.id  = c.uf_id
JOIN segmento      sg ON sg.id = c.segmento_id
JOIN tipo_cliente  t  ON t.id  = c.tipo_cliente_id
JOIN cnae_ocupacao co ON co.id = c.cnae_ocupacao_id
JOIN porte         po ON po.id = c.porte_id
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
JOIN origem        o  ON o.id  = c.origem_id
JOIN indexador     i  ON i.id  = c.indexador_id;

-- Visão com a taxa de inadimplência por modalidade e mês
-- (taxa = carteira de inadimplência / carteira ativa)
CREATE VIEW vw_inadimplencia_modalidade_mes AS
SELECT
    p.data_base,
    p.ano,
    p.mes,
    m.nome AS modalidade,
    SUM(c.carteira_ativa)          AS carteira_ativa,
    SUM(c.carteira_inadimplencia)  AS carteira_inadimplencia,
    ROUND(100.0 * SUM(c.carteira_inadimplencia) / NULLIF(SUM(c.carteira_ativa), 0), 2) AS taxa_inadimplencia_pct
FROM carteira c
JOIN periodo       p  ON p.id  = c.periodo_id
JOIN submodalidade sm ON sm.id = c.submodalidade_id
JOIN modalidade    m  ON m.id  = sm.modalidade_id
GROUP BY p.id, m.id;

-- @@INDICES@@
-- ---------------------------------------------------------------------
-- Índices (criados depois da carga dos dados)
-- ---------------------------------------------------------------------
CREATE INDEX idx_submodalidade_modalidade ON submodalidade (modalidade_id);
CREATE INDEX idx_carteira_periodo_sub     ON carteira (periodo_id, submodalidade_id);
CREATE INDEX idx_carteira_uf_periodo      ON carteira (uf_id, periodo_id);
CREATE INDEX idx_carteira_cliente_periodo ON carteira (tipo_cliente_id, periodo_id);
