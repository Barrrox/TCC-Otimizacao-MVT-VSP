    Ative a skill "caveman" OBRIGATORIAMENTE. Pragmático, direto ao código.

    CONTEXTO DO TCC:
    Estamos na fase de Validação Visual (Face Validity) de um modelo NSGA-II biobjetivo (Custo × Desconforto) para otimização de frota de transporte
  coletivo. O simulador é determinístico (Trace-Driven). As 4 linhas ativas são: 4802A_05, 638_01, 3030_01, 8350_02. A estrutura de dados de entrada está
  serializada em `otimizacao/entrada/estrutura_nsga2.pkl`. As saídas de runs ficam em `otimizacao/out/TIMESTAMP/raw_data.csv`.

    SUA MISSÃO:
    Criar um dashboard interativo completo em `validacao/dashboard.py` usando Streamlit + Plotly. Antes de codar, apresente um plano de ação enumerado.
  Instale as dependências necessárias no ambiente virtual em `Implementacao/.venv/`.

    ---

    ## REQUISITOS COMPLETOS DE DESIGN (seguir à risca)

    ### 1. Identidade Visual
    - **Tema:** Dark Mode. Fundo `#1a1a2e`, texto branco.
    - **Cores por tipo de ônibus:**
      - Mini = Azul `#4fc3f7`
      - Convencional = Verde `#81c784`
      - Padron = Laranja `#ffb74d`
      - Articulado = Vermelho `#e57373`
    - **Cor de Sobra/Alerta:** `#ff5252`
    - **Cor Baseline SUMOB:** Cinza `#b0bec5`

    ### 2. Layout Geral
    Sidebar esquerda fixa (250px) + Área principal à direita:
    ```
    ┌───────────────┬──────────────────────────────────────────────┐
    │   SIDEBAR     │  [Navegador Pareto: mini scatter + slider]   │
    │               │  ─────────────────────────────────────────   │
    │ 🚌 Linha      │  [GANTT Timeline do Dia]                     │
    │ ● 4802A_05    │  ─────────────────────────────────────────   │
    │ ○ 638_01      │  [PAINEL DE DETALHES DA VIAGEM SELECIONADA]  │
    │ ○ 3030_01     │    KPI Cards (4 métricas)                    │
    │ ○ 8350_02     │    Combo Chart (Lotação)                     │
    │               │    Waterfall Chart (Fluxo)                   │
    │ 📂 Run (out/) │                                              │
    │ [selectbox]   │  [Legenda Codebook] (canto inferior)         │
    └───────────────┴──────────────────────────────────────────────┘
    ```

    ### 3. Sidebar
    - `st.radio` com as 4 linhas. Trocar a linha recarrega o Gantt e tudo abaixo.
    - `st.selectbox` listando subpastas de `otimizacao/out/` (por timestamp). Selecionar a run carrega o `raw_data.csv` e popula o Pareto.

    ### 4. Navegador do Pareto Front (topo da área principal)
    - **Duas colunas:** mini scatter à esquerda + slider + st.metric à direita.
    - **Scatter (`px.scatter`):** Eixo X = f1 (Custo), Eixo Y = f2 (Desconforto). Ponto selecionado destacado (amarelo, maior). Baseline marcado com ★
  cinza.
    - **Clicar em ponto do scatter** → seleciona aquela solução e atualiza Gantt + Painel.
    - **Slider:** navega linearmente entre soluções ordenadas por custo.
    - **2x `st.metric`:** f1 e f2 da solução atual com delta vs Baseline (seta ↓↑).

    ### 5. Gantt Timeline do Dia
    - `px.timeline` ou `px.bar` horizontal. Eixo X = horário (HH:MM). Eixo Y = viagens.
    - Cor de cada barra = tipo de ônibus do NSGA-II (paleta do item 1).
    - **Comparativo Baseline inline:** barra fina cinza logo abaixo de cada barra colorida, representando o tipo real da SUMOB.
    - **Badge de mudança** no label: ex. "Conv → Mini ✓" (verde) ou "Conv → Art ↑" (laranja).
    - **Alerta:** se a viagem teve sobras, a barra ganha borda vermelha.
    - **Hover:** tooltip com horário, tipo de ônibus, lotação máxima.
    - **Clique na barra** → atualiza o painel de detalhes abaixo.

    ### 6. Painel de Detalhes da Viagem (Visão Micro)
    Acionado ao clicar no Gantt.

    **6.1 Header:**
    - Título: "Viagem X — [Linha] — [Saída → Chegada]"
    - Badge pill colorido com tipo NSGA-II + badge cinza com tipo Baseline. Seta de comparação se diferentes.

    **6.2 KPI Cards (4 colunas, `st.metric`):**
    | Card | Conteúdo |
    |---|---|
    | Custo da Viagem | R$ com delta vs Baseline |
    | Lotação Máxima | Pico / Capacidade (ex: "87 / 120") |
    | Total de Sobras | Nº passageiros não embarcados |
    | Aproveitamento de Frota | `st.progress` (%) — verde 60-90%, amarelo <60%, vermelho >100% |

    **6.3 Combo Chart de Lotação (`go.Figure` com barras + linha):**
    - Eixo X = pontos de parada.
    - Barras azuis claras = lotação nominal por ponto.
    - Linha sólida = lotação ponto a ponto.
    - `add_hline` tracejado vermelho = capacidade máxima do ônibus.
    - Área acima da `hline` preenchida em vermelho semitransparente (zona de alerta).
    - Hover rico: Nome do ponto, Lotação, Embarques, Desembarques, Sobra, Horário.

    **6.4 Waterfall Chart de Fluxo (`go.Waterfall`):**
    - Eixo X = pontos de parada.
    - Verde (+) = Embarques, Vermelho (−) = Desembarques, Laranja = Sobras (flutuante acima do zero).
    - Os 2 gráficos (6.3 e 6.4) devem ter **eixos X sincronizados** (`make_subplots` com `shared_xaxes=True`).

    ### 7. Legenda Codebook (permanente, canto inferior esquerdo)
    Tabela compacta: Cor + Tipo + Capacidade. Valores de capacidade vindos de `PARAMETROS.py`.

    ---

    ## ESTRUTURA DE DIRETÓRIOS E MOTOR DE TRACE

    Crie uma nova pasta `Implementacao/dashboard/` para isolar a aplicação.

    1. Dentro dela, crie `trace_engine.py` com a função:
    `def reconstruir_trace(cromossomo, linha_id, estrutura) -> pd.DataFrame`
    - Replica a lógica determinística do `_evaluate` de `problema.py`, passo a passo.
    - Retorna DataFrame com colunas: `[ciclo_idx, sentido, ponto_idx, nome_ponto, hora_passagem, embarques, desembarques, lot_nominal, pass_abordo,
  sobra_atual, capacidade, tipo_onibus]`
    - Este é o motor que alimenta TODOS os gráficos do painel de detalhes.

    2. Crie `app.py` (o arquivo principal do dashboard) que importará o `trace_engine.py`.

    ---

    ## PROCEDIMENTO

    1. Apresente plano de ação antes de codar.
    2. Implemente `dashboard/trace_engine.py` primeiro (fundação).
    3. Implemente `dashboard/app.py` em cima do trace engine com toda a UX solicitada.
    4. Execute com: `streamlit run dashboard/app.py`
    5. Devolva o log/screenshot do terminal confirmando que subiu sem erros.