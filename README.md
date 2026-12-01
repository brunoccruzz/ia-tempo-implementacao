# Assistentes de IA e tempo de implementação em projetos de código aberto: análise de dois experimentos aleatorizados públicos

Projeto Final de **MCEQ 12576 – Métodos de Computação Experimental e Quantitativa** (PUC-Campinas, 2º sem. 2026).
Equipe: Bruno Arias Alves Cruz, Felipe Corso Pretoni, Victor Reis de Palma.

**Vídeo de apresentação (YouTube, não listado):** https://www.youtube.com/watch?v=kAYJOF5qy1s

## Perguntas
**1.** Em desenvolvedores experientes de código aberto resolvendo *issues* reais de seus próprios repositórios, a permissão de uso de assistentes de IA está associada à redução do tempo de implementação, comparada à proibição do uso?

- H0: µ_IA ≥ µ_semIA · H1: µ_IA < µ_semIA (unilateral, α = 0,05), teste t pareado por desenvolvedor

**2.** O tempo em relação à previsão do dev difere entre tarefas curtas e longas, com e sem IA? (k = 4 grupos; ANOVA, Kruskal-Wallis e Tukey)

Plano completo, registrado antes de cada análise, com o Adendo 1 (pergunta 2) e o Adendo 2 (base ampliada): [`PROTOCOLO.md`](PROTOCOLO.md)

## Origem dos dados
| Item | Rodada 1 (início de 2025) | Rodada 2 (fim de 2025) |
|---|---|---|
| Estudo | Becker, Rush, Barnes, Rein (2025), arXiv:2507.09089 | METR, *Late-2025 follow-on study* (24/02/2026) |
| Fonte | github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs | github.com/METR/Measuring-Late-2025-AI-on-OSS-Devs |
| Arquivo e versão | `data_complete.csv`, commit `7ff2d76`, SHA-256 `1493fc46…` | `data.csv`, commit `55f0072`, SHA-256 `fa238b37…` |
| Tamanho bruto | 246 tarefas, 16 devs | 1.134 tarefas, 57 devs (828 concluídas) |
| Licença | Não declarada → **não redistribuímos**; `baixar_dados.py` baixa da fonte | Idem |

**Base combinada (principal):** rodada 1 + rodada 2 sem os 10 devs do painel (que já estavam na rodada 1; 137 tarefas), só tarefas concluídas → **933 tarefas de 59 desenvolvedores** (524 com IA, 409 sem IA). Desses, **55 têm as duas condições** e são os blocos do teste pareado.

## Como reexecutar
```bash
python -m venv .venv && source .venv/bin/activate   # opcional
pip install -r requirements.txt
python baixar_dados.py            # baixa as duas rodadas e confere os hashes
python analise.py                 # gera dados/limpos/, resultados/ e figuras/figura1.png
python graficos_apresentacao.py   # (opcional) gráficos do vídeo: figuras/slide_*.png
```
No Google Colab: faça upload dos `.py` e do `requirements.txt`, rode `!pip install -r requirements.txt`, depois `!python baixar_dados.py` e `!python analise.py`.

## Saída esperada (resumo de `resultados/resultados.txt`)
**Pergunta 1 (55 devs):** Shapiro-Wilk em d: W = 0,965, p = 0,110 → teste t. t(54) = 0,559, p = 0,711 → **não rejeita H0**. Razão IA/sem IA = 1,056 (IC 95%: 0,868 a 1,284); d_z = 0,075; Wilcoxon p = 0,606.

| Sensibilidade | Devs | Razão [IC 95%] | p |
|---|---|---|---|
| S1 Rodada 1 | 16 | 1,295 [0,937; 1,791] | 0,945 |
| S2 Rodada 2 | 45 | 0,979 [0,782; 1,226] | 0,425 |

**Pergunta 2 (933 tarefas, corte em 120 min):** ANOVA F(3, 929) = 16,23, p < 0,001, η² = 0,050; Kruskal-Wallis H(3) = 35,14, p < 0,001. Tukey: com × sem IA não difere nas curtas (1,04; p = 0,960) nem nas longas (0,94; p = 0,880); a diferença está no tamanho (longas terminam mais abaixo do previsto).

**Poder:** 0,73 com 55 devs para detectar redução de 20% (eram 0,40 com 16); 67 devs dariam 0,80.

**Exploratórias:** E1 Welch por tarefa: razão 1,04 (p = 0,688). E2 reproduz os scripts dos autores: rodada 1 +18,8% (IC +1,3% a +39,5%), rodada 2 −5,8% (IC −15,9% a +5,4%). E4 rodada 2 × rodada 1: razão 0,75 (IC 0,51 a 1,11; p = 0,148).

## Estrutura
```
baixar_dados.py          # download das duas rodadas na versão fixa + verificação de hash
analise.py               # dados brutos -> limpos -> descritiva, testes, figura
graficos_apresentacao.py # gráficos do vídeo, a partir dos resultados da análise
PROTOCOLO.md             # plano registrado antes da análise (+ Adendos 1 e 2)
dados/brutos/            # (gerado) CSVs originais, nunca editados à mão
dados/limpos/            # (gerado) tarefas_limpas.csv, medias_por_desenvolvedor.csv, k_grupos.csv
resultados/              # (gerado) resultados.txt, numeros.json, descritiva.csv
figuras/                 # (gerado) figura1.png e slide_*.png
```

## Decisões de análise (ver protocolo)
- **Desenho em blocos:** cada desenvolvedor recebeu as duas condições (sorteio por tarefa), então o desenvolvedor é o bloco e o teste confirmatório é pareado (Aula 07). O n que importa é o de devs, não o de tarefas.
- **Escala log:** tempos são assimétricos à direita; a diferença de médias de log-tempo vira razão de médias geométricas.
- **Teste alternativo pré-definido:** Wilcoxon, se Shapiro-Wilk rejeitasse a normalidade das diferenças (não rejeitou: p = 0,110).
- **Ninguém contado duas vezes:** os devs do painel da rodada 2 já estavam na rodada 1 e os IDs não se ligam entre rodadas, então saem da base combinada (entram na sensibilidade S2).
- **Exclusões:** tarefas não concluídas e tempos ≤ 0 (4 na rodada 2).
- **Pergunta 2:** resposta ln(real/previsto sem IA); ANOVA com Shapiro-Wilk nos resíduos e Levene; Kruskal-Wallis sempre reportado (aqui é o que mais pesa, porque o Shapiro rejeitou a normalidade dos resíduos); Tukey HSD porque a ANOVA foi significativa; η² e d de Cohen.
- Análises não planejadas estão marcadas como **exploratórias** no código e no artigo.
