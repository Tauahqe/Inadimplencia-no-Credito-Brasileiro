# Inadimplência no Crédito Brasileiro

**Projeto de Banco de Dados I: análise da inadimplência nas operações de crédito do Brasil em 2025, com dados do SCR.data (Banco Central), organizados em um banco de dados SQLite.**

![Status](https://img.shields.io/badge/status-conclu%C3%ADdo-brightgreen)
![Disciplina](https://img.shields.io/badge/disciplina-Banco%20de%20Dados%20I-blue)
![Fonte](https://img.shields.io/badge/fonte-SCR.data%20(BCB)-green)
![Python](https://img.shields.io/badge/Python-an%C3%A1lise%20e%20importa%C3%A7%C3%A3o-3776AB)
![SQLite](https://img.shields.io/badge/SQLite-banco%20de%20dados-003B57)

![Taxa de inadimplência por modalidade](docs/img/p1_taxa_por_modalidade.png)

---

## Sumário

1. [Tema do projeto](#1-tema-do-projeto)
2. [Fonte de dados](#2-fonte-de-dados)
3. [Tecnologias utilizadas](#3-tecnologias-utilizadas)
4. [Estrutura do projeto](#4-estrutura-do-projeto)
5. [Análise exploratória dos dados](#5-análise-exploratória-dos-dados)
6. [Banco de dados](#6-banco-de-dados)
7. [Perguntas e resultados](#7-perguntas-e-resultados)
8. [Funcionalidades](#8-funcionalidades)
9. [Como executar](#9-como-executar)
10. [Limitações e observações](#10-limitações-e-observações)
11. [Equipe](#11-equipe)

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

Foram utilizados os **12 arquivos mensais de 2025** (`scrdata_202501.csv` a `scrdata_202512.csv`), que somam **3.764.967 registros**. Cada arquivo tem cerca de 100 MB e 24 colunas.

---

## 3. Tecnologias utilizadas

| Tecnologia | Aplicação |
|------------|-----------|
| Python | Análise exploratória, importação dos dados e geração dos gráficos |
| pandas | Leitura e tratamento dos arquivos CSV |
| SQLite | Armazenamento e relacionamento das informações |
| SQL | Criação das tabelas e consultas que respondem às perguntas |
| Matplotlib | Visualização gráfica dos resultados |
| Mermaid | Diagrama entidade-relacionamento |

---

## 4. Estrutura do projeto

```
Inadimplencia-no-Credito-Brasileiro/
│
├── banco_de_dados/
│   ├── diagramas/
│   │   └── der.md
│   ├── 01_criar_tabelas.sql
│   ├── 02_importar_dados.py
│   ├── 03_consultas.sql
│   └── 04_dicionario_dados.md
│
├── codigos/
│   ├── analise_inadimplencia.py
│   ├── gerar_graficos.py
│   └── resultado_analise.txt
│
├── dados/
│   ├── scrdata_202501.csv ... scrdata_202512.csv
│   ├── organizados/
│   └── amostra/
│
├── docs/
│   └── img/
│
├── .gitignore
├── README.md
└── requirements.txt
```

### Responsabilidade de cada diretório

| Diretório / arquivo | Responsabilidade |
|---------------------|------------------|
| `banco_de_dados/` | Tudo o que diz respeito ao banco: criação das tabelas, importação, consultas e documentação |
| `banco_de_dados/diagramas/` | Diagrama entidade-relacionamento do banco |
| `banco_de_dados/01_criar_tabelas.sql` | Cria as tabelas, as visões e os índices |
| `banco_de_dados/02_importar_dados.py` | Lê os CSVs e carrega os dados no banco `scr_inadimplencia.db` |
| `banco_de_dados/03_consultas.sql` | Consultas que respondem às perguntas do projeto e conferem a qualidade dos dados |
| `banco_de_dados/04_dicionario_dados.md` | Descrição de cada tabela e coluna |
| `codigos/` | Scripts de análise exploratória e de geração de gráficos |
| `dados/` | Arquivos CSV originais do SCR.data |
| `dados/organizados/` | Tabelas de resultado geradas pela análise (taxa por modalidade, UF, cliente e evolução mensal) |
| `dados/amostra/` | Amostra de 5.000 linhas, sorteadas de todos os meses |
| `docs/img/` | Gráficos usados neste README |

> O arquivo do banco (`scr_inadimplencia.db`, cerca de 500 MB) não fica no repositório. Ele é gerado pelo `02_importar_dados.py`.

---

## 5. Análise exploratória dos dados

A análise foi feita com o script `codigos/analise_inadimplencia.py`, que lê os arquivos um por vez e gera o relatório `codigos/resultado_analise.txt`.

### Visão geral

| Característica | Valor |
|----------------|-------|
| Arquivos | 12 (janeiro a dezembro de 2025) |
| Registros | 3.764.967 |
| Colunas por arquivo | 24 |

### Grupos de colunas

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
| Valores `-1` em `numero_de_operacoes` | 990.382 registros (26,31%), que somam 6,87% da carteira ativa. No banco, esses valores foram gravados como `NULL` |
| `carteira_ativa` = `carteira_a_vencer` + `carteira_vencida` | Vale para todos os registros |
| `carteira_inadimplencia` ≥ `vencido_acima_de_90_dias` | Vale para todos os registros |
| `ativo_problematico` ≥ `carteira_inadimplencia` | Vale para quase todos; 81 exceções em 3.764.967 registros (0,002%) |

---

## 6. Banco de dados

O banco **scr_inadimplencia** usa o modelo **estrela**: uma tabela de fatos (`carteira`, com um registro para cada linha dos CSVs) ligada a 10 tabelas de dimensão.

| Tabela | Descrição |
|--------|-----------|
| `carteira` | Fatos: número de operações, faixas de vencimento, carteira ativa, carteira vencida, carteira de inadimplência e ativo problemático |
| `periodo` | Mês de referência |
| `uf` | Unidade da federação |
| `tipo_cliente` | Pessoa física (PF) ou pessoa jurídica (PJ) |
| `segmento` | Tipo de instituição financeira |
| `cnae_ocupacao` | Atividade econômica (PJ) ou ocupação (PF) |
| `porte` | Porte da empresa (PJ) ou faixa de renda (PF) |
| `modalidade` e `submodalidade` | Modalidade de crédito e seu detalhamento |
| `origem` | Crédito com ou sem destinação específica |
| `indexador` | Indexador da operação |

- Diagrama entidade-relacionamento: [`banco_de_dados/diagramas/der.md`](banco_de_dados/diagramas/der.md)
- Descrição de todas as colunas: [`banco_de_dados/04_dicionario_dados.md`](banco_de_dados/04_dicionario_dados.md)

### Indicador utilizado

**Taxa de inadimplência (%)** = `carteira_inadimplencia` ÷ `carteira_ativa` × 100.

Para qualquer agrupamento (modalidade, mês, estado etc.), soma-se primeiro as carteiras do grupo e só depois divide-se.

---

## 7. Perguntas e resultados

As consultas que geram estes resultados estão em [`banco_de_dados/03_consultas.sql`](banco_de_dados/03_consultas.sql).

### Pergunta 1

**Como os indicadores de inadimplência variam ao longo do tempo entre as diferentes modalidades de crédito?** (consultas 1.1 a 1.3)

![Taxa de inadimplência por modalidade](docs/img/p1_taxa_por_modalidade.png)

A taxa de inadimplência de todo o sistema subiu de **3,30% em janeiro para 4,10% em dezembro** (pico de 4,19% em novembro), mas as modalidades não se comportaram igual:

| Modalidade | Taxa em jan | Taxa em dez | Variação (p.p.) |
|------------|------------:|------------:|----------------:|
| Adiantamentos a depositantes | 58,57% | 66,80% | +8,23 |
| Financiamentos rurais | 2,24% | 5,08% | +2,84 |
| Empréstimos | 6,84% | 7,73% | +0,89 |
| Financiamentos | 2,16% | 2,89% | +0,73 |
| Outros créditos | 0,45% | 0,75% | +0,30 |
| Financiamentos à exportação | 0,53% | 0,77% | +0,25 |
| Operações de arrendamento | 0,48% | 0,66% | +0,18 |
| Direitos creditórios descontados | 3,43% | 3,53% | +0,10 |
| Financiamentos imobiliários | 1,17% | 1,08% | −0,09 |
| Financiamentos com interveniência | 1,85% | 0,33% | −1,52 |

As modalidades de infraestrutura e desenvolvimento, importação e títulos e valores mobiliários ficaram perto de zero o ano todo e não aparecem na tabela. O gráfico acima mostra as 13 modalidades.

### Pergunta 2

**Como o volume da carteira de crédito e os valores inadimplidos se comportam ao longo do tempo entre as diferentes modalidades de crédito?** (consultas 2.1 a 2.3)

![Carteira ativa e taxa de inadimplência](docs/img/p2_carteira_e_taxa_total.png)

A carteira ativa passou de **R$ 6,65 trilhões para R$ 7,44 trilhões (+12,0%)**, enquanto o valor em inadimplência foi de **R$ 219 bilhões para R$ 306 bilhões (+39,4%)**. Ou seja, a inadimplência cresceu bem mais rápido que o volume de crédito.

![Valores inadimplidos por modalidade](docs/img/p2_inadimplencia_por_modalidade.png)

Dos cerca de R$ 86 bilhões de aumento, **52% vieram de Empréstimos** (R$ 44,9 bi) e **29% de Financiamentos rurais** (R$ 24,7 bi). Empréstimos também concentra a maior parte do valor inadimplido o ano todo. Em dezembro:

![Participação no volume e na inadimplência](docs/img/p2_participacao_volume_inadimplencia.png)

| Modalidade | Carteira ativa (R$ bi) | % da carteira ativa | % da inadimplência |
|------------|-----------------------:|--------------------:|-------------------:|
| Empréstimos | 2.588,2 | 34,8% | 65,5% |
| Financiamentos imobiliários | 1.403,2 | 18,8% | 5,0% |
| Financiamentos | 1.276,0 | 17,1% | 12,1% |
| Financiamentos rurais | 826,8 | 11,1% | 13,7% |
| Outros créditos | 803,0 | 10,8% | 2,0% |

Empréstimos tem pouco mais de um terço da carteira ativa, mas dois terços da inadimplência. Os financiamentos imobiliários fazem o contrário: são 18,8% do volume e apenas 5,0% da inadimplência.

### Outros achados

Recortes que complementam as duas perguntas (consultas 3.1 a 3.5):

![Pessoa física x pessoa jurídica](docs/img/extra_pf_x_pj.png)

- **Tipo de cliente:** a taxa das pessoas físicas foi de 3,97% para 5,15%, e a das pessoas jurídicas de 2,22% para 2,49%.
- **Estados (dezembro):** as maiores taxas foram as do Maranhão (7,57%) e do Tocantins (7,17%); as menores, as do Distrito Federal (3,11%), de Santa Catarina (3,20%) e de São Paulo (3,24%).
- **Submodalidades (dezembro):** a submodalidade "Cartão de crédito - não migrado", da modalidade Empréstimos, tem taxa de 79,74% sobre uma carteira de R$ 67,3 bilhões.

---

## 8. Funcionalidades

| Funcionalidade | Descrição | Status |
|----------------|-----------|--------|
| Exploração dos dados | Análise da estrutura, das colunas e da qualidade dos CSVs do SCR.data | Concluída |
| Modelagem do banco | Modelo estrela com tabela de fatos e 10 dimensões, documentado em diagrama e dicionário | Concluída |
| Importação dos dados | Carga dos 12 arquivos CSV no banco, com conferência da contagem de linhas e da integridade | Concluída |
| Consulta por modalidade | Comparação da inadimplência entre modalidades e submodalidades | Concluída |
| Consulta por tipo de cliente | Separação entre pessoas físicas (PF) e pessoas jurídicas (PJ) | Concluída |
| Consulta por estado | Análise da inadimplência por UF | Concluída |
| Evolução temporal | Acompanhamento mensal dos indicadores de inadimplência | Concluída |
| Volume de crédito | Análise da carteira ativa, da carteira vencida e dos valores inadimplidos | Concluída |
| Gráficos | Visualização dos resultados das duas perguntas | Concluída |

---

## 9. Como executar

Pré-requisitos: **Python 3** e cerca de 600 MB livres em disco (o banco gerado tem cerca de 500 MB).

1. Clone o repositório:

```bash
git clone https://github.com/Tauahqe/Inadimplencia-no-Credito-Brasileiro.git
cd Inadimplencia-no-Credito-Brasileiro
```

2. Instale as bibliotecas:

```bash
pip install -r requirements.txt
```

3. Crie e carregue o banco de dados (leva cerca de 1 minuto):

```bash
python banco_de_dados/02_importar_dados.py
```

4. Faça as consultas: abra `banco_de_dados/scr_inadimplencia.db` no [DB Browser for SQLite](https://sqlitebrowser.org/) e execute as consultas do arquivo `banco_de_dados/03_consultas.sql`, uma por vez.

5. (Opcional) Gere novamente a análise exploratória e os gráficos:

```bash
python codigos/analise_inadimplencia.py
python codigos/gerar_graficos.py
```

---

## 10. Limitações e observações

- Os dados cobrem **apenas 2025**. Dá para observar a tendência dentro do ano, mas não ciclos mais longos.
- Os valores de carteira são **de estoque** (saldo no fim de cada mês). Por isso, a comparação entre períodos é feita pela taxa ou mês a mês, e não somando meses.
- Os valores `-1` em `numero_de_operacoes` foram tratados como não informados (`NULL`) para não distorcer somas.
- A análise descreve o **comportamento** dos indicadores. Ela não explica as causas das variações.

---

## 11. Equipe

| Nome | 
|------|
| Tauã Henrique | 
| Elyson de Sousa | 
| Israel Antunes | 
| Carlos Weslley | 

---

**Projeto desenvolvido para a disciplina de Banco de Dados I. Parte do código foi feita com ajuda de IA (Claude, da Anthropic) e revisada pela equipe.**
