"""Gráficos da apresentação (vídeo). Rode depois de `python analise.py`:

    python graficos_apresentacao.py

Lê dados/limpos/*.csv e resultados/numeros.json e salva figuras/slide_*.png.
Nenhum número aqui é digitado à mão: tudo vem dos arquivos gerados pela análise.
"""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter
from statsmodels.stats.power import TTestPower

RAIZ = pathlib.Path(__file__).parent
FIG = RAIZ / "figuras"
N = json.loads((RAIZ / "resultados" / "numeros.json").read_text(encoding="utf-8"))
tarefas = pd.read_csv(RAIZ / "dados" / "limpos" / "tarefas_limpas.csv")
devs = pd.read_csv(RAIZ / "dados" / "limpos" / "medias_por_desenvolvedor.csv")

COR_IA, COR_SEM, CINZA, TINTA = "#2a78d6", "#eb6834", "#6b7280", "#1f2430"
DPI = 150
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": "#9aa0a6",
                     "axes.linewidth": 0.8, "xtick.color": "#3d4451", "ytick.color": "#3d4451",
                     "axes.labelcolor": TINTA, "text.color": TINTA})


def br(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",").replace("-", "−")


def pct(r):
    v = 100 * (r - 1)
    return ("+" if v >= 0 else "−") + br(abs(v)) + "%"


def limpar(ax):
    ax.spines[["top", "right"]].set_visible(False)


# ---------------------------------------------------------------- 1. distribuição
def distribuicao():
    fig, axes = plt.subplots(2, 1, figsize=(1000 / DPI, 640 / DPI), sharex=True)
    bins = np.logspace(np.log10(2), np.log10(1800), 26)
    for ax, (cond, cor) in zip(axes, [("Sem IA", COR_SEM), ("Com IA", COR_IA)]):
        t = tarefas.loc[tarefas.condicao == cond, "t"]
        ax.hist(t, bins=bins, color=cor, alpha=0.85, edgecolor="white", linewidth=0.8)
        med = t.median()
        ax.axvline(med, color=TINTA, lw=1.5, ls="--")
        ax.text(med * 1.06, ax.get_ylim()[1] * 0.85, f"mediana {br(med, 0)} min", fontsize=12,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 2, "alpha": 0.9})
        ax.set_ylabel("tarefas")
        ax.set_title(f"{cond} (n = {len(t)})", loc="left", fontsize=13, color=TINTA)
        limpar(ax)
    axes[1].set_xscale("log")
    ticks = [5, 10, 30, 60, 120, 300, 600, 1500]
    axes[1].xaxis.set_major_locator(FixedLocator(ticks))
    axes[1].xaxis.set_major_formatter(FixedFormatter([str(t) for t in ticks]))
    axes[1].xaxis.set_minor_formatter(NullFormatter())
    axes[1].set_xlabel("minutos até abrir o pull request (escala log)")
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "slide_distribuicao.png", dpi=DPI)
    plt.close(fig)


# ---------------------------------------------------------------- 2. os 55 devs
COR_R1, COR_R2 = "#7a5cc4", "#1a9e8f"


def forest():
    d = devs.sort_values("razao").reset_index(drop=True)
    C = N["confirmatoria"]
    fig, ax = plt.subplots(figsize=(1664 / DPI, 720 / DPI))
    xs = np.arange(len(d))
    cores = [COR_R1 if r == "Rodada 1" else COR_R2 for r in d["rodada"]]
    ax.vlines(xs, 1, d["razao"], color="#d0d4da", lw=1.2, zorder=1)
    ax.scatter(xs, d["razao"], s=46, c=cores, zorder=3, edgecolors="white", linewidths=0.6)
    ax.axhline(1, color=TINTA, lw=1.2)
    lo, hi = C["ic_razao"]
    ax.axhspan(lo, hi, color=COR_IA, alpha=0.12, zorder=0)
    ax.axhline(C["razao"], color=COR_IA, lw=2, ls="--")
    ax.text(1, 3.2, f"linha tracejada: média dos {C['n']} = ×{br(C['razao'], 2)}\nfaixa azul: IC 95% de {br(lo, 2)} a {br(hi, 2)}",
            ha="left", fontsize=12, color=COR_IA, fontweight="bold")
    ax.set_yscale("log")
    ticks = [0.125, 0.25, 0.5, 1, 2, 4, 8]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_major_formatter(FixedFormatter(["0,125", "0,25", "0,5", "1", "2", "4", "8"]))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_ylim(0.1, 12)
    ax.set_xticks([])
    ax.set_xlim(-1, len(d))
    ax.set_xlabel(f"cada ponto é um desenvolvedor, do mais rápido ao mais lento com IA ({int((d.razao > 1).sum())} de {len(d)} mais lentos)")
    ax.set_ylabel("tempo com IA ÷ sem IA (log)")
    ax.text(0, 0.13, "↓ mais rápido com IA", fontsize=12, color=COR_IA)
    ax.text(0, 8.5, "↑ mais lento com IA", fontsize=12, color=TINTA)
    h1 = ax.scatter([], [], s=46, color=COR_R1); h2 = ax.scatter([], [], s=46, color=COR_R2)
    ax.legend([h1, h2], [f"rodada 1, início de 2025 ({N['n_devs_r1']} devs)", f"rodada 2, fim de 2025 ({N['n_devs_r2']} devs)"],
              loc="upper left", bbox_to_anchor=(0.18, 1.0), frameon=False, fontsize=12, ncol=2)
    limpar(ax)
    ax.spines["bottom"].set_visible(False)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "slide_devs.png", dpi=DPI)
    plt.close(fig)


