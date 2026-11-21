"""Análise do Projeto Final MCEQ 12576 – IA × tempo de implementação (METR, 2 rodadas).

Vai dos dados brutos aos números e figuras do artigo. Executar depois de
`python baixar_dados.py`:

    python analise.py

Base (Adendo 2 do protocolo): rodada 1 do METR (início de 2025, 16 devs) +
rodada 2 (fim de 2025) sem os 10 devs que já estavam na rodada 1, para ninguém
ser contado duas vezes. Unidade do teste principal: desenvolvedor (bloco).

Saídas: dados/limpos/*.csv, resultados/resultados.txt, resultados/numeros.json,
figuras/figura1.png. A análise é determinística; a semente fica fixada mesmo
assim, por padrão da disciplina.
"""
import json
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.power import TTestPower

RAIZ = pathlib.Path(__file__).parent
BRUTO_R1 = RAIZ / "dados" / "brutos" / "rodada1_inicio2025.csv"
BRUTO_R2 = RAIZ / "dados" / "brutos" / "rodada2_fim2025.csv"
LIMPOS = RAIZ / "dados" / "limpos"
RES = RAIZ / "resultados"
FIG = RAIZ / "figuras"
ALFA = 0.05
rng = np.random.default_rng(2026)  # semente fixa (não usada: análise determinística)

COR_IA, COR_SEM = "#2a78d6", "#eb6834"  # paleta validada (CVD-safe)
COR_R1, COR_R2 = "#7a5cc4", "#1a9e8f"
linhas_saida: list[str] = []


def out(texto: str = "") -> None:
    print(texto)
    linhas_saida.append(texto)


# ---------------------------------------------------------------- 1. dados
def carregar_rodada1() -> pd.DataFrame:
    e = pd.read_csv(BRUTO_R1)
    return pd.DataFrame({
        "dev": "R1-" + e["dev_id"].astype(str),
        "rodada": "Rodada 1",
        "tarefa": e["issue_id"].astype(str),
        "ia": e["ai_treatment"].astype(int),
        "t": e["initial_implementation_time"],
        "t_rev": e["post_review_implementation_time"],
        "prev_sem": e["predicted_time_no_ai"],
        "prev_com": e["predicted_time_ai_allowed"],
        "painel": False,
    })


def carregar_rodada2() -> pd.DataFrame:
    l = pd.read_csv(BRUTO_R2)
    out(f"Rodada 2 bruta: {len(l)} tarefas; status: {l['status'].value_counts().to_dict()}")
    l = l[l["status"] == "complete"]  # mesma regra da rodada 1 (só concluídas)
    return pd.DataFrame({
        "dev": "R2-" + l["developerId"].astype(str),
        "rodada": "Rodada 2",
        "tarefa": l["id"].astype(str),
        "ia": (l["treatmentAssignment"] == "AI-allowed").astype(int),
        "t": l["initialImplementationTime"],
        "t_rev": l["postReviewImplementationTime"],
        "prev_sem": l["estimatedTimeWithoutAI"],
        "prev_com": l["estimatedTimeWithAI"],
        "painel": l["isPanelDeveloper"].astype(bool),
    })


def so_devs_com_as_duas(df: pd.DataFrame) -> pd.DataFrame:
    cond = df.groupby("dev")["ia"].nunique()
    return df[df["dev"].isin(cond[cond == 2].index)].copy()


