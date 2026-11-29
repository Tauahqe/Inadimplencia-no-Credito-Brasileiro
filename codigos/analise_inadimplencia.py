
# Projeto de Banco de Dados I - Inadimplência no crédito brasileiro
# Parte: análise exploratória dos dados do SCR.data (Banco Central)
#
# 
#
# 
# Lê os CSVs do SCR.data UM POR VEZ (cada arquivo tem ~100 MB; assim não
# estoura a memória) e mostra a estrutura de cada um.
# Confere a qualidade: nulos, duplicados e valores -1 em numero_de_operacoes.
# Calcula a taxa de inadimplência (carteira de inadimplência / carteira ativa)
# por modalidade, tipo de cliente (PF/PJ) e UF.
# Calcula a evolução mês a mês (responde às perguntas 1 e 2 do projeto).
#Salva tabelas em dados/organizados/ e o relatório em codigos/resultado_analise.txt.
# 
#
# Uso (na raiz do projeto):
#   python codigos/analise_inadimplencia.py                  -> usa os CSV de dados/ (ou dados/brutos/)
#   python codigos/analise_inadimplencia.py arquivo1.csv ... -> usa só os arquivos informados
# =====================================================================
import csv
import glob
import os
import re
import sys
import unicodedata

import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_DADOS = os.path.join(RAIZ, "dados")
PASTA_BRUTOS = os.path.join(PASTA_DADOS, "brutos")
PASTA_ORG = os.path.join(PASTA_DADOS, "organizados")
PASTA_AMOSTRA = os.path.join(PASTA_DADOS, "amostra")
for pasta in (PASTA_ORG, PASTA_AMOSTRA):
    os.makedirs(pasta, exist_ok=True)

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
pd.set_option("display.max_colwidth", 45)


COLUNAS = {
    "data": None,
    "uf": None,
    "cliente": None,          # PF / PJ
    "modalidade": None,
    "submodalidade": None,
    "operacoes": None,        # numero_de_operacoes
    "carteira_ativa": None,
    "carteira_inadimplida": None,
    "carteira_vencida": None,
    "ativo_problematico": None,
}


PISTAS = {
    "data": (["data_base", "data"], ["data"], []),
    "uf": (["uf", "estado"], ["uf", "estado"], []),
    "cliente": (["cliente"], ["cliente"], []),
    "modalidade": (["modalidade"], ["modalidade"], ["sub"]),
    "submodalidade": (["submodalidade"], ["submodalidade"], []),
    "operacoes": (["numero_de_operacoes"], ["operacoes"], []),
    "carteira_ativa": (["carteira_ativa"], ["carteira_ativa"], []),
    "carteira_inadimplida": (
        ["carteira_inadimplencia", "carteira_inadimplida_arrastada", "carteira_inadimplida"],
        ["inadimpl"],
        ["taxa"],
    ),
    "carteira_vencida": (["carteira_vencida"], ["carteira_vencida"], []),
    "ativo_problematico": (["ativo_problematico"], ["problematico"], []),
}
VALORES = ["operacoes", "carteira_ativa", "carteira_inadimplida", "carteira_vencida", "ativo_problematico"]
CHAVES = ["data", "uf", "cliente", "modalidade", "submodalidade"]

TXT = open(os.path.join(RAIZ, "codigos", "resultado_analise.txt"), "w", encoding="utf-8")


def mostrar(t=""):
    print(t, flush=True)
    TXT.write(str(t) + "\n")
    TXT.flush()


def normalizar(nome):
    """'Número de Operações' -> 'numero_de_operacoes'"""
    nome = unicodedata.normalize("NFKD", str(nome)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", nome.lower()).strip("_")


def ler_csv(caminho):
    
    for enc in ("utf-8-sig", "latin-1"):
        try:
            with open(caminho, encoding=enc) as f:
                trecho = f.read(5000)
            try:
                sep = csv.Sniffer().sniff(trecho, delimiters=";,|\t").delimiter
            except csv.Error:
                sep = ";"
            df = pd.read_csv(caminho, sep=sep, encoding=enc, low_memory=False)
            df.columns = [normalizar(c) for c in df.columns]
            return df
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"Não consegui ler o arquivo: {caminho}")


def para_numero(serie):
    
    if pd.api.types.is_numeric_dtype(serie):
        return serie
    s = serie.astype(str).str.strip()
    if s.str.contains(",").any():
        s = s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    return pd.to_numeric(s, errors="coerce")


