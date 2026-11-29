# =====================================================================
# Projeto de Banco de Dados I - Inadimplência no crédito brasileiro
# Parte: gráficos das duas perguntas do projeto
#
# Este código foi feito com ajuda de IA (Claude, da Anthropic) e revisado pela equipe.
# Link público da conversa: [colar aqui o link]
#
# O que faz:
# 1. Lê o banco banco_de_dados/scr_inadimplencia.db (gerado pelo 02_importar_dados.py).
# 2. Gera 5 gráficos em docs/img/ (usados no README):
#    - Pergunta 1: taxa de inadimplência por modalidade, mês a mês
#    - Pergunta 2: carteira ativa x taxa total, inadimplência por modalidade
#      e participação de cada modalidade no volume x na inadimplência
#    - Extra: pessoa física x pessoa jurídica
#
# Uso (na raiz do projeto): python codigos/gerar_graficos.py
# Precisa de: pandas e matplotlib (pip install -r requirements.txt)
# =====================================================================
import os
import sqlite3
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")  # gera arquivos sem abrir janela
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ_DB = os.path.join(RAIZ, "banco_de_dados", "scr_inadimplencia.db")
PASTA_IMG = os.path.join(RAIZ, "docs", "img")
os.makedirs(PASTA_IMG, exist_ok=True)

MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
VERMELHO = "#B3261E"
CINZA = "#37474F"
CLARO = "#B0BEC5"

plt.rcParams.update({
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.alpha": 0.25,
    "axes.titleweight": "bold",
})

if not os.path.exists(ARQ_DB):
    sys.exit("Banco não encontrado. Rode antes: python banco_de_dados/02_importar_dados.py")
con = sqlite3.connect(ARQ_DB)


def curto(nome):
    """Encurta nomes de modalidade muito longos para caber nos gráficos."""
    nome = nome.split("  (")[0].strip()
    return (nome.replace("Financiamentos de infraestrutura e desenvolvimento", "Financ. de infraestrutura")
                .replace("Financiamentos de títulos e valores mobiliários", "Financ. de títulos e valores mob.")
                .replace("Financiamentos com interveniência", "Financ. com interveniência"))


