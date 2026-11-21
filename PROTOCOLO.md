# Protocolo do Projeto Final – MCEQ 12576 (máx. 1 página)

**Registrado em 11/11/2026, antes de qualquer análise dos resultados.** Até esta data só foram conferidos a estrutura do arquivo (colunas, valores ausentes e número de tarefas por desenvolvedor em cada condição), sem comparar tempos entre os grupos.

| Campo | Conteúdo |
|---|---|
| **EQUIPE / MEMBROS** | Bruno Arias Alves Cruz, Felipe Corso Pretoni, Victor Reis de Palma |
| **PROBLEMA (lacuna)** | Assistentes de IA são adotados em larga escala, mas a magnitude do efeito sobre o tempo de desenvolvimento varia com a tarefa, o ambiente e os participantes. Osorio et al. (2025) observaram redução de tempo com Copilot em tarefas acadêmicas curtas; falta evidência sobre tarefas reais em projetos maduros. |
| **PERGUNTA DE PESQUISA** | Em desenvolvedores experientes de código aberto resolvendo *issues* reais de seus próprios repositórios, a permissão de uso de assistentes de IA está associada à redução do tempo de implementação da tarefa, comparada à proibição do uso? |
| **H0** | µ_IA ≥ µ_semIA (o tempo médio, em escala log, com IA permitida não é menor) |
| **H1** (☒ unilateral ☐ bilateral) | µ_IA < µ_semIA (com IA permitida o tempo é menor). Na análise pareada: µ_d < 0, com d = média(log t \| IA) − média(log t \| sem IA) por desenvolvedor. |
| **VI (fator) e níveis** | Uso de IA: *permitido* (ai_treatment = 1) × *proibido* (ai_treatment = 0), sorteado por tarefa. |
| **VD e unidade** | Tempo de implementação inicial (min) até abrir o PR para revisão (`initial_implementation_time`), analisado em escala log (razão de médias geométricas). |
| **CONTROLE / MODERADORA** | Bloco: desenvolvedor (cada um recebeu as duas condições). Controle: todos experientes no próprio repositório. Moderadora da ficha (familiaridade com a ferramenta de IA) **não existe na base** → não testada. |
| **O QUE MUDOU EM RELAÇÃO À FICHA** | (1) Contexto: de "tarefas de complexidade equivalente" para *issues* reais sorteadas; (2) VD: de segundos até passar nos testes para minutos até o PR (variável disponível); (3) desenho: de grupos independentes para blocos por desenvolvedor; (4) moderadora indisponível. Motivo: não há coleta própria (R4); adaptamos à base pública. |
| **BASE ESCOLHIDA** | METR – *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity* (Becker et al., 2025, arXiv:2507.09089). Arquivo `data_complete.csv`, repositório github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs, commit `7ff2d76`, acesso em 11/11/2026. Licença: **não declarada**; dados publicados pelos autores para replicação → não redistribuímos, só baixamos por script. |
| **JUSTIFICATIVA DA BASE** | Proveniência: artigo + autores + versão fixa (commit). Documentação: dicionário de variáveis no README. Tamanho: 246 tarefas, 16 devs, todos com as duas condições. VD e VI existem diretamente. Medição: tempos registrados pelos próprios desenvolvedores (ver ameaças). |
| **TIPO DE ESTUDO** | ☒ experimento publicado (aleatorizado por tarefa) ☐ observacional |
| **DESENHO** | ☐ 2 grupos indep. ☒ pareado/blocos (bloco = desenvolvedor) ☐ k tratamentos |
| **UNIDADE DE ANÁLISE e n** | Desenvolvedor (n = 16 pares de médias); tarefas: 246 (136 com IA, 110 sem IA). |
| **TESTE PREVISTO, α e estatística** | Teste t pareado unilateral sobre d (diferença de médias de log-tempo por desenvolvedor), α = 0,05. |
| **TESTE ALTERNATIVO** | Se Shapiro-Wilk em d der p < 0,05: Wilcoxon de postos sinalizados unilateral. Definido agora. |
| **TAMANHO DE EFEITO E IC** | d_z = média(d)/dp(d) (d de Cohen pareado); razão de médias geométricas exp(média d) com IC 95% bilateral. |
| **AMEAÇAS À VALIDADE INICIAIS** | Conclusão: n = 16 devs, baixo poder. Interna: tempo autorrelatado; sem cegamento; nº desigual de tarefas por dev. Construção: "tempo até o PR" ≠ produtividade (ignora qualidade). Externa: devs muito experientes, projetos maduros, ferramentas do início de 2025. |

**Análises exploratórias (rótulo obrigatório, não confirmatórias):** (E1) Welch no nível da tarefa, ignorando o bloco, para comparar com o pareado (Aula 07); (E2) tempo total (inicial + pós-revisão) com a imputação dos autores; (E3) tempo previsto × tempo real. Todo teste feito será contado no artigo.

---

## Adendo 1 – segunda pergunta com k = 4 grupos (registrado em 12/11/2026, antes de executar)

**Motivo.** Em aula (12/11) o professor pediu que cada projeto inclua um teste com 3 ou mais grupos, com teste paramétrico, não paramétrico justificado, correção de Tukey e d de Cohen, tudo definido antes de executar. **Transparência:** a análise principal (H1) já tinha sido executada em 11/11; nenhum cálculo por tamanho de tarefa foi feito antes deste registro.

