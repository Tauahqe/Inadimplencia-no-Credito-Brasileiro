#
# Projeto de Banco de Dados I - Inadimplência no crédito brasileiro
# Parte: importação dos CSVs do SCR.data para o banco SQLite
#
# 
#
# O que faz:
# 1. Cria o banco banco_de_dados/scr_inadimplencia.db a partir do 01_criar_tabelas.sql
#    (se o arquivo já existir, ele é apagado e recriado).
# 2. Lê os CSVs mês a mês e preenche as tabelas de dimensão (UF, modalidade etc.).
# 3. Grava cada linha do CSV na tabela carteira, usando os ids das dimensões.
#    O valor -1 de numero_de_operacoes é gravado como NULL.
# 4. Cria os índices, confere a integridade e mostra um resumo.
#
# Uso (na raiz do projeto):
#   python banco_de_dados/02_importar_dados.py                  -> usa os CSV de dados/ (ou dados/brutos/)
#   python banco_de_dados/02_importar_dados.py arquivo1.csv ... -> usa só os arquivos informados

import glob
import os
import sqlite3
import sys
import time

import pandas as pd

PASTA_BD = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA_BD)
ARQ_SQL = os.path.join(PASTA_BD, "01_criar_tabelas.sql")
ARQ_DB = os.path.join(PASTA_BD, "scr_inadimplencia.db")
MARCA_INDICES = "-- @@INDICES@@"

# Coluna do CSV -> (tabela de dimensão, coluna do nome)
DIMENSOES = {
    "uf": ("uf", "sigla"),
    "segmento": ("segmento", "nome"),
    "cliente": ("tipo_cliente", "sigla"),
    "cnae_ocupacao": ("cnae_ocupacao", "nome"),
    "porte": ("porte", "nome"),
    "origem": ("origem", "nome"),
    "indexador": ("indexador", "nome"),
}
COLUNAS_VALOR = [
    "a_vencer_ate_90_dias", "a_vencer_de_91_ate_360_dias", "a_vencer_de_361_ate_1080_dias",
    "a_vencer_de_1081_ate_1800_dias", "a_vencer_de_1801_ate_5400_dias", "a_vencer_acima_de_5400_dias",
    "carteira_a_vencer", "vencido_de_15_ate_90_dias", "vencido_acima_de_90_dias",
    "carteira_vencida", "carteira_ativa", "carteira_inadimplencia", "ativo_problematico",
]
COLUNAS_FATO = (
    ["periodo_id", "uf_id", "segmento_id", "tipo_cliente_id", "cnae_ocupacao_id", "porte_id",
     "submodalidade_id", "origem_id", "indexador_id", "numero_operacoes"] + COLUNAS_VALOR
)
LOTE = 100_000


def achar_csvs():
    if sys.argv[1:]:
        return sys.argv[1:]
    achados = set(glob.glob(os.path.join(RAIZ, "dados", "brutos", "*.csv")))
    achados |= set(glob.glob(os.path.join(RAIZ, "dados", "scrdata_*.csv")))
    return sorted(achados)


