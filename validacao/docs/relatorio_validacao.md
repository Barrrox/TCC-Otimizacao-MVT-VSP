# Relatório de Viabilidade Técnica — Plano de Validação MVT-VSP

**Gerado em:** 2026-09-21  
**Auditado por:** IA Implementadora (Antigravity)  
**Base de auditoria:** Leitura direta de `problema.py`, `classes.py`, `PARAMETROS.py`, `baseline.py`, `main.py`, `visualizacao.py`, `resultado_manager.py` e inventário de `otimizacao/out/`.

---

## Metodologia de Auditoria

Cada tarefa foi cruzada contra:
1. **O que o código rastreia** — quais variáveis e estruturas de dados existem em `problema.py` / `classes.py`.
2. **O que os dados contêm** — arquivos disponíveis em `otimizacao/out/` e `otimizacao/entrada/`.
3. **O que está ausente** — gaps entre o que o plano pede e o que está implementado hoje.

---

## 🔴 Prioridade 1 — Verificação Crítica

### Tarefa 1.1 — Traces (Rastreamento Lógico)
> Isolar 1 viagem de 1 ônibus com log conhecido. Calcular embarques/sobras na mão (Excel) e comparar com o Python.

**POSSÍVEL (FALTA DADO/PARÂMETRO)**

**O que a arquitetura suporta:**  
O loop de `_evaluate` em `problema.py` é totalmente determinístico e pode ser chamado diretamente com um cromossomo de 1 ciclo. As variáveis intermediárias (`desembarques`, `lot_nominal`, `pass_abordo`, `sobra_atual`) existem no código mas **não são expostas para fora** — `out["F"]` retorna apenas os agregados `[custo_total, pass_min_total]`. Para comparar passo a passo com Excel é necessário instrumentar o código para logar cada variável por `(ciclo, ponto_i)`.

**O que falta:**  
- O `_evaluate` atual não salva o trace interno por ponto/segmento. É preciso criar uma função `_evaluate_trace(ciclo_idx, tipo_onibus)` que retorne um DataFrame com colunas `[ponto_i, embarques, desembarques, lot_nominal, pass_abordo, sobra_atual, TS, TP, TE, pass_min_viagem_acum]` para inspeção.
- Preciso da tabela mestre de **um ciclo específico** em formato legível (valores numéricos de `embarques`, `taxa_desembarque`, `tempo_prox_seg`) para confrontar manualmente. Esses valores estão dentro do `.pkl` serializado (`otimizacao/entrada/estrutura_nsga2.pkl`) — não há CSV/JSON de inspeção humana desse conteúdo.

**Ação necessária:**  
Criar `validacao/test_traces.py` com função `trace_ciclo(linha, ciclo_idx, tipo_onibus)` que carrega o pkl, executa o simulador passo a passo e salva CSV com trace completo. Sem o pkl de produção + dump legível dos dados de entrada, a validação manual é impossível.

---

### Tarefa 1.2 — Extreme Condition (Demanda Zero)
> Injetar 0 passageiros no dia. Validar se Custo = Fixo + Morta e Desconforto = 0.

**POSSÍVEL**

**O que a arquitetura suporta:**  
Criar um `LinhaData` / `CicloData` / `PEDData` sintético com `embarques=0` e `taxa_desembarque=0` em todos os pontos. O loop de `_evaluate` vai executar com `lot_nominal=0`, `pass_abordo=0`, `sobra_atual=0`, `TS=0`, `TP=0`, `TE=0`. Custo retornará apenas `custo_por_tipo[tipo]` somado para todos os ciclos — que é exatamente CV_km × dist, ou seja, custo variável por km percorrido (custo morto de operação).

**Atenção crítica:**  
O custo calculado pelo simulador é **somente custo variável por km** (`custo_por_tipo = CV_km × dist_total_km`). O `PARAMETROS.py` atual **não define custo fixo separado**. O plano fala em "Custo = Fixo + Morta", mas o modelo atual não segrega essa componente. Isso pode ser um gap conceitual entre o plano de validação e a implementação.