def salvar(fig, nome):
    caminho = os.path.join(PASTA_IMG, nome)
    fig.savefig(caminho, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Gráfico salvo: docs/img/{nome}")


# ---------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------
por_mod_mes = pd.read_sql("""
    SELECT p.mes, m.nome AS modalidade,
           SUM(c.carteira_ativa) AS ativa, SUM(c.carteira_inadimplencia) AS inad
    FROM carteira c
    JOIN periodo p ON p.id = c.periodo_id
    JOIN submodalidade sm ON sm.id = c.submodalidade_id
    JOIN modalidade m ON m.id = sm.modalidade_id
    GROUP BY p.mes, m.nome""", con)
por_mod_mes["modalidade"] = por_mod_mes["modalidade"].map(curto)
por_mod_mes["taxa"] = 100 * por_mod_mes["inad"] / por_mod_mes["ativa"]

total = por_mod_mes.groupby("mes")[["ativa", "inad"]].sum()
total["taxa"] = 100 * total["inad"] / total["ativa"]

PRIM, ULT = int(por_mod_mes["mes"].min()), int(por_mod_mes["mes"].max())   # primeiro e último mês do banco
ROTULOS = [MESES[m - 1] for m in sorted(total.index)]
ULTIMO = len(ROTULOS) - 1

# ---------------------------------------------------------------------
# Gráfico 1 - Pergunta 1: taxa por modalidade, mês a mês
# ---------------------------------------------------------------------
ordem = (por_mod_mes[por_mod_mes["mes"] == ULT].sort_values("ativa", ascending=False)["modalidade"].tolist())
n = len(ordem)
colunas = 4
linhas = -(-n // colunas)
fig, eixos = plt.subplots(linhas, colunas, figsize=(14, 2.9 * linhas))
eixos = eixos.flatten()
for ax, mod in zip(eixos, ordem):
    d = por_mod_mes[por_mod_mes["modalidade"] == mod].sort_values("mes")
    ax.plot(d["mes"], d["taxa"], marker="o", markersize=3.5, color=VERMELHO, linewidth=2)
    ax.set_ylim(0, max(d["taxa"].max() * 1.35, 1.0))  # mínimo de 1% para não exagerar variações minúsculas
    ax.set_xlim(-0.2, 12.9)
    marcas = sorted(set(range(PRIM, ULT + 1, 3)) | {ULT})
    ax.set_xticks(marcas)
    ax.set_xticklabels([MESES[m - 1] for m in marcas])
    ax.set_title("\n".join(textwrap.wrap(mod, 30)), fontsize=9.5)
    ax.annotate(f"{d['taxa'].iloc[0]:.2f}%", (d["mes"].iloc[0], d["taxa"].iloc[0]), textcoords="offset points",
                xytext=(0, 7), ha="center", fontsize=8, color=CINZA)
    ax.annotate(f"{d['taxa'].iloc[-1]:.2f}%", (d["mes"].iloc[-1], d["taxa"].iloc[-1]), textcoords="offset points",
                xytext=(0, 7), ha="center", fontsize=8, color=CINZA, fontweight="bold")
for ax in eixos[n:]:
    ax.axis("off")
fig.suptitle("Pergunta 1: taxa de inadimplência por modalidade de crédito, 2025 (%)", fontsize=14, fontweight="bold", y=1.0)
fig.text(0.5, 0.0, "Taxa = carteira de inadimplência ÷ carteira ativa. Cada gráfico tem escala própria (mínimo de 1%); "
         "modalidades ordenadas pelo tamanho da carteira em dezembro.", ha="center", fontsize=9, color=CINZA)
fig.tight_layout(rect=(0, 0.02, 1, 0.98))
salvar(fig, "p1_taxa_por_modalidade.png")

# ---------------------------------------------------------------------
# Gráfico 2 - Pergunta 2: carteira ativa total x taxa total
# ---------------------------------------------------------------------
fig, ax1 = plt.subplots(figsize=(10, 5))
ax1.bar(ROTULOS, total["ativa"] / 1e12, color=CLARO, label="Carteira ativa (R$ trilhões)")
ax1.set_ylabel("Carteira ativa (R$ trilhões)")
ax1.set_ylim(0, total["ativa"].max() / 1e12 * 1.25)
ax2 = ax1.twinx()
ax2.plot(ROTULOS, total["taxa"], color=VERMELHO, marker="o", linewidth=2.5, label="Taxa de inadimplência (%)")
ax2.set_ylabel("Taxa de inadimplência (%)", color=VERMELHO)
ax2.set_ylim(0, total["taxa"].max() * 1.5)
ax2.spines["right"].set_visible(True)
ax2.grid(False)
for i in sorted({0, ULTIMO}):
    ax1.text(i, total["ativa"].iloc[i] / 1e12 + 0.1, f"R$ {total['ativa'].iloc[i] / 1e12:.2f} tri", ha="center", fontsize=9, color=CINZA)
    ax2.annotate(f"{total['taxa'].iloc[i]:.2f}%", (i, total["taxa"].iloc[i]), textcoords="offset points",
                 xytext=(0, 9), ha="center", fontsize=10, color=VERMELHO, fontweight="bold")
ax1.set_title("Pergunta 2: volume da carteira ativa e taxa de inadimplência, 2025", fontsize=13)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False)
salvar(fig, "p2_carteira_e_taxa_total.png")

# ---------------------------------------------------------------------
# Gráfico 3 - Pergunta 2: inadimplência por modalidade, mês a mês (R$ bilhões)
# ---------------------------------------------------------------------
principais = (por_mod_mes[por_mod_mes["mes"] == ULT].sort_values("inad", ascending=False)["modalidade"].head(4).tolist())
pivo = por_mod_mes.assign(grupo=por_mod_mes["modalidade"].where(por_mod_mes["modalidade"].isin(principais), "Demais modalidades"))
pivo = pivo.groupby(["mes", "grupo"])["inad"].sum().unstack() / 1e9
pivo = pivo[principais + ["Demais modalidades"]]
cores = [VERMELHO, "#E57373", "#8D6E63", "#546E7A", CLARO]
fig, ax = plt.subplots(figsize=(10, 5.5))
base = pd.Series(0.0, index=pivo.index)
for col, cor in zip(pivo.columns, cores):
    ax.bar(ROTULOS, pivo[col], bottom=base, label=col, color=cor)
    base += pivo[col]
ax.set_ylabel("Carteira de inadimplência (R$ bilhões)")
ax.set_title("Pergunta 2: valores inadimplidos por modalidade, 2025", fontsize=13)
ax.legend(frameon=False, loc="upper left")
for i in sorted({0, ULTIMO}):
    ax.text(i, base.iloc[i] + 4, f"R$ {base.iloc[i]:.0f} bi", ha="center", fontsize=9, color=CINZA, fontweight="bold")
ax.set_ylim(0, base.max() * 1.15)
salvar(fig, "p2_inadimplencia_por_modalidade.png")

# ---------------------------------------------------------------------
# Gráfico 4 - Pergunta 2: participação no volume x na inadimplência (dezembro)
# ---------------------------------------------------------------------
dez = por_mod_mes[por_mod_mes["mes"] == ULT].copy()  # último mês do banco
dez["pct_carteira"] = 100 * dez["ativa"] / dez["ativa"].sum()
dez["pct_inad"] = 100 * dez["inad"] / dez["inad"].sum()
dez = dez.sort_values("pct_carteira", ascending=False)
top = dez.head(5)
demais = pd.DataFrame({"modalidade": ["Demais modalidades"], "pct_carteira": [dez["pct_carteira"].iloc[5:].sum()],
                       "pct_inad": [dez["pct_inad"].iloc[5:].sum()]})
d = pd.concat([top, demais], ignore_index=True).iloc[::-1]
fig, ax = plt.subplots(figsize=(10, 5.2))
y = range(len(d))
ax.barh([i + 0.2 for i in y], d["pct_carteira"], height=0.38, color=CLARO, label="% da carteira ativa")
ax.barh([i - 0.2 for i in y], d["pct_inad"], height=0.38, color=VERMELHO, label="% da inadimplência")
ax.set_yticks(list(y))
ax.set_yticklabels(["\n".join(textwrap.wrap(m, 28)) for m in d["modalidade"]])
for i, (a, b) in enumerate(zip(d["pct_carteira"], d["pct_inad"])):
    ax.text(a + 0.8, i + 0.2, f"{a:.1f}%", va="center", fontsize=9, color=CINZA)
    ax.text(b + 0.8, i - 0.2, f"{b:.1f}%", va="center", fontsize=9, color=VERMELHO, fontweight="bold")
ax.set_xlim(0, max(d["pct_carteira"].max(), d["pct_inad"].max()) * 1.15)
ax.set_xlabel("Participação no total (%)")
ax.set_title(f"Pergunta 2: quanto cada modalidade pesa no volume x na inadimplência ({MESES[ULT - 1].lower()}/2025)", fontsize=12.5)
ax.legend(frameon=False, loc="lower right")
ax.grid(axis="y", visible=False)
salvar(fig, "p2_participacao_volume_inadimplencia.png")

# ---------------------------------------------------------------------
# Gráfico 5 - Extra: pessoa física x pessoa jurídica
# ---------------------------------------------------------------------
pfpj = pd.read_sql("""
    SELECT p.mes, t.sigla AS tipo, SUM(c.carteira_ativa) AS ativa, SUM(c.carteira_inadimplencia) AS inad
    FROM carteira c
    JOIN periodo p ON p.id = c.periodo_id
    JOIN tipo_cliente t ON t.id = c.tipo_cliente_id
    GROUP BY p.mes, t.sigla""", con)
pfpj["taxa"] = 100 * pfpj["inad"] / pfpj["ativa"]
fig, ax = plt.subplots(figsize=(10, 4.8))
for tipo, cor, rotulo in (("PF", VERMELHO, "Pessoa física (PF)"), ("PJ", CINZA, "Pessoa jurídica (PJ)")):
    d = pfpj[pfpj["tipo"] == tipo].sort_values("mes")
    ax.plot(ROTULOS, d["taxa"], marker="o", color=cor, linewidth=2.5, label=rotulo)
    ax.annotate(f"{d['taxa'].iloc[0]:.2f}%", (0, d["taxa"].iloc[0]), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=9, color=cor)
    ax.annotate(f"{d['taxa'].iloc[-1]:.2f}%", (ULTIMO, d["taxa"].iloc[-1]), textcoords="offset points", xytext=(0, 9), ha="center", fontsize=9, color=cor, fontweight="bold")
ax.set_ylim(0, pfpj["taxa"].max() * 1.3)
ax.set_ylabel("Taxa de inadimplência (%)")
ax.set_title("Taxa de inadimplência: pessoa física x pessoa jurídica, 2025", fontsize=13)
ax.legend(frameon=False, loc="upper left")
salvar(fig, "extra_pf_x_pj.png")
con.close()