# ---------------------------------------------------------------- 2b. as rodadas
def rodadas():
    S, C = N["sensibilidade"], N["confirmatoria"]
    linhas = [(f"Rodada 1 · início de 2025 · {S['rodada1']['n']} devs", S["rodada1"], COR_R1),
              (f"Rodada 2 · fim de 2025 · {S['rodada2']['n']} devs", S["rodada2"], COR_R2),
              (f"Base combinada · {C['n']} devs (principal)", C, TINTA)]
    fig, ax = plt.subplots(figsize=(1664 / DPI, 470 / DPI))
    ax.axvspan(-60, 0, color="#eef4fc", zorder=0)
    ax.axvline(0, color=TINTA, lw=1.2)
    for i, (rot, r, cor) in enumerate(linhas):
        y = len(linhas) - 1 - i
        lo, hi = (100 * (v - 1) for v in r["ic_razao"])
        ax.plot([lo, hi], [y, y], color=cor, lw=5, solid_capstyle="butt")
        ax.scatter(100 * (r["razao"] - 1), y, s=200 if i == 2 else 150, color=cor, zorder=3, edgecolors="white", linewidths=1.2)
        ax.text(hi + 2, y, f"{pct(r['razao'])}  (IC {pct(r['ic_razao'][0])} a {pct(r['ic_razao'][1])}; p = {br(r['p_uni'], 3)})",
                va="center", fontsize=12, color=cor, fontweight="bold" if i == 2 else "normal")
    ax.set_yticks(range(len(linhas)))
    ax.set_yticklabels([l[0] for l in linhas][::-1], fontsize=12.5)
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.set_xlim(-30, 178)
    ax.set_ylim(-0.6, len(linhas) - 0.4)
    ax.set_xlabel("variação do tempo com IA permitida (%), teste t pareado por desenvolvedor")
    ax.text(-28, len(linhas) - 0.55, "IA mais rápida", fontsize=12, color=COR_IA)
    limpar(ax)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "slide_rodadas.png", dpi=DPI)
    plt.close(fig)


# ---------------------------------------------------------------- 3. análises comparadas
def comparacao():
    C, E = N["confirmatoria"], N["exploratorias"]
    S = N["sensibilidade"]
    linhas = [
        ("Previsão dos devs, antes do sorteio", E["previsao"], None, CINZA),
        ("Regressão dos autores, rodada 2", 1 + E["reg_r2"]["efeito"], (1 + E["reg_r2"]["ic"][0], 1 + E["reg_r2"]["ic"][1]), CINZA),
        ("Regressão dos autores, rodada 1", 1 + E["reg_r1"]["efeito"], (1 + E["reg_r1"]["ic"][0], 1 + E["reg_r1"]["ic"][1]), CINZA),
        (f"Por tarefa, sem parear (Welch, {N['n_tarefas']} tarefas)", E["welch_razao"], tuple(E["welch_ic"]), CINZA),
        (f"Pareado, só rodada 2 ({S['rodada2']['n']} devs)", S["rodada2"]["razao"], tuple(S["rodada2"]["ic_razao"]), CINZA),
        (f"Pareado, só rodada 1 ({S['rodada1']['n']} devs)", S["rodada1"]["razao"], tuple(S["rodada1"]["ic_razao"]), CINZA),
        (f"Principal: pareado, {C['n']} devs", C["razao"], tuple(C["ic_razao"]), COR_IA),
    ]
    fig, ax = plt.subplots(figsize=(1664 / DPI, 700 / DPI))
    ax.axvspan(-60, 0, color="#eef4fc", zorder=0)
    ax.axvline(0, color=TINTA, lw=1.2)
    for i, (rot, r, ic, cor) in enumerate(linhas):
        x = 100 * (r - 1)
        if ic:
            ax.plot([100 * (ic[0] - 1), 100 * (ic[1] - 1)], [i, i], color=cor, lw=4, solid_capstyle="butt")
            txt = f"{pct(r)}   (IC {pct(ic[0])} a {pct(ic[1])})"
            ax.scatter(x, i, s=160, color=cor, zorder=3)
        else:
            txt = f"{pct(r)}   (o que eles esperavam)"
            ax.scatter(x, i, s=160, facecolor="white", edgecolor=cor, linewidth=2.5, zorder=3)
        ax.text(1.5, i + 0.3, txt, ha="left", fontsize=12, color=TINTA if cor == CINZA else cor,
                fontweight="bold" if cor == COR_IA else "normal")
    ax.set_yticks(range(len(linhas)))
    ax.set_yticklabels([l[0] for l in linhas], fontsize=12.5)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.set_xlim(-45, 95)
    ax.set_ylim(-0.6, len(linhas) - 0.2)
    ax.set_xlabel("variação do tempo com IA permitida (%)")
    ax.text(-43, -0.5, "IA mais rápida", fontsize=12, color=COR_IA)
    ax.text(93, -0.5, "IA mais lenta", fontsize=12, color=TINTA, ha="right")
    limpar(ax)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "slide_comparacao.png", dpi=DPI)
    plt.close(fig)


