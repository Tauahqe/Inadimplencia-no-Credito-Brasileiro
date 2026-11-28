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
4. [Análise dos arquivos CSV](#4-análise-dos-arquivos-csv)
5. [Possíveis informações para o banco de dados](#5-possíveis-informações-para-o-banco-de-dados)
6. [Perguntas que queremos responder](#6-perguntas-que-queremos-responder)
7. [Pendências e próximos passos](#7-pendências-e-próximos-passos)
8. [Estrutura do projeto](#8-estrutura-do-projeto)
9. [Equipe](#9-equipe)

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

## 4. Análise dos arquivos CSV

O arquivo analisado estruturalmente foi o `scrdata_202501.csv`, referente a **janeiro de 2025**.

| Característica | Valor |
|----------------|-------|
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

### Verificações preliminares

- Não foram identificados **valores nulos** no arquivo analisado.
- Não foram identificados **registros totalmente duplicados**.
- Foram encontrados valores **`-1`** na coluna `numero_de_operacoes`, cujo significado ainda precisa ser confirmado na documentação da fonte.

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

## 7. Pendências e próximos passos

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

## 8. Estrutura do projeto

> Seção a ser atualizada conforme os arquivos forem adicionados ao repositório.

```
Projeto/
│
├── dados/
│   └── scrdata_202501.csv
│
└── README.md
```

---

## 9. Equipe

| Nome | Responsabilidade |
|------|------------------|
| _Tauã Henrique_ | _A definir_ |
| _Elyson de Sousa_ | _A definir_ |
| _Israel Antunes_ | _A definir_ |
| _Carlos Weslley_ | _A definir_ |

---

**Projeto desenvolvido para a disciplina de Banco de Dados I.**