def achar_coluna(colunas, exatos, contem, evitar):
    for e in exatos:
        if e in colunas:
            return e
    for c in colunas:
        if any(p in c for p in contem) and not any(x in c for x in evitar):
            return c
    return None


def indicador(df, chaves, c_ativa, c_inad):
    """Soma as carteiras por grupo e calcula a taxa = inadimplida / ativa."""
    t = df.groupby(chaves, dropna=False)[[c_ativa, c_inad]].sum()
    t["taxa_inadimplencia_pct"] = (t[c_inad] / t[c_ativa] * 100).where(t[c_ativa] > 0).round(2)
    return t.reset_index()


def salvar(tabela, nome):
    tabela.to_csv(os.path.join(PASTA_ORG, nome), index=False, sep=";", decimal=",", encoding="utf-8-sig")
    mostrar(f"Arquivo salvo: dados/organizados/{nome}")



if sys.argv[1:]:
    caminhos = sys.argv[1:]
else:
    achados = set(glob.glob(os.path.join(PASTA_BRUTOS, "*.csv"))) | set(glob.glob(os.path.join(PASTA_DADOS, "scrdata_*.csv")))
    caminhos = sorted(achados)
if not caminhos:
    mostrar("Nenhum CSV encontrado. Coloque os arquivos do SCR.data em dados/ "
            "ou informe o caminho: python codigos/analise_inadimplencia.py arquivo.csv")
    TXT.close()
    sys.exit(1)

mostrar("ANÁLISE EXPLORATÓRIA - INADIMPLÊNCIA NO CRÉDITO BRASILEIRO (SCR.data)")
mostrar(f"Arquivos encontrados: {len(caminhos)}")

mostrar("\n1. ESTRUTURA E QUALIDADE (arquivo por arquivo)")
agregados = []
nulos_total = None
total_registros = total_duplicados = total_menos1 = 0
carteira_menos1 = carteira_total = 0.0
amostras = []
cols = None
colunas_ref = None

