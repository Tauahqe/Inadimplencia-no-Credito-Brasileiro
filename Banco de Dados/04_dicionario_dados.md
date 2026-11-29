# Dicionário de dados

Banco **scr_inadimplencia** (SQLite), construído a partir dos arquivos mensais de 2025 do **SCR.data** (Banco Central do Brasil).



## 1. Visão geral

| Item | Descrição |
|------|-----------|
| SGBD | SQLite |
| Modelo | Esquema estrela normalizado (1 tabela de fatos e 10 dimensões) |
| Tabela de fatos | `carteira` (3.764.967 registros, um para cada linha dos CSVs) |
| Período | Janeiro a dezembro de 2025 (12 arquivos mensais) |
| Unidade dos valores | Reais (R$), com duas casas decimais |
| Arquivo do banco | `banco_de_dados/scr_inadimplencia.db` (gerado pelo `02_importar_dados.py`; não vai para o GitHub) |

Diagrama entidade-relacionamento: [`diagramas/der.md`](Banco de Dados/Diagramas).

## 2. Tabelas de dimensão

| Tabela | Colunas | Descrição | Registros |
|--------|---------|-----------|-----------|
| `periodo` | `id`, `data_base`, `ano`, `mes` | Mês de referência do arquivo (`data_base` no formato AAAA-MM-DD) | 12 |
| `uf` | `id`, `sigla` | Unidade da federação (27) | 27 |
| `tipo_cliente` | `id`, `sigla` | Pessoa física (`PF`) ou pessoa jurídica (`PJ`) | 2 |
| `segmento` | `id`, `nome` | Tipo de instituição financeira (Banco, Cooperativa, Financeira, Fintech, Arrendamento, Instituição de pagamento, Desenvolvimento/Fomento, Outros) | 8 |
| `cnae_ocupacao` | `id`, `nome` | Atividade econômica (CNAE) do cliente PJ ou ocupação do cliente PF | 30 |
| `porte` | `id`, `nome` | Para PJ: Micro, Pequeno, Médio, Grande. Para PF: faixa de renda em salários mínimos | 13 |
| `modalidade` | `id`, `nome` | Modalidade de crédito (por exemplo, Empréstimos, Financiamentos imobiliários) | 13 |
| `submodalidade` | `id`, `modalidade_id`, `nome` | Detalhamento da modalidade. Algumas submodalidades aparecem em mais de uma modalidade, por isso a unicidade é do par (`modalidade_id`, `nome`) | 66 |
| `origem` | `id`, `nome` | Se o crédito tem destinação específica ou não (`Com destinação específica` / `Sem destinação específica`) | 2 |
| `indexador` | `id`, `nome` | Indexador da operação (Prefixado, Pós-fixado, Índices de preços, Flutuantes, TCR/TRFC, Outros indexadores) | 6 |

## 3. Tabela de fatos: `carteira`

Cada registro representa um grupo de operações de crédito de um mês, com a mesma combinação de UF, segmento, tipo de cliente, CNAE/ocupação, porte, submodalidade, origem e indexador.

### Chaves estrangeiras

| Coluna | Referencia | Coluna de origem no CSV |
|--------|------------|-------------------------|
| `periodo_id` | `periodo.id` | `data_base` |
| `uf_id` | `uf.id` | `uf` |
| `segmento_id` | `segmento.id` | `segmento` |
| `tipo_cliente_id` | `tipo_cliente.id` | `cliente` |
| `cnae_ocupacao_id` | `cnae_ocupacao.id` | `cnae_ocupacao` |
| `porte_id` | `porte.id` | `porte` |
| `submodalidade_id` | `submodalidade.id` | `modalidade` + `submodalidade` |
| `origem_id` | `origem.id` | `origem` |
| `indexador_id` | `indexador.id` | `indexador` |

### Medidas

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `id` | INTEGER (PK) | Identificador do registro |
| `numero_operacoes` | INTEGER, aceita NULL | Número de operações. Quando o CSV traz `-1`, o valor é gravado como NULL (26,31% dos registros, que somam 6,87% da carteira ativa) |
| `a_vencer_ate_90_dias` | REAL | Valor a vencer em até 90 dias |
| `a_vencer_de_91_ate_360_dias` | REAL | Valor a vencer de 91 a 360 dias |
| `a_vencer_de_361_ate_1080_dias` | REAL | Valor a vencer de 361 a 1.080 dias |
| `a_vencer_de_1081_ate_1800_dias` | REAL | Valor a vencer de 1.081 a 1.800 dias |
| `a_vencer_de_1801_ate_5400_dias` | REAL | Valor a vencer de 1.801 a 5.400 dias |
| `a_vencer_acima_de_5400_dias` | REAL | Valor a vencer acima de 5.400 dias |
| `carteira_a_vencer` | REAL | Total a vencer (soma das seis faixas acima) |
| `vencido_de_15_ate_90_dias` | REAL | Valor vencido de 15 a 90 dias |
| `vencido_acima_de_90_dias` | REAL | Valor vencido há mais de 90 dias |
| `carteira_vencida` | REAL | Total vencido |
| `carteira_ativa` | REAL | Carteira ativa: `carteira_a_vencer` + `carteira_vencida` |
| `carteira_inadimplencia` | REAL | Carteira em inadimplência. Nunca é menor que `vencido_acima_de_90_dias` |
| `ativo_problematico` | REAL | Carteira classificada como ativo problemático |

## 4. Visões

| Visão | Descrição |
|-------|-----------|
| `vw_carteira_detalhada` | Tabela de fatos já ligada a todas as dimensões, com os nomes no lugar dos ids |
| `vw_inadimplencia_modalidade_mes` | Carteira ativa, carteira de inadimplência e taxa por modalidade e mês |

## 5. Indicador calculado

**Taxa de inadimplência (%)** = `carteira_inadimplencia` ÷ `carteira_ativa` × 100.

Para qualquer agrupamento (modalidade, mês, UF etc.), soma-se primeiro as carteiras do grupo e só depois divide-se. Calcular a média das taxas de cada linha daria um resultado errado, porque daria o mesmo peso a registros de tamanhos muito diferentes.

## 6. Regras de consistência dos dados

Conferidas na consulta 4.3 do arquivo `03_consultas.sql`:

| Regra | Resultado nos dados de 2025 |
|-------|-----------------------------|
| `carteira_ativa` = `carteira_a_vencer` + `carteira_vencida` | Vale para todos os registros |
| `carteira_inadimplencia` ≥ `vencido_acima_de_90_dias` | Vale para todos os registros |
| `ativo_problematico` ≥ `carteira_inadimplencia` | Vale para quase todos; 81 exceções em 3.764.967 registros (0,002%), vindas da própria fonte |

## 7. Observações

- Os arquivos de origem usam `;` como separador, vírgula como separador decimal e codificação UTF-8 com BOM.
- Não há valores nulos nos CSVs e não há registros totalmente duplicados dentro de cada arquivo.
- Os valores são de **estoque** (saldo da carteira no fim de cada mês). Somar meses diferentes não tem significado econômico; para comparar períodos, use a taxa ou compare mês a mês.