**Ação:** Criar `validacao/test_extreme_zero.py`. Montar `LinhaData` sintético com `embarques=0`. Chamar `_evaluate`. Afirmar `f2 == 0`. Afirmar `f1 == sum(custo_por_tipo[tipo_x] for cada ciclo)`.

---

### Tarefa 1.3 — Extreme Condition (Demanda Infinita)
> Injetar demanda além da capacidade da frota. Validar se o código acumula sobras corretamente sem travar a memória.

**POSSÍVEL**

**O que a arquitetura suporta:**  
`problema.py` usa `array_sobra_anterior = np.zeros(n_pontos)` que persiste entre iterações de ciclos (linha 49). As sobras se acumulam via `lot_nominal = pass_anterior + ponto.embarques - desembarques + array_sobra_anterior[i]` (linha 84). Com embarques muito altos, `sobra_atual = max(0, lot_nominal - capacidade)` cresce sem explodir — é aritmética pura com floats Python/NumPy. Sem risco de overflow de memória para volumes razoáveis (o array é fixo em `n_pontos`, não cresce).

**Atenção crítica — bug potencial:**  
`array_sobra_anterior` é **compartilhado entre todos os ciclos** e nunca é resetado entre um ciclo e o próximo. Isso significa que a sobra do ponto `i` do ciclo `v` é carregada para o ponto `i` do ciclo `v+1`. É o comportamento intencional (passageiro perdido espera o próximo ônibus), mas com demanda infinita esse array pode crescer indefinidamente ao longo dos ciclos, tornando `lot_nominal` e `pass_min_total` numericamente instáveis (overflow de float64 em muitas gerações). Precisa de asserção explícita.

**Ação:** Criar `validacao/test_extreme_infinito.py`. Injetar `embarques=1e6` em todos os pontos. Verificar que: (a) o código termina sem exceção, (b) sobras crescem monotonicamente, (c) `f2` não retorna `nan` ou `inf`.

---

## 🟠 Prioridade 2 — Validação de Parâmetros

### Tarefa 2.1 — Historical Data Validation (Custos vs Realidade)
> Alimentar simulador com frota/demanda de um mês fechado. Comparar Custo Operacional Total do Python com balanços financeiros da SUMOB.

**IMPOSSÍVEL (estrutural)**

**Justificativa técnica:**  
O simulador calcula custo como `CV_km × dist_total_km` por ciclo. Isso é **custo variável por quilômetro rodado**, derivado da fórmula ANTP (CMB, CLB, etc.). Os balanços financeiros da SUMOB reportam custo **total** incluindo: salários (fixo/direto), depreciação, custos administrativos, tributos, seguros — componentes que **não existem** no modelo atual. O `PARAMETROS.py` tem apenas `PENALIDADE_SOBRA` e hiperparâmetros do NSGA-II; **nenhum coeficiente ANTP está definido nele**. O `custo_por_tipo` é carregado do pkl como dado já pré-computado — não há como auditar de onde vieram os valores sem inspecionar o pkl e o script de pré-processamento que o gerou.

**Gap crítico:** Não há `pre_processamento/data/` acessível no workspace (pasta existe mas está vazia ou inacessível via sandbox). Os scripts de pré-processamento que geram o pkl não estão visíveis. Impossível rastrear a cadeia custo → pkl → simulador para confrontar com dados SUMOB.

**Para desbloquear:** Preciso de acesso ao pkl desserializado (dump do `parametros_frota` do pkl em JSON legível) e ao script que calculou `custo_por_tipo`. Solicito ao Orquestrador: **qual é o valor de `custo_por_tipo` para cada tipo de ônibus nas 4 linhas? De qual planilha/cálculo ANTP foi derivado?**

---

### Tarefa 2.2 — Face Validity (Revisão pelo Orientador)
> Submeter equações de custo finais à revisão do Orientador.

**POSSÍVEL (não é uma tarefa de código)**

Tarefa organizacional/acadêmica. O código (`problema.py`, linhas 54-56 e `classes.py` `custo_por_tipo`) e as fórmulas matemáticas estão implementados e podem ser extraídos como documentação. Criar `validacao/equacoes_custo.md` com notação matemática das equações exatas usadas no simulador. Isso serve de insumo para a revisão do Orientador.

---