# ---------------------------------------------------------------- 4. poder
def poder():
    P = N["planejamento"]
    ns = np.arange(4, 91)
    pw = [TTestPower().power(effect_size=P["dz_alvo"], nobs=n, alpha=0.05, alternative="larger") for n in ns]
    fig, ax = plt.subplots(figsize=(900 / DPI, 560 / DPI))
    ax.plot(ns, pw, color=COR_IA, lw=2.5)
    ax.axhline(0.8, color=CINZA, lw=1, ls="--")
    for n, cor, rot, off in ((N["confirmatoria"]["n"], TINTA, "base combinada", (10, -50)),
                             (P["n_necessario"], COR_IA, "para chegar a 0,80", (-150, 14))):
        p_n = TTestPower().power(effect_size=P["dz_alvo"], nobs=n, alpha=0.05, alternative="larger")
        ax.scatter(n, p_n, s=90, color=cor, zorder=3)
        ax.annotate(f"{rot}\n{n} devs → poder {br(p_n, 2)}", (n, p_n), xytext=off,
                    textcoords="offset points", fontsize=12, color=cor)
    ax.set_ylim(0, 1)
    ax.set_xlim(0, 90)
    ax.set_xlabel("número de desenvolvedores")
    ax.set_ylabel("poder (chance de detectar)")
    ax.set_title("Detectar uma redução de 20% no tempo (α = 0,05)", loc="left", fontsize=13)
    ax.yaxis.set_major_locator(FixedLocator([0, 0.2, 0.4, 0.6, 0.8, 1]))
    ax.yaxis.set_major_formatter(FixedFormatter(["0", "0,2", "0,4", "0,6", "0,8", "1"]))
    limpar(ax)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "slide_poder.png", dpi=DPI)
    plt.close(fig)


# ---------------------------------------------------------------- 5. pergunta 2 (k = 4 grupos)
def k_grupos():
    from scipy import stats
    kg = pd.read_csv(RAIZ / "dados" / "limpos" / "k_grupos.csv")
    ordem = ["Curta·Sem IA", "Curta·Com IA", "Longa·Sem IA", "Longa·Com IA"]
    fig, ax = plt.subplots(figsize=(900 / DPI, 600 / DPI))
    xs = [0, 0.8, 2.2, 3.0]
    for x, g in zip(xs, ordem):
        r = kg.loc[kg.grupo == g, "r"].to_numpy()
        m, ep = r.mean(), r.std(ddof=1) / np.sqrt(len(r))
        tq = stats.t.ppf(0.975, len(r) - 1)
        cor = COR_IA if "Com IA" in g else COR_SEM
        jit = np.random.default_rng(2026).uniform(-0.18, 0.18, len(r))
        ax.scatter(x + jit, np.exp(r), s=10, color=cor, alpha=0.25, linewidths=0)
        ax.errorbar(x, np.exp(m), yerr=[[np.exp(m) - np.exp(m - tq * ep)], [np.exp(m + tq * ep) - np.exp(m)]],
                    fmt="o", color=TINTA, ecolor=TINTA, elinewidth=2, capsize=6, markersize=9, zorder=4)
        ax.text(x, 0.068, f"n = {len(r)}", ha="center", fontsize=11, color=CINZA)
    ax.axhline(1, color=TINTA, lw=1, ls="--")
    ax.text(3.45, 1.04, "igual ao previsto", fontsize=11, color=CINZA, ha="right")
    ax.set_yscale("log")
    ticks = [0.125, 0.25, 0.5, 1, 2, 4, 8]
    ax.yaxis.set_major_locator(FixedLocator(ticks))
    ax.yaxis.set_major_formatter(FixedFormatter(["0,125", "0,25", "0,5", "1", "2", "4", "8"]))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_ylim(0.06, 12)
    ax.set_xticks(xs)
    ax.set_xticklabels(["sem IA", "com IA", "sem IA", "com IA"])
    ax.text(0.4, 9.5, "tarefas curtas", ha="center", fontsize=12, fontweight="bold")
    ax.text(2.6, 9.5, "tarefas longas", ha="center", fontsize=12, fontweight="bold")
    ax.set_ylabel("tempo real ÷ previsto sem IA (log)")
    ax.set_xlim(-0.5, 3.5)
    limpar(ax)
    fig.tight_layout(pad=0.4)
    fig.savefig(FIG / "slide_kgrupos.png", dpi=DPI)
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    distribuicao()
    forest()
    rodadas()
    comparacao()
    poder()
    k_grupos()
    print("Gráficos salvos em figuras/slide_*.png")