def carregar_e_limpar() -> dict:
    r1, r2 = carregar_rodada1(), carregar_rodada2()
    todas = pd.concat([r1, r2], ignore_index=True)
    # Regras de exclusão definidas antes: tempo ausente ou <= 0 (log indefinido) e previsão <= 0.
    validos = todas["t"].notna() & (todas["t"] > 0) & (todas["prev_sem"] > 0)
    out(f"Tarefas concluídas nas duas rodadas: {len(todas)}; excluídas por tempo/previsão inválidos: {int((~validos).sum())}")
    todas = todas[validos].copy()
    todas["condicao"] = todas["ia"].map({1: "Com IA", 0: "Sem IA"})
    todas["log_t"] = np.log(todas["t"])
    # Os 10 devs do painel da rodada 2 já estavam na rodada 1 (IDs não ligáveis): saem da base combinada.
    bruto2 = pd.read_csv(BRUTO_R2)
    n_painel = bruto2.loc[bruto2["isPanelDeveloper"], "developerId"].nunique()
    tarefas = todas[~todas.painel].copy()          # descritiva, pergunta 2 e E1 (nível da tarefa)
    base = so_devs_com_as_duas(tarefas)             # pergunta 1 (pareado: só devs com as duas condições)
    r1v = so_devs_com_as_duas(todas[todas.rodada == "Rodada 1"])
    r2v = so_devs_com_as_duas(todas[todas.rodada == "Rodada 2"])
    LIMPOS.mkdir(parents=True, exist_ok=True)
    tarefas.to_csv(LIMPOS / "tarefas_limpas.csv", index=False)
    out(f"Devs do painel retirados da base combinada: {n_painel} ({int(todas.painel.sum())} tarefas)")
    out(f"BASE COMBINADA (tarefas): {tarefas.dev.nunique()} devs, {len(tarefas)} tarefas "
        f"({(tarefas.rodada=='Rodada 1').sum()} da rodada 1 + {(tarefas.rodada=='Rodada 2').sum()} da rodada 2)")
    out(f"BASE COMBINADA (pareada): {base.dev.nunique()} devs com as duas condições "
        f"({base[base.rodada=='Rodada 1'].dev.nunique()} da rodada 1 + {base[base.rodada=='Rodada 2'].dev.nunique()} novos da rodada 2), "
        f"{len(base)} tarefas")
    return {"tarefas": tarefas, "base": base, "r1": r1v, "r2": r2v, "n_painel": int(n_painel),
            "n_tarefas_painel": int(todas.painel.sum())}