## 🟡 Prioridade 3 — Confiabilidade do NSGA-II

### Tarefa 3.1 — Prova de Convergência
> Gráfico (Geração × Melhor Fitness) provando que a curva achata.

**POSSÍVEL**

**Já implementado parcialmente.** `visualizacao.py` já gera `plot_convergence_hv.png` (HV por geração, linhas 103-156) e `plot_objectives_evol.png` (Ideal/Nadir/Média por geração, linhas 159-222), salvos em cada run de `main.py`. Os dados de convergência (`resultado.history`) são capturados via `save_history=True` (linha 111 de `main.py`).

**O que ainda falta para a validação formal:**  
O gráfico de HV já existe, mas para a prova acadêmica é necessário demonstrar a **taxa de variação** (delta HV entre gerações) tendendo a zero. Isso pode ser adicionado como uma análise derivada dos `hv_values` já calculados em `plot_convergence_hv`.

**Ação:** Criar `validacao/test_convergencia.py` que lê qualquer `out/*/metadata.json` + recalcula/lê os `hv_values` e imprime estatística de convergência (variação relativa nas últimas N gerações < threshold).

---

### Tarefa 3.2 — N-Runs (Análise de Estabilidade)
> Rodar 10-30 vezes com seeds diferentes. Plotar fronteiras sobrepostas.

**POSSÍVEL**

**Suporte na arquitetura:**  
`main.py` chama `minimize(..., seed=1)` com seed hardcoded (linha 112). O seed é um parâmetro simples de mudar. O `resultado_manager.py` já cria diretórios `out/YYYYMMDD_HHMMSS/` separados por run. O `raw_data.csv` de cada run contém `f1_custo` e `f2_desconforto` de toda a frente de Pareto — dados suficientes para sobrepor N fronteiras num único gráfico.

**O que falta:**  
- `main.py` não aceita `seed` como argumento CLI — é hardcoded. Precisaria de refatoração mínima.
- Não há script de N-runs automatizado.

**Ação:** Criar `validacao/run_nruns.py` que executa o pipeline N vezes com seeds `[1..N]`, coleta os `raw_data.csv` de cada run e gera um único gráfico Plotly/matplotlib com as N fronteiras sobrepostas.

---

## 🟢 Prioridade 4 — O Grande Resultado

### Tarefa 4.1 — Baseline Benchmarking (Plotly)
> Executar frota homogênea atual (Cenário Base SUMOB). Plotar Custo×Desconforto do baseline contra Fronteira de Pareto. Mensurar ganho percentual.

**POSSÍVEL**

**Já implementado.** `baseline.py` constrói o cromossomo empírico a partir de `cromossomo_base.json` (linha 85-120) e `avaliar_baseline` chama `problema._evaluate` diretamente (linha 123-138). O `plot_pareto_front` em `visualizacao.py` já plota o ponto baseline (estrela vermelha) contra a frente de Pareto (linha 79-81 de `visualizacao.py`).

**O que ainda falta:**  
- O plot atual usa matplotlib. O plano pede **Plotly** (interativo). Isso é uma mudança de biblioteca, não de lógica.
- Não há cálculo explícito de **ganho percentual** (ex: "o NSGA-II economiza X% de custo mantendo o mesmo desconforto"). Essa métrica existe implicitamente nos dados mas não é calculada/reportada.

**Ação:** Refatorar `plot_pareto_front` para versão Plotly ou criar `validacao/plot_final_plotly.py` que lê `raw_data.csv` existentes + `cromossomo_base.json` e gera gráfico interativo com anotação de ganho percentual.

---

## 🔵 Prioridade 5 — Defesa Anti-Banca

### Tarefa 5.1 — Out-of-Sample Test (Cross-Validation Temporal)
> Otimizar com Semana 1. Congelar frota. Testar com dados reais da Semana 2. Provar ausência de overfitting.

**IMPOSSÍVEL (falta dado estrutural)**

