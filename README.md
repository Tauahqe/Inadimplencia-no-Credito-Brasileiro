# Inadimplência no Crédito Brasileiro

**Projeto de Banco de Dados I: investigação da inadimplência nas operações de crédito do Brasil a partir dos dados do SCR.data (Banco Central).**

![Status](https://img.shields.io/badge/status-em%20desenvolvimento-yellow)
![Disciplina](https://img.shields.io/badge/disciplina-Banco%20de%20Dados%20I-blue)
![Fonte](https://img.shields.io/badge/fonte-SCR.data%20(BCB)-green)
![Dados](https://img.shields.io/badge/formato-CSV-lightgrey)

---

## Sumário

1. [Tema do projeto](#1-tema-do-projeto)
2. [Fonte de dados](#2-fonte-de-dados)
3. [Análise preliminar](#3-análise-preliminar)
4. [Análise exploratória dos dados](#4-análise-exploratória-dos-dados)
5. [Possíveis informações para o banco de dados](#5-possíveis-informações-para-o-banco-de-dados)
6. [Perguntas que queremos responder](#6-perguntas-que-queremos-responder)
7. [Funcionalidades](#7-funcionalidades)
8. [Estrutura do projeto](#8-estrutura-do-projeto)
9. [Pendências e próximos passos](#9-pendências-e-próximos-passos)
10. [Equipe](#10-equipe)

---

## 1. Tema do projeto

| Item | Descrição |
|------|-----------|
| Área temática | Economia |
| Tema | Crédito |
| Subtema escolhido | Inadimplência no crédito brasileiro |

### Objetivo

Investigar como a inadimplência varia entre as **modalidades de crédito**, os **tipos de clientes** e as **regiões do Brasil**.

---

## 2. Fonte de dados

A fonte de dados é o **Banco Central do Brasil**, por meio do **SCR.data**, que disponibiliza informações relacionadas às operações de crédito.

Foi realizada uma exploração inicial dos dados disponíveis no painel e também o download de arquivos CSV para:

- conhecer a estrutura dos arquivos;
- identificar as colunas disponíveis;
- verificar quais informações podem ser utilizadas na construção do banco de dados.

---

## 3. Análise preliminar

Durante a exploração dos dados, identificamos que a inadimplência pode ser analisada considerando diferentes aspectos:

| Aspecto | Descrição |
|---------|-----------|
| Modalidades de crédito | Comparação entre os diferentes tipos de operação |
| Tipo de cliente | Pessoas físicas (PF) e pessoas jurídicas (PJ) |
| Região | Estados brasileiros |
| Tempo | Evolução dos indicadores ao longo do tempo |
| Volume | Carteira de crédito e valores relacionados à inadimplência |

Essa exploração ajudou a compreender melhor o tema e a identificar possibilidades de investigação.

---

## 4. Análise exploratória dos dados

A análise exploratória foi feita sobre o arquivo `scrdata_202501.csv`, referente a **janeiro de 2025**, com o objetivo de entender a estrutura dos dados antes da modelagem do banco.

### Visão geral do arquivo

| Característica | Valor |
|----------------|-------|
| Arquivo analisado | `scrdata_202501.csv` |
| Período de referência | Janeiro de 2025 |
| Registros | 313.638 |
| Colunas | 24 |

O arquivo traz informações sobre datas, estados, clientes, modalidades de crédito, valores da carteira, vencimentos e indicadores de inadimplência.

### Grupos de colunas

As colunas foram organizadas preliminarmente em quatro grupos:

| Grupo | Colunas / informações |
|-------|-----------------------|
| Identificação e classificação | Data, estado, cliente, segmento, porte, modalidade e submodalidade |
| Características do crédito | Origem e indexador |
| Volume e valores | Número de operações, valores a vencer e carteira a vencer |
| Inadimplência | Valores vencidos, carteira vencida, carteira ativa, carteira de inadimplência e ativo problemático |

### Qualidade dos dados

| Verificação | Resultado |
|-------------|-----------|
| Valores nulos | Não foram identificados |
| Registros totalmente duplicados | Não foram identificados |
| Valores `-1` em `numero_de_operacoes` | Encontrados; significado confirmado na documentação da fonte |

### Pontos de atenção

- A coluna `numero_de_operacoes` possui valores **`-1`**, cujo significado foi conferido na documentação da fonte.

---

## 5. Possíveis informações para o banco de dados

Foram identificadas inicialmente algumas informações que poderão ser importantes para a estrutura do banco:

- Data de referência
- Estado (UF)
- Tipo de cliente (PF/PJ)
- Modalidade e submodalidade de crédito
- Número de operações
- Carteira ativa
- Carteira de inadimplência
- Carteira vencida
- Valores vencidos acima de 90 dias

> Essa seleção ainda é preliminar e deverá ser refinada conforme as perguntas que o banco de dados deverá responder.

---

## 6. Perguntas que queremos responder

Até o momento, foram selecionadas duas perguntas principais para direcionar o projeto:

| Nº | Pergunta | Foco |
|----|----------|------|
| 1 | Como os indicadores de inadimplência variam ao longo do tempo entre as diferentes modalidades de crédito? | Evolução dos indicadores de inadimplência |
| 2 | Como o volume da carteira de crédito e os valores inadimplidos se comportam ao longo do tempo entre as diferentes modalidades de crédito? | Comportamento do volume de crédito e dos valores inadimplidos |

---

## 7. Funcionalidades

Funcionalidades do projeto, a partir dos objetivos e das perguntas definidas:

| Funcionalidade | Descrição | Status |
|----------------|-----------|--------|
| Exploração dos dados | Análise da estrutura, das colunas e da qualidade do CSV do SCR.data | Concluída |
| Importação dos dados | Carga dos arquivos CSV no banco de dados | Concluída |
| Consulta por modalidade | Comparação da inadimplência entre as modalidades e submodalidades de crédito | Concluída |
| Consulta por tipo de cliente | Separação dos dados entre pessoas físicas (PF) e pessoas jurídicas (PJ) | Concluída |
| Consulta por estado | Análise da inadimplência por UF | Concluída |
| Evolução temporal | Acompanhamento dos indicadores de inadimplência ao longo do tempo | Concluída |
| Volume de crédito | Análise da carteira ativa, da carteira vencida e dos valores inadimplidos | Concluída |

---

## 8. Estrutura do projeto

> Estrutura proposta. Deve ser ajustada conforme os arquivos forem adicionados ao repositório.

```
Projeto/
│
├── dados/
│   ├── brutos/
│   │   └── scrdata_202501.csv
│   └── tratados/
│
├── analise/
│   └── exploracao_dados
│
├── modelagem/
│   └── modelo_banco
│
├── sql/
│   ├── criacao_tabelas.sql
│   ├── carga_dados.sql
│   └── consultas.sql
│
└── README.md
```

### Responsabilidade de cada diretório

| Diretório | Responsabilidade |
|-----------|------------------|
| `dados/brutos/` | Arquivos CSV originais baixados do SCR.data, sem nenhuma alteração |
| `dados/tratados/` | Dados após limpeza e tratamento, prontos para serem carregados no banco |
| `analise/` | Material da análise exploratória: estrutura dos arquivos, colunas e verificações de qualidade |
| `modelagem/` | Modelo do banco de dados (diagramas e documentação das tabelas e relacionamentos) |
| `sql/` | Scripts SQL de criação das tabelas, carga dos dados e consultas que respondem às perguntas do projeto |
| `README.md` | Documentação geral do projeto |

---

## 9. Pendências e próximos passos

- [x] Escolher a área temática, o tema e o subtema
- [x] Definir a fonte de dados (SCR.data, Banco Central)
- [x] Explorar o painel e baixar arquivos CSV
- [x] Analisar a estrutura do arquivo `scrdata_202501.csv`
- [x] Definir as duas perguntas principais
- [x] Confirmar o significado do valor `-1` em `numero_de_operacoes` na documentação da fonte
- [x] Refinar a seleção de informações conforme as perguntas
- [x] Modelar o banco de dados
- [x] Criar e popular o banco de dados
- [x] Escrever as consultas que respondem às perguntas

---

## 10. Equipe

| Nome | Responsabilidade |
|------|------------------|
| Tauã Henrique | _A definir_ |
| Elyson de Sousa | _A definir_ |
| Israel Antunes | _A definir_ |
| Carlos Weslley | _A definir_ |

---

**Projeto desenvolvido para a disciplina de Banco de Dados I.**