# ------------------------------------------------------------ 2. descritiva
def descritiva(df: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for cond, g in df.groupby("condicao"):
        t = g["t"]
        q1, q3 = t.quantile([0.25, 0.75])
        linhas.append({
            "condicao": cond, "n_tarefas": len(t), "media_min": t.mean(), "mediana_min": t.median(),
            "dp_min": t.std(ddof=1), "q1_min": q1, "q3_min": q3, "iqr_min": q3 - q1,
            "cv_pct": 100 * t.std(ddof=1) / t.mean(), "assimetria_g1": stats.skew(t, bias=True),
            "media_geom_min": float(np.exp(g["log_t"].mean())),
            "outliers_iqr": int(((t < q1 - 1.5 * (q3 - q1)) | (t > q3 + 1.5 * (q3 - q1))).sum()),
        })
    tab = pd.DataFrame(linhas).set_index("condicao")
    RES.mkdir(exist_ok=True)
    tab.round(2).to_csv(RES / "descritiva.csv")
    out("\n== Estatística descritiva (base combinada; tempo de implementação inicial, min) ==")
    out(tab.round(2).T.to_string())
    return tab


# ------------------------------------------- 3. análise confirmatória (protocolo)
def por_desenvolvedor(df: pd.DataFrame) -> pd.DataFrame:
    m = df.groupby(["dev", "ia"])["log_t"].mean().unstack()
    m.columns = ["log_sem_ia", "log_com_ia"]
    n = df.groupby(["dev", "ia"]).size().unstack()
    m["n_sem_ia"], m["n_com_ia"] = n[0], n[1]
    m["d"] = m["log_com_ia"] - m["log_sem_ia"]
    m["razao"] = np.exp(m["d"])
    m["rodada"] = df.groupby("dev")["rodada"].first()
    return m


def teste_pareado(m: pd.DataFrame, rotulo: str, imprime: bool = True) -> dict:
    d = m["d"].to_numpy()
    n = len(d)
    sh = stats.shapiro(d)
    t_uni = stats.ttest_rel(m["log_com_ia"], m["log_sem_ia"], alternative="less")
    ic = stats.ttest_rel(m["log_com_ia"], m["log_sem_ia"]).confidence_interval(0.95)
    w = stats.wilcoxon(m["log_com_ia"], m["log_sem_ia"], alternative="less")
    res = {
        "n": n, "media_d": d.mean(), "dp_d": d.std(ddof=1), "t": t_uni.statistic, "gl": t_uni.df,
        "p_uni": t_uni.pvalue, "ic_log": (ic.low, ic.high), "razao": np.exp(d.mean()),
        "ic_razao": (np.exp(ic.low), np.exp(ic.high)), "dz": d.mean() / d.std(ddof=1),
        "shapiro_W": sh.statistic, "shapiro_p": sh.pvalue, "wilcoxon_W": w.statistic, "wilcoxon_p": w.pvalue,
        "devs_mais_lentos": int((d > 0).sum()), "usa_wilcoxon": bool(sh.pvalue < ALFA),
        "n_tarefas": int(m[["n_sem_ia", "n_com_ia"]].to_numpy().sum()),
    }
    if imprime:
        out(f"[{rotulo}] n = {n} devs, {res['n_tarefas']} tarefas | Shapiro W = {sh.statistic:.3f}, p = {sh.pvalue:.3f} | "
            f"t({t_uni.df:.0f}) = {t_uni.statistic:.3f}, p unilateral = {t_uni.pvalue:.3f} | "
            f"razão = {res['razao']:.3f} [IC95% {res['ic_razao'][0]:.3f}; {res['ic_razao'][1]:.3f}] | d_z = {res['dz']:.3f} | "
            f"Wilcoxon p = {w.pvalue:.3f} | mais lentos com IA: {res['devs_mais_lentos']} de {n}")
    return res


def confirmatoria(m: pd.DataFrame) -> dict:
    out("\n== Pergunta 1 – análise CONFIRMATÓRIA (base combinada, Adendo 2) ==")
    out(f"Tarefas por dev e condição: mín {int(m[['n_sem_ia','n_com_ia']].min().min())}, máx {int(m[['n_sem_ia','n_com_ia']].max().max())}")
    res = teste_pareado(m, "Combinada")
    regra = "Wilcoxon (normalidade rejeitada)" if res["usa_wilcoxon"] else "teste t pareado (normalidade não rejeitada)"
    out(f"Variação percentual: {100*(res['razao']-1):+.1f}% (IC 95%: [{100*(res['ic_razao'][0]-1):+.1f}%; {100*(res['ic_razao'][1]-1):+.1f}%])")
    out(f"Teste usado na decisão, pela regra do protocolo: {regra}")
    p_dec = res["wilcoxon_p"] if res["usa_wilcoxon"] else res["p_uni"]
    out(f"Decisão com α = {ALFA}: {'rejeita H0' if p_dec <= ALFA else 'NÃO rejeita H0'} (p = {p_dec:.3f})")
    return res


def sensibilidade(dados: dict) -> dict:
    out("\n== Pergunta 1 – SENSIBILIDADE (cada rodada separada, previsto no Adendo 2) ==")
    s1 = teste_pareado(por_desenvolvedor(dados["r1"]), "S1 Rodada 1 (início 2025)")
    s2 = teste_pareado(por_desenvolvedor(dados["r2"]), "S2 Rodada 2 (fim 2025, todos)")
    return {"rodada1": s1, "rodada2": s2}


# ------------------------------------------------- 4. análises exploratórias
def regressao_autores_r1(df: pd.DataFrame) -> dict:
    d = df.copy()
    d["t_rev"] = d["t_rev"].fillna(d["ia"].map(d.groupby("ia")["t_rev"].mean()))  # regra do artigo da rodada 1
    d["log_total"] = np.log(d["t"] + d["t_rev"])
    d["log_prev"] = np.log(d["prev_sem"])
    reg = smf.ols("log_total ~ ia + log_prev", data=d).fit()
    b, se = reg.params["ia"], reg.bse["ia"]
    z = stats.norm.ppf(0.975)
    return {"efeito": float(np.exp(b) - 1), "ic": (float(np.exp(b - z * se) - 1), float(np.exp(b + z * se) - 1)),
            "p": float(reg.pvalues["ia"]), "n_tarefas": int(len(d)), "n_devs": int(d.dev.nunique())}


def regressao_autores_r2() -> dict:
    """Reproduz regression.py da rodada 2 (todos os devs, tempo total, revisão ausente = 0, EP HC3)."""
    l = pd.read_csv(BRUTO_R2)
    l["t_rev"] = l["postReviewImplementationTime"].fillna(0)
    l["total"] = l["initialImplementationTime"] + l["t_rev"]
    l = l[(l["status"] == "complete") & (l["total"] > 0) & (l["estimatedTimeWithoutAI"] > 0)]
    d = pd.DataFrame({"dev": l["developerId"], "ia": (l["treatmentAssignment"] == "AI-allowed").astype(int),
                      "log_total": np.log(l["total"]), "log_prev": np.log(l["estimatedTimeWithoutAI"])})
    reg = smf.ols("log_total ~ ia + log_prev", data=d).fit(cov_type="HC3")
    b, se = reg.params["ia"], reg.bse["ia"]
    z = stats.norm.ppf(0.975)
    return {"efeito": float(np.exp(b) - 1), "ic": (float(np.exp(b - z * se) - 1), float(np.exp(b + z * se) - 1)),
            "p": float(reg.pvalues["ia"]), "n_tarefas": int(len(d)), "n_devs": int(d.dev.nunique())}


def exploratorias(dados: dict) -> dict:
    df = dados["tarefas"]
    out("\n== Análises EXPLORATÓRIAS (não confirmatórias) ==")
    ia, sem = df.loc[df.ia == 1, "log_t"], df.loc[df.ia == 0, "log_t"]
    w = stats.ttest_ind(ia, sem, equal_var=False, alternative="less")
    ic = stats.ttest_ind(ia, sem, equal_var=False).confidence_interval(0.95)
    n1, n2 = len(ia), len(sem)
    sp = np.sqrt(((n1 - 1) * ia.var(ddof=1) + (n2 - 1) * sem.var(ddof=1)) / (n1 + n2 - 2))
    d_cohen = (ia.mean() - sem.mean()) / sp
    out(f"E1 – Welch por tarefa (log, ignora o bloco): t = {w.statistic:.3f}, gl = {w.df:.1f}, p_uni = {w.pvalue:.3f}; "
        f"razão = {np.exp(ia.mean()-sem.mean()):.3f} [IC95% {np.exp(ic.low):.3f}; {np.exp(ic.high):.3f}]; d de Cohen = {d_cohen:.3f}")
    r1 = regressao_autores_r1(dados["r1"])
    r2 = regressao_autores_r2()
    out(f"E2a – Regressão dos autores, rodada 1 (tempo total, imputação pela média): efeito = {r1['efeito']:+.3f} "
        f"[IC95% {r1['ic'][0]:+.3f}; {r1['ic'][1]:+.3f}], p = {r1['p']:.3f}")
    out(f"E2b – Script dos autores, rodada 2 ({r2['n_devs']} devs, {r2['n_tarefas']} tarefas; tempo total, revisão ausente = 0, EP HC3): efeito = {r2['efeito']:+.3f} "
        f"[IC95% {r2['ic'][0]:+.3f}; {r2['ic'][1]:+.3f}], p = {r2['p']:.3f}")
    # E4: o efeito mudou entre as rodadas? Welch nas diferenças d dos devs de cada rodada (base pareada)
    m = por_desenvolvedor(dados["base"])
    d1, d2 = m.loc[m.rodada == "Rodada 1", "d"], m.loc[m.rodada == "Rodada 2", "d"]
    e4 = stats.ttest_ind(d2, d1, equal_var=False)
    ic4 = e4.confidence_interval(0.95)
    out(f"E4 – Rodada 2 × rodada 1 (Welch nas diferenças por dev, bilateral): razão = {np.exp(d2.mean()-d1.mean()):.3f} "
        f"[IC95% {np.exp(ic4.low):.3f}; {np.exp(ic4.high):.3f}], t = {e4.statistic:.3f}, gl = {e4.df:.1f}, p = {e4.pvalue:.3f}")
    prev = np.exp(np.mean(np.log(df["prev_com"]) - np.log(df["prev_sem"])))
    out(f"E3 – Previsão prévia dos devs (média geométrica IA/sem IA): {prev:.3f} ({100*(prev-1):+.1f}%)")
    return {"welch_p": w.pvalue, "welch_t": w.statistic, "welch_gl": w.df,
            "welch_razao": float(np.exp(ia.mean() - sem.mean())),
            "welch_ic": (float(np.exp(ic.low)), float(np.exp(ic.high))), "d_cohen": d_cohen,
            "reg_r1": r1, "reg_r2": r2, "previsao": prev,
            "rodadas": {"razao": float(np.exp(d2.mean() - d1.mean())), "ic": (float(np.exp(ic4.low)), float(np.exp(ic4.high))),
                        "t": float(e4.statistic), "gl": float(e4.df), "p": float(e4.pvalue)}}


# --------------------------------------------- 5. pergunta 2 (k = 4 grupos)
def analise_k_grupos(df: pd.DataFrame) -> dict:
    """Adendo 1 (12/11), aplicado à base combinada pelo Adendo 2: k = 4 grupos, tamanho × condição."""
    out("\n== Pergunta 2: tamanho da tarefa × condição, k = 4 grupos (base combinada) ==")
    d = df.copy()
    mediana_prev = d["prev_sem"].median()
    d["tamanho"] = np.where(d["prev_sem"] <= mediana_prev, "Curta", "Longa")
    d["grupo"] = d["tamanho"] + "·" + d["condicao"]
    d["r"] = np.log(d["t"] / d["prev_sem"])
    ordem = ["Curta·Sem IA", "Curta·Com IA", "Longa·Sem IA", "Longa·Com IA"]
    amostras = [d.loc[d.grupo == g, "r"].to_numpy() for g in ordem]
    d[["dev", "rodada", "tarefa", "tamanho", "condicao", "grupo", "r"]].to_csv(LIMPOS / "k_grupos.csv", index=False)
    out(f"Corte de tamanho: mediana da previsão sem IA = {mediana_prev:.0f} min")
    desc = []
    for g, a in zip(ordem, amostras):
        desc.append({"grupo": g, "n": len(a), "media_r": a.mean(), "dp_r": a.std(ddof=1), "mediana_r": float(np.median(a)),
                     "razao_media": float(np.exp(a.mean()))})
        out(f"  {g:13s} n = {len(a):3d}  média r = {a.mean():+.3f}  dp = {a.std(ddof=1):.3f}  (razão real/previsto = {np.exp(a.mean()):.3f})")
    tudo = np.concatenate(amostras)
    resid = np.concatenate([a - a.mean() for a in amostras])
    sh = stats.shapiro(resid)
    lev = stats.levene(*amostras, center="median")
    out(f"Pressupostos: Shapiro-Wilk nos resíduos W = {sh.statistic:.3f}, p = {sh.pvalue:.3g}; Levene F = {lev.statistic:.3f}, p = {lev.pvalue:.3f}")
    an = stats.f_oneway(*amostras)
    n_tot, k = len(tudo), len(amostras)
    eta2 = sum(len(a) * (a.mean() - tudo.mean()) ** 2 for a in amostras) / ((tudo - tudo.mean()) ** 2).sum()
    out(f"ANOVA de um fator: F({k - 1}, {n_tot - k}) = {an.statistic:.3f}, p = {an.pvalue:.3g}, η² = {eta2:.3f}")
    kw = stats.kruskal(*amostras)
    out(f"Kruskal-Wallis: H({k - 1}) = {kw.statistic:.3f}, p = {kw.pvalue:.3g}")
    significativo = an.pvalue < ALFA
    tk = stats.tukey_hsd(*amostras)
    ic = tk.confidence_interval(0.95)
    pares = []
    for i in range(k):
        for j in range(i + 1, k):
            pares.append({"par": f"{ordem[j]} − {ordem[i]}", "dif": float(amostras[j].mean() - amostras[i].mean()),
                          "razao": float(np.exp(amostras[j].mean() - amostras[i].mean())),
                          "p_tukey": float(tk.pvalue[j, i]), "ic": (float(ic.low[j, i]), float(ic.high[j, i])),
                          "ic_razao": (float(np.exp(ic.low[j, i])), float(np.exp(ic.high[j, i])))})
    out(f"Tukey HSD ({'confirmatório: ANOVA significativa' if significativo else 'só descritivo: ANOVA não significativa'}):")
    for pr in pares:
        out(f"  {pr['par']:30s} razão = {pr['razao']:.3f}  IC95% [{pr['ic_razao'][0]:.3f}; {pr['ic_razao'][1]:.3f}]  p ajustado = {pr['p_tukey']:.3f}")

    def cohen(a, b):
        sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
        return (a.mean() - b.mean()) / sp

    contrastes = {}
    for tam, (i_sem, i_com) in {"Curta": (0, 1), "Longa": (2, 3)}.items():
        a, b = amostras[i_com], amostras[i_sem]
        dif = a.mean() - b.mean()
        lo, hi = float(ic.low[i_com, i_sem]), float(ic.high[i_com, i_sem])
        contrastes[tam] = {"dif": float(dif), "razao": float(np.exp(dif)), "ic_razao": (float(np.exp(lo)), float(np.exp(hi))),
                           "d_cohen": float(cohen(a, b)), "p_tukey": float(tk.pvalue[i_com, i_sem])}
        out(f"Contraste {tam}: com IA ÷ sem IA = {np.exp(dif):.3f} (IC95% Tukey [{np.exp(lo):.3f}; {np.exp(hi):.3f}]), "
            f"d de Cohen = {cohen(a, b):+.3f}, p Tukey = {tk.pvalue[i_com, i_sem]:.3f}")
    out(f"Decisão (α = {ALFA}): {'rejeita H0₂' if significativo else 'NÃO rejeita H0₂'} (ANOVA p = {an.pvalue:.3g})")
    return {"mediana_prev": float(mediana_prev), "grupos": desc, "shapiro_W": float(sh.statistic), "shapiro_p": float(sh.pvalue),
            "levene_F": float(lev.statistic), "levene_p": float(lev.pvalue), "F": float(an.statistic), "gl1": k - 1,
            "gl2": n_tot - k, "p_anova": float(an.pvalue), "eta2": float(eta2), "H": float(kw.statistic), "p_kw": float(kw.pvalue),
            "significativo": bool(significativo), "tukey": pares, "contrastes": contrastes, "n_tarefas": int(n_tot)}


def planejamento(res: dict, res_r1: dict) -> dict:
    """Poder do teste principal (não é teste de hipótese)."""
    def calc(r):
        ef = abs(np.log(0.80)) / r["dp_d"]
        n = TTestPower().solve_power(effect_size=ef, alpha=ALFA, power=0.80, alternative="larger")
        pw = TTestPower().power(effect_size=ef, nobs=r["n"], alpha=ALFA, alternative="larger")
        return ef, int(np.ceil(n)), float(pw)
    ef, n, pw = calc(res)
    _, n1, pw1 = calc(res_r1)
    out(f"\nPoder: para detectar redução de 20% (dp(d) = {res['dp_d']:.3f}; d_z = {ef:.2f}) com poder 80%: "
        f"n = {n} devs; poder com n = {res['n']}: {pw:.2f} (só rodada 1, n = 16: {pw1:.2f})")
    return {"n_necessario": n, "poder_atual": pw, "dz_alvo": float(ef), "poder_r1": pw1, "n_necessario_r1": n1}


# ------------------------------------------------------------------ 6. figura
def figura(df: pd.DataFrame, res: dict, sens: dict) -> None:
    plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans", "axes.edgecolor": "#888",
                         "axes.linewidth": 0.6, "xtick.color": "#444", "ytick.color": "#444"})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.4, 2.1), gridspec_kw={"width_ratios": [1, 1.25]})
    ordem = [("Sem IA", COR_SEM), ("Com IA", COR_IA)]
    dados = [df.loc[df.condicao == c, "t"] for c, _ in ordem]
    bp = a1.boxplot(dados, widths=0.5, patch_artist=True, showfliers=True,
                    medianprops={"color": "#222", "linewidth": 1.2}, whiskerprops={"linewidth": 0.7},
                    capprops={"linewidth": 0.7},
                    flierprops={"marker": "o", "markersize": 2, "markerfacecolor": "#777", "markeredgewidth": 0})
    for caixa, (_, cor) in zip(bp["boxes"], ordem):
        caixa.set_facecolor(cor); caixa.set_alpha(0.75); caixa.set_edgecolor("#333"); caixa.set_linewidth(0.6)
    a1.set_yscale("log")
    a1.set_xticks([1, 2], [f"{c}\n(n={len(x)})" for (c, _), x in zip(ordem, dados)])
    a1.set_ylabel("Tempo até o PR (min, escala log)")
    a1.set_title("(a) Tarefas, base combinada", fontsize=7)
    from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter
    tk = [5, 10, 30, 100, 300, 1000]
    a1.yaxis.set_major_locator(FixedLocator(tk)); a1.yaxis.set_major_formatter(FixedFormatter([str(t) for t in tk]))
    a1.yaxis.set_minor_formatter(NullFormatter())
    # (b) estimativas com IC 95%: rodada 1, rodada 2, combinada
    est = [("Rodada 1\n(16 devs)", sens["rodada1"], COR_R1), ("Rodada 2\n(45 devs)", sens["rodada2"], COR_R2),
           (f"Combinada\n({res['n']} devs)", res, "#222")]
    for i, (rot, r, cor) in enumerate(est):
        y = len(est) - 1 - i
        a2.plot(r["ic_razao"], [y, y], color=cor, lw=1.4, solid_capstyle="round")
        a2.plot(r["razao"], y, "o", color=cor, markersize=4.5 if i < 2 else 5.5, markeredgecolor="white", markeredgewidth=0.6)
        a2.text(r["ic_razao"][1] * 1.04, y, f"{r['razao']:.2f}".replace(".", ","), va="center", fontsize=6, color="#333")
    a2.axvline(1, color="#888", lw=0.7, ls="--")
    a2.set_xscale("log")
    xt = [0.8, 1, 1.25, 1.6]
    a2.xaxis.set_major_locator(FixedLocator(xt)); a2.xaxis.set_major_formatter(FixedFormatter([str(x).replace(".", ",") for x in xt]))
    a2.xaxis.set_minor_locator(FixedLocator([]))
    a2.set_xlim(0.72, 2.35); a2.set_ylim(-0.5, 2.5)
    a2.set_yticks(range(len(est)), [e[0] for e in est][::-1], fontsize=6)
    a2.set_xlabel("Com IA ÷ sem IA\n(< 1: mais rápido com IA)", fontsize=6)
    a2.set_title("(b) Razão e IC 95%", fontsize=7)
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)
    a1.grid(axis="y", which="major", color="#ddd", lw=0.4)
    a2.grid(axis="x", which="major", color="#ddd", lw=0.4)
    fig.tight_layout(pad=0.3, w_pad=0.6)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / "figura1.png", dpi=600)
    plt.close(fig)
    out("\nFigura salva em figuras/figura1.png")