**Justificativa técnica:**  
O pkl atual (`estrutura_nsga2.pkl`) contém dados de **"dia típico" agregado** — médias históricas de embarques por PED (`embarques: float` em `PEDData`, descrito no docstring como "média histórica do dia típico"). **Não há granularidade semanal nos dados de entrada.** Para fazer cross-validation temporal seria necessário:
1. Dados de embarque desagregados por **semana** ou **dia individual** (não apenas o dia típico agregado).
2. Capacidade de gerar dois pkls distintos: um para Semana 1 (treino) e outro para Semana 2 (teste).

Esses dados semanais podem existir nos CSVs brutos da SUMOB, mas o pipeline de pré-processamento os agregou em dia típico antes de salvar no pkl. A arquitetura atual de `LinhaData` / `CicloData` / `PEDData` **não suporta séries temporais de dias individuais** — só suporta um único vetor de demanda média por ponto.

**Para desbloquear:** Precisaria de: (a) CSVs brutos da SUMOB com dados diários desagregados por semana; (b) refatoração do pré-processamento para gerar pkls semanais; (c) modificação da classe `PEDData` para suportar demanda variável. **Custo alto. Recomendo reclassificar como Nice-to-Have ou remover do escopo da banca.**

---

### Tarefa 5.2 — Sensitivity Analysis
> Dobrar `PENALIDADE_SOBRA`. Provar que o NSGA-II prioriza ônibus maiores.

**POSSÍVEL**

**Suporte na arquitetura:**  
`PENALIDADE_SOBRA = 3.5` está em `PARAMETROS.py` (linha 7). É a constante usada diretamente no cálculo de `TE` em `problema.py` (linha 126: `PENALIDADE_SOBRA * TE`). Basta alterar o valor e re-rodar o NSGA-II.

**O que falta:**  
Não há script automatizado que execute duas runs (penalidade original vs. dobrada) e compare as distribuições de tipo de ônibus nos cromossomos da frente de Pareto.

**Ação:** Criar `validacao/test_sensitivity.py` que: (1) executa run com `PENALIDADE_SOBRA=3.5`, (2) executa run com `PENALIDADE_SOBRA=7.0`, (3) compara a distribuição de tipos de ônibus (contagem de Mini/Conv/Padron/Art) nos cromossomos de cada frente. A prova é: a run com penalidade maior deve ter menor proporção de Mini e maior de Padron/Art.

---

## Sumário Executivo

| # | Tarefa | Viabilidade | Bloqueador Principal |
|---|--------|-------------|----------------------|
| 1.1 | Traces | POSSÍVEL (FALTA DADO) | `_evaluate` não expõe trace interno; precisa de função debug |
| 1.2 | Extreme Zero | POSSÍVEL | Montar `LinhaData` sintético; verificar separação Fixo vs. Variável |
| 1.3 | Extreme Infinito | POSSÍVEL | Verificar overflow float64 com acúmulo de sobras |
| 2.1 | Historical Data | **IMPOSSÍVEL** | Modelo calcula só CV_km; balanço SUMOB inclui fixos não modelados |
| 2.2 | Face Validity | POSSÍVEL | Extrair equações em `.md` para o Orientador revisar |
| 3.1 | Convergência | POSSÍVEL | Gráficos HV já existem; falta métrica de taxa de variação |
| 3.2 | N-Runs | POSSÍVEL | Seed hardcoded; falta script automático de N execuções |
| 4.1 | Benchmarking | POSSÍVEL | Lógica OK; mudar de matplotlib para Plotly + calcular % de ganho |
| 5.1 | Out-of-Sample | **IMPOSSÍVEL** | PKL é dia típico agregado; sem granularidade semanal |
| 5.2 | Sensitivity | POSSÍVEL | `PENALIDADE_SOBRA` em `PARAMETROS.py`; falta script comparativo |

### Dados/Parâmetros que preciso para desbloquear tarefas (solicitar ao Orquestrador)

1. **Tarefa 1.1:** Dump legível (CSV/JSON) de pelo menos um `CicloData` completo (com todos os `PEDData`) de qualquer linha — para construir o "gabarito" de comparação manual no Excel.
2. **Tarefa 2.1:** Qual é o valor numérico de `custo_por_tipo` (por tipo de ônibus, por linha) armazenado no pkl? De qual planilha/cálculo ANTP foi derivado? Sem essa rastreabilidade, a confrontação com dados financeiros SUMOB é impossível.