for i, caminho in enumerate(caminhos, start=1):
    df = ler_csv(caminho)
    if colunas_ref is None:
        colunas_ref = list(df.columns)
        mostrar("\nColunas (nome normalizado | tipo):")
        for col, tipo in df.dtypes.items():
            mostrar(f"  {col} | {tipo}")
        cols = {}
        for logico, (exatos, contem, evitar) in PISTAS.items():
            cols[logico] = COLUNAS[logico] or achar_coluna(colunas_ref, exatos, contem, evitar)
        mostrar("\nColunas identificadas para a análise:")
        for logico, real in cols.items():
            mostrar(f"  {logico}: {real if real else 'NÃO ENCONTRADA (ajuste o dicionário COLUNAS no topo do script)'}")
        mostrar("")

    n_dup = int(df.duplicated().sum())
    nulos = df.isna().sum()
    nulos_total = nulos if nulos_total is None else nulos_total.add(nulos, fill_value=0)

    for logico in VALORES:
        if cols[logico]:
            df[cols[logico]] = para_numero(df[cols[logico]])

    n_menos1 = 0
    if cols["operacoes"]:
        marca = df[cols["operacoes"]] == -1
        n_menos1 = int(marca.sum())
        if cols["carteira_ativa"]:
            carteira_menos1 += float(df.loc[marca, cols["carteira_ativa"]].sum())
        df[cols["operacoes"]] = df[cols["operacoes"]].where(~marca)  # -1 vira vazio para não distorcer somas
    if cols["carteira_ativa"]:
        carteira_total += float(df[cols["carteira_ativa"]].sum())

    total_registros += len(df)
    total_duplicados += n_dup
    total_menos1 += n_menos1
    mostrar(f"[{i}/{len(caminhos)}] {os.path.basename(caminho)}: {len(df)} registros | "
            f"{df.shape[1]} colunas | duplicados: {n_dup} | -1 em operações: {n_menos1}")

    
    chaves = [cols[c] for c in CHAVES if cols[c]]
    valores = [cols[c] for c in VALORES if cols[c]]
    if chaves and valores:
        agregados.append(df.groupby(chaves, dropna=False)[valores].sum(min_count=1).reset_index())
    amostras.append(df.sample(n=min(len(df), max(1, 5000 // len(caminhos))), random_state=42))
    del df

mostrar(f"\nTotal de registros lidos: {total_registros}")
mostrar("\n2. QUALIDADE DOS DADOS (todos os arquivos)")
nulos_total = nulos_total[nulos_total > 0]
if nulos_total.empty:
    mostrar("Valores nulos: nenhum")
else:
    mostrar("Valores nulos por coluna:")
    mostrar(nulos_total.astype(int).to_string())
mostrar(f"Registros totalmente duplicados (dentro de cada arquivo): {total_duplicados}")
if cols["operacoes"]:
    mostrar(f"Valores -1 em {cols['operacoes']}: {total_menos1} ({total_menos1 / total_registros * 100:.2f}% dos registros)")
    if carteira_total:
        mostrar(f"Esses registros somam {carteira_menos1 / carteira_total * 100:.2f}% da carteira ativa total.")
    mostrar("(Nas somas abaixo, o -1 foi tratado como vazio para não distorcer o número de operações.)")
else:
    mostrar("Coluna de número de operações não encontrada: conferência do -1 não feita.")


c_ativa, c_inad = cols["carteira_ativa"], cols["carteira_inadimplida"]
if not agregados or not (c_ativa and c_inad):
    mostrar("\nFaltam as colunas de carteira ativa e/ou inadimplência: etapas 3 e 4 puladas.")
else:
    ag = pd.concat(agregados, ignore_index=True)
    del agregados
    mostrar(f"\nBase agregada: {len(ag)} linhas (por data, UF, cliente, modalidade e submodalidade)")

    mostrar("\n3. INADIMPLÊNCIA (carteira de inadimplência / carteira ativa)")
    mostrar(f"Carteira ativa (soma de todos os meses): {ag[c_ativa].sum():,.2f}")
    mostrar(f"Carteira de inadimplência (soma de todos os meses): {ag[c_inad].sum():,.2f}")
    mostrar(f"Taxa geral: {ag[c_inad].sum() / ag[c_ativa].sum() * 100:.2f}%")

    if cols["modalidade"]:
        t = indicador(ag, [cols["modalidade"]], c_ativa, c_inad).sort_values("taxa_inadimplencia_pct", ascending=False)
        mostrar("\nPor modalidade (maior taxa primeiro):")
        mostrar(t.to_string(index=False))
        salvar(t, "inadimplencia_por_modalidade.csv")

    if cols["cliente"]:
        t = indicador(ag, [cols["cliente"]], c_ativa, c_inad)
        mostrar("\nPor tipo de cliente:")
        mostrar(t.to_string(index=False))
        salvar(t, "inadimplencia_por_cliente.csv")

    if cols["uf"]:
        t = indicador(ag, [cols["uf"]], c_ativa, c_inad).sort_values("taxa_inadimplencia_pct", ascending=False)
        mostrar("\nPor UF (10 maiores taxas):")
        mostrar(t.head(10).to_string(index=False))
        salvar(t, "inadimplencia_por_uf.csv")

    if cols["modalidade"] and cols["cliente"]:
        salvar(indicador(ag, [cols["modalidade"], cols["cliente"]], c_ativa, c_inad), "inadimplencia_por_modalidade_cliente.csv")

    mostrar("\n4. EVOLUÇÃO NO TEMPO")
    if cols["data"] and ag[cols["data"]].nunique() > 1:
        ag["mes"] = ag[cols["data"]].astype(str).str[:7]
        mostrar(f"Meses encontrados: {ag['mes'].nunique()} ({ag['mes'].min()} a {ag['mes'].max()})")

        total = indicador(ag, ["mes"], c_ativa, c_inad)
        mostrar("\nTotal por mês (responde à pergunta 2: volume da carteira x valores inadimplidos):")
        mostrar(total.to_string(index=False))
        salvar(total, "inadimplencia_evolucao_total.csv")

        if cols["modalidade"]:
            t = indicador(ag, ["mes", cols["modalidade"]], c_ativa, c_inad)
            piv = t.pivot(index=cols["modalidade"], columns="mes", values="taxa_inadimplencia_pct")
            mostrar("\nTaxa de inadimplência (%) por modalidade, mês a mês (responde à pergunta 1):")
            mostrar(piv.to_string())
            salvar(t, "inadimplencia_evolucao_modalidade.csv")
    else:
        mostrar("Só há um período nos arquivos lidos: para ver a evolução, use mais meses.")


mostrar("\n5. AMOSTRA PARA O GITHUB")
amostra = pd.concat(amostras, ignore_index=True)
amostra.to_csv(os.path.join(PASTA_AMOSTRA, "scrdata_amostra.csv"), index=False, sep=";", decimal=",", encoding="utf-8-sig")
mostrar(f"Arquivo salvo: dados/amostra/scrdata_amostra.csv ({len(amostra)} linhas, sorteadas de todos os meses)")
mostrar("Relatório salvo: codigos/resultado_analise.txt")
TXT.close()