def ler_csv(caminho):
    df = pd.read_csv(caminho, sep=";", decimal=",", encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    faltando = [c for c in list(DIMENSOES) + ["data_base", "modalidade", "submodalidade", "numero_de_operacoes"] + COLUNAS_VALOR
                if c not in df.columns]
    if faltando:
        raise SystemExit(f"{os.path.basename(caminho)}: colunas ausentes: {faltando}")
    if df[list(DIMENSOES) + ["data_base", "modalidade", "submodalidade"]].isna().any().any():
        raise SystemExit(f"{os.path.basename(caminho)}: há valores vazios em colunas de classificação.")
    return df


def mapa_dimensao(con, tabela, coluna, valores):
    """Insere os valores novos na dimensão e devolve {valor: id}."""
    atuais = {nome: id_ for id_, nome in con.execute(f"SELECT id, {coluna} FROM {tabela}")}
    novos = [v for v in valores if v not in atuais]
    if novos:
        con.executemany(f"INSERT INTO {tabela} ({coluna}) VALUES (?)", [(v,) for v in novos])
        atuais = {nome: id_ for id_, nome in con.execute(f"SELECT id, {coluna} FROM {tabela}")}
    return atuais


def mapa_submodalidade(con, pares):
    """pares = [(modalidade, submodalidade)]; devolve DataFrame com o id de cada par."""
    mod = mapa_dimensao(con, "modalidade", "nome", sorted({m for m, _ in pares}))
    existentes = {(m, s) for m, s in con.execute(
        "SELECT m.nome, s.nome FROM submodalidade s JOIN modalidade m ON m.id = s.modalidade_id")}
    novos = [(mod[m], s) for m, s in pares if (m, s) not in existentes]
    if novos:
        con.executemany("INSERT INTO submodalidade (modalidade_id, nome) VALUES (?, ?)", novos)
    linhas = con.execute(
        "SELECT m.nome, s.nome, s.id FROM submodalidade s JOIN modalidade m ON m.id = s.modalidade_id").fetchall()
    return pd.DataFrame(linhas, columns=["modalidade", "submodalidade", "submodalidade_id"])


def mapa_periodo(con, datas):
    atuais = {d: i for i, d in con.execute("SELECT id, data_base FROM periodo")}
    for d in datas:
        if d not in atuais:
            con.execute("INSERT INTO periodo (data_base, ano, mes) VALUES (?, ?, ?)", (d, int(d[:4]), int(d[5:7])))
    return {d: i for i, d in con.execute("SELECT id, data_base FROM periodo")}


def importar_arquivo(con, caminho):
    df = ler_csv(caminho)
    n = len(df)

    for coluna_csv, (tabela, coluna) in DIMENSOES.items():
        mapa = mapa_dimensao(con, tabela, coluna, df[coluna_csv].unique().tolist())
        df[f"{tabela}_id"] = df[coluna_csv].map(mapa)

    pares = list(df[["modalidade", "submodalidade"]].drop_duplicates().itertuples(index=False, name=None))
    df = df.merge(mapa_submodalidade(con, pares), on=["modalidade", "submodalidade"], how="left")

    df["periodo_id"] = df["data_base"].map(mapa_periodo(con, df["data_base"].unique().tolist()))

    # -1 = número de operações não informado -> NULL
    df["numero_operacoes"] = df["numero_de_operacoes"].where(df["numero_de_operacoes"] >= 0)

    ids = [c for c in COLUNAS_FATO if c.endswith("_id")]
    if df[ids].isna().any().any():
        raise SystemExit(f"{os.path.basename(caminho)}: alguma linha ficou sem id de dimensão.")

    comando = f"INSERT INTO carteira ({', '.join(COLUNAS_FATO)}) VALUES ({', '.join('?' * len(COLUNAS_FATO))})"
    for ini in range(0, n, LOTE):
        parte = df[COLUNAS_FATO].iloc[ini:ini + LOTE].astype(object)
        parte = parte.where(parte.notna(), None)
        con.executemany(comando, parte.itertuples(index=False, name=None))
    con.commit()
    return n


def main():
    caminhos = achar_csvs()
    if not caminhos:
        raise SystemExit("Nenhum CSV encontrado. Coloque os arquivos do SCR.data em dados/ ou informe o caminho.")

    sql = open(ARQ_SQL, encoding="utf-8").read()
    if MARCA_INDICES not in sql:
        raise SystemExit(f"Marca '{MARCA_INDICES}' não encontrada em 01_criar_tabelas.sql")
    parte_tabelas, parte_indices = sql.split(MARCA_INDICES, 1)

    if os.path.exists(ARQ_DB):
        os.remove(ARQ_DB)
        print("Banco anterior apagado.")
    con = sqlite3.connect(ARQ_DB)
    con.executescript(parte_tabelas)
    # Para a carga ser rápida: sem diário e sem checagem de chave estrangeira linha a linha
    # (a integridade é conferida no final com PRAGMA foreign_key_check).
    con.execute("PRAGMA foreign_keys = OFF")
    con.execute("PRAGMA journal_mode = OFF")
    con.execute("PRAGMA synchronous = OFF")
    con.execute("PRAGMA cache_size = -200000")

    print(f"Importando {len(caminhos)} arquivo(s) para {os.path.relpath(ARQ_DB, RAIZ)}")
    total = 0
    inicio = time.time()
    for i, caminho in enumerate(caminhos, start=1):
        t0 = time.time()
        n = importar_arquivo(con, caminho)
        total += n
        print(f"[{i}/{len(caminhos)}] {os.path.basename(caminho)}: {n} linhas ({time.time() - t0:.0f}s)", flush=True)

    print("Criando índices...", flush=True)
    con.executescript(parte_indices)
    con.execute("ANALYZE")

    print("\nConferência:")
    no_banco = con.execute("SELECT COUNT(*) FROM carteira").fetchone()[0]
    print(f"  Linhas lidas dos CSVs: {total} | linhas na tabela carteira: {no_banco} "
          f"-> {'OK' if total == no_banco else 'DIFERENTE!'}")
    problemas = con.execute("PRAGMA foreign_key_check").fetchall()
    print(f"  Integridade referencial: {'OK' if not problemas else f'{len(problemas)} problema(s)'}")

    print("\nTabelas:")
    for tabela in ["periodo", "uf", "tipo_cliente", "segmento", "cnae_ocupacao", "porte",
                   "modalidade", "submodalidade", "origem", "indexador", "carteira"]:
        print(f"  {tabela}: {con.execute(f'SELECT COUNT(*) FROM {tabela}').fetchone()[0]}")
    con.close()
    print(f"\nPronto em {time.time() - inicio:.0f}s. Tamanho do banco: {os.path.getsize(ARQ_DB) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