def main() -> None:
    RES.mkdir(exist_ok=True)
    dados = carregar_e_limpar()
    base, tarefas = dados["base"], dados["tarefas"]
    tab = descritiva(tarefas)
    m = por_desenvolvedor(base)
    m.to_csv(LIMPOS / "medias_por_desenvolvedor.csv")
    res = confirmatoria(m)
    sens = sensibilidade(dados)
    exp = exploratorias(dados)
    kg = analise_k_grupos(tarefas)
    plan = planejamento(res, sens["rodada1"])
    figura(tarefas, res, sens)
    numeros = {"descritiva": tab.to_dict(orient="index"), "confirmatoria": res, "sensibilidade": sens,
               "exploratorias": exp, "planejamento": plan, "k_grupos": kg, "n_tarefas": int(len(tarefas)),
               "n_devs_tarefas": int(tarefas.dev.nunique()), "n_tarefas_pareada": int(len(base)),
               "n_tarefas_painel": dados["n_tarefas_painel"],
               "n_devs_r1": int(base[base.rodada == "Rodada 1"].dev.nunique()),
               "n_devs_r2": int(base[base.rodada == "Rodada 2"].dev.nunique()),
               "n_tarefas_r1": int((tarefas.rodada == "Rodada 1").sum()), "n_tarefas_r2": int((tarefas.rodada == "Rodada 2").sum()),
               "n_devs_r2_tarefas": int(tarefas[tarefas.rodada == "Rodada 2"].dev.nunique()),
               "n_painel": dados["n_painel"],
               "min_tarefas_cond": int(m[["n_sem_ia", "n_com_ia"]].min().min()),
               "max_tarefas_cond": int(m[["n_sem_ia", "n_com_ia"]].max().max())}
    (RES / "numeros.json").write_text(json.dumps(numeros, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                                      encoding="utf-8")
    out("\nTestes de hipótese executados: P1 confirmatório: t pareado + Shapiro-Wilk (+ Wilcoxon, alternativo previsto); "
        "sensibilidade: o mesmo por rodada (S1, S2); P2: ANOVA + Kruskal-Wallis + Tukey HSD (6 pares) + Shapiro-Wilk + Levene; "
        "exploratórios: E1 Welch, E2a/E2b regressões dos autores, E4 rodada 2 × rodada 1")
    (RES / "resultados.txt").write_text("\n".join(linhas_saida), encoding="utf-8")


if __name__ == "__main__":
    main()