| Campo | Conteúdo |
|---|---|
| **PERGUNTA 2** | O tempo das tarefas, em relação ao que o próprio desenvolvedor previa sem IA, difere entre tarefas curtas e longas com e sem IA? (A IA ajuda mais em algum tamanho de tarefa?) |
| **FATOR (k = 4)** | Combinação tamanho × condição: Curta·sem IA, Curta·com IA, Longa·sem IA, Longa·com IA. **Curta** = `predicted_time_no_ai` ≤ mediana das 246 tarefas; **longa** = acima da mediana. A previsão foi feita antes do sorteio, então o tamanho não é afetado pelo tratamento. |
| **RESPOSTA** | r = ln(`initial_implementation_time` / `predicted_time_no_ai`): quanto a tarefa demorou em relação à previsão sem IA do próprio dev (r < 0: mais rápido que o previsto). Normalizar pela previsão do dev remove parte da diferença de ritmo entre desenvolvedores. |
| **UNIDADE e n** | Tarefa (246); n por grupo reportado. |
| **H0₂ / H1₂** | H0₂: as médias de r são iguais nos 4 grupos. H1₂: pelo menos uma média difere (bilateral). α = 0,05. |
| **TESTE PARAMÉTRICO** | ANOVA de um fator (F). Pressupostos verificados e reportados: Shapiro-Wilk nos resíduos e Levene (mediana) nas variâncias. |
| **TESTE NÃO PARAMÉTRICO** | Kruskal-Wallis, sempre reportado. Justificativa: razões de tempo podem ter caudas e *outliers*, e o Kruskal-Wallis compara as distribuições por postos, sem supor normalidade. |
| **SE DER SIGNIFICATIVO** | Se a ANOVA der p < 0,05: Tukey HSD nas 6 comparações par a par, com p corrigido. Se não der, as comparações par a par não são interpretadas como confirmatórias. |
| **TAMANHO DE EFEITO E IC** | η² da ANOVA. Para os 2 contrastes de interesse (com × sem IA dentro de curtas e dentro de longas): diferença de médias de r com IC 95% de Tukey, convertida em razão exp(·), e d de Cohen (desvio padrão combinado). |
| **AMEAÇAS** | Tarefas do mesmo desenvolvedor não são independentes (pseudorreplicação); a normalização pela previsão reduz, mas não elimina, esse efeito. Corte na mediana é uma escolha (fixada agora). |

---

## Adendo 2 – base ampliada com a rodada 2 do METR (registrado em 21/11/2026)

**Motivo.** Na orientação, o professor avaliou que a base era pequena demais para conclusões (16 desenvolvedores; poder de 0,40 para detectar redução de 20%) e pediu uma base maior. O próprio METR repetiu o experimento, com o mesmo método, no fim de 2025, e publicou os dados. **Transparência:** antes deste registro, uma conferência rápida já tinha rodado o teste t pareado na rodada 2 e na base combinada. A troca de base foi motivada pelo tamanho da amostra, não por esse resultado. **Nenhum teste, regra de exclusão, variável ou hipótese mudou**: as perguntas 1 e 2, os testes, α, os efeitos e o Tukey são os mesmos do protocolo e do Adendo 1.

| Campo | Conteúdo |
|---|---|
| **NOVA FONTE** | METR, *Late-2025 follow-on study* (anúncio em 24/02/2026). Repositório github.com/METR/Measuring-Late-2025-AI-on-OSS-Devs, arquivo `data.csv`, commit `55f0072`, SHA-256 `fa238b37…`. 57 devs, 1.134 tarefas sorteadas, mesma VI (IA permitida × proibida) e mesma VD (`initialImplementationTime`). Licença não declarada → só baixamos por script. |
| **BASE PRINCIPAL (combinada)** | Rodada 1 inteira (16 devs) + rodada 2 **sem** os devs do painel (`isPanelDeveloper = True`), que já estavam na rodada 1 e cujos IDs não podem ser ligados entre as rodadas. Assim ninguém é contado duas vezes. |
| **REGRAS DE INCLUSÃO** | Iguais às da rodada 1: só tarefas concluídas (`status = complete`), tempo > 0 e previsão sem IA > 0; no teste pareado, só devs com tarefas nas duas condições. |
| **PERGUNTA 1** | Mesmo teste t pareado unilateral por desenvolvedor, α = 0,05; Wilcoxon se Shapiro-Wilk em d der p < 0,05; d_z e razão com IC 95%. |
| **SENSIBILIDADE (rótulo obrigatório)** | O mesmo teste em cada rodada separada: S1 = rodada 1 (resultado original); S2 = rodada 2 com todos os devs que têm as duas condições. Serve para ver se as rodadas concordam. |
| **PERGUNTA 2** | Exatamente o Adendo 1, aplicado a todas as tarefas válidas da base combinada (nível da tarefa, então entram também os devs com uma só condição); o corte curta/longa passa a ser a mediana da previsão nessa base. |
| **EXPLORATÓRIAS** | E1 Welch por tarefa na base combinada; E2 regressão dos autores em cada rodada, com a regra de cada artigo (rodada 1: revisão ausente imputada pela média; rodada 2: o script publicado, revisão ausente = 0, erro padrão HC3); E3 previsão dos devs; E4 o efeito mudou entre as rodadas? (Welch nas diferenças d por dev, rodada 2 × rodada 1). |
| **NOVAS AMEAÇAS** | (1) **Seleção na rodada 2:** segundo o METR, 30–50% dos devs deixaram de fora tarefas que não queriam fazer sem IA, e muitos recusaram participar; isso tende a **subestimar** o ganho da IA. (2) As rodadas são de épocas e ferramentas diferentes (início × fim de 2025). (3) Pagamento caiu de US$ 150/h para US$ 50/h. |
