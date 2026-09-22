# Pipeline de Pré-Processamento de Dados

Este documento mapeia o fluxo de tratamento de dados bruto para o formato consumível pelo algoritmo NSGA-II. O objetivo é assegurar a integridade espacial, temporal e de demanda, eliminando inconsistências operacionais do mundo real.

## 0. Etapa Pré-Filtro (Offline)

Processo de execução única para determinar quais rotas são viáveis matematicamente para o NSGA-II.

### Análise e Poda de Linhas
**Script:** `src/analise_completa_linhas.py`

**Objetivo:** Avaliar todas as centenas de linhas de BH, cruzar sua presença nas 4 bases brutas (MCO, Itinerário, Estimativas, Sobe/Desce) e aplicar regras de poda restritas (ADR 0001).
Gera a "Mega Planilha" (`megadados_linhas.csv`) documentada no dicionário de dados, que fundamentou a escolha final das 4 linhas do TCC.

## 1. Macro-Arquitetura do Pipeline

O fluxo de dados é estruturado como um Grafo Acíclico Dirigido (DAG). O processamento é particionado em etapas sequenciais estritas.

```mermaid
%%{init: {"flowchart": {"curve": "linear"}} }%%
flowchart TD
    classDef raw      fill:#0d2137,stroke:#4a90d9,color:#cde8ff
    classDef script   fill:#0d2b1a,stroke:#43a047,color:#c8f0c8
    classDef intermed fill:#1e1035,stroke:#8e44ad,color:#ddb8f5
    classDef final    fill:#002b1a,stroke:#00e676,color:#b9f6ca,stroke-width:3px

    
    %% Etapa 0: Pre-Filtro (Offline)
    S0a["Poda de linhas invalidas<br>e ranqueamento (ADR 0001)<br>(analise_completa_linhas.py)"]:::script
    I0[("Mega Planilha<br>megadados_linhas.csv")]:::intermed
    S0a --> I0

    %% Fontes Brutas
    R1(["Itinerario Bruto"]):::raw
    R2(["MCO Bruto - 77 MB\nViagens despachadas - horario saida/chegada\ntotal de passageiros - PC - tipo de dia - veiculo"]):::raw
    R3(["Estimativas de Embarque\nPrefeitura BH"]):::raw
    R4(["Pesquisa Sobe/Desce\nSUMOB"]):::raw
    R5(["Cadastro de Frota\nSUMOB"]):::raw

    %% Ramo 1: distancia_entre_pontos.py
    S1a["Projecao UTM dos PEDs\nno tracado oficial da linha"]:::script
    S1b["Aglutinacao de PEDs colidentes"]:::script
    S1c["Calculo de distancia por trecho\ne geracao do Dicionario De/Para\n(distancia_entre_pontos.py)"]:::script
    I1[("Distancias e De/Para\n02_intermed/distancias_pontos/")]:::intermed

    %% Ramo 2: tempos_por_ponto.py
    S2a["Filtra MCO: remove ociosas e trata virada de dia"]:::script
    S2b["Calcula media de tempo total\npor rota e tipo de dia"]:::script
    S2c["Rateio proporcional a distancia de cada trecho\n-> tempo em segundos por aresta\n(tempos_por_ponto.py)"]:::script
    I2[("Tempos por Trecho\n02_intermed/tempos_por_ponto/")]:::intermed

    %% Ramo 3: filtrar_mco.py
    S3a["Filtra viagens produtivas\nPC em 1 ou 2 - sem ocorrencia - usuarios > 0"]:::script
    S3b["Converte SAIDA em datetime completo\ne deriva coluna SENTIDO: Ida ou Volta"]:::script
    S3c["Particiona por linha e tipo de dia\nordenado por SAIDA\n(filtrar_mco.py)"]:::script
    I3[("MCO Filtrado\n02_intermed/mco_linhas/")]:::intermed

    %% Ramo 4: taxas_desembarque.py
    S4a["Aplica Dicionario De/Para\nnos PEDs da pesquisa Sobe/Desce"]:::script
    S4b["Encadeia saldo por viagem individual\nData Pesquisa - Rota - Hora Viagem"]:::script
    S4c["Agregaçao via Janela Deslizante\n(Rolling Window - ADR 0019)"]:::script
    S4d["Taxa = Desembarque / Saldo_Anterior\n(taxas_desembarque.py)"]:::script
    I4[("Taxas de Desembarque\n02_intermed/taxas_desembarque/")]:::intermed

    %% Ramo 5: extrair_estimativas.py
    S5a["Filtra linhas-alvo\nda base bruta"]:::script
    S5b["Aplica De/Para topológico\nADR 0006"]:::script
    S5c["Transfere embarques do Terminal\nFinal para a Origem (ADR 0017)\n(extrair_estimativas.py)"]:::script
    I5[("Estimativas por Linha\n02_intermed/estimativas_linha/")]:::intermed

    %% Ramo 6: calcular_headways.py
    S6a["Filtra viagens produtivas de dias úteis"]:::script
    S6b["Parea PC1 e PC2 em Ciclos\n(calcular_headways.py)"]:::script
    I6[("Headways\n02_intermed/headways/")]:::intermed

    %% Ramo 7: gerar_parametros_frota.py
    S7a["Filtra padroes validos (ABNT)\nremove outliers (area > 30, assentos < 5)"]:::script
    S7b["Agrega area util (media)\ne assentos (moda)"]:::script
    S7c["Calcula capacidade em pe\ne lotacao maxima\n(gerar_parametros_frota.py)"]:::script
    I7[("Parametros Frota (JSON)\n02_intermed/geral/")]:::intermed

    %% Ramo 8: calcular_cvkm.py
    S8a["Calcula CMB, CLB, CAR, CRD\nCPA_km e CAB por tipo de veículo"]:::script
    S8b["Exibe tabela de conferência\ne serializa resultado\n(calcular_cvkm.py)"]:::script
    I8[("CV_km por Tipo (JSON)\n02_intermed/geral/cvkm_por_tipo.json")]:::intermed

    %% Ramo 9: gerar_cromossomo_base.py
    S9a["Agrupa viagens por Ciclo_ID e cruza Frota"]:::script
    S9b["Extracao da Moda por posicao<br>(gerar_cromossomo_base.py)"]:::script
    I9[("Baseline Empirico (JSON)<br>03_processed/cromossomo_base.json")]:::final

    %% Integrador Final
    D1["Rateio Proporcional MCO (ADR 0016)\nTrip Chaining (ADR 0014)\n(distribuicao_embarques.py)"]:::script
    D2["Montagem da Estrutura de Entrada\n(montar_estrutura_entrada.py)"]:::script
    
    %% NSGA-II
    NSGA[("Output Final (.pkl)\nPara o NSGA-II\n03_processed/estrutura_nsga2.pkl")]:::final

    %% Fluxo
    R1 --> S1a --> S1b --> S1c --> I1

    R2 --> S2a
    I1 --> S2a --> S2b --> S2c --> I2

    R2 --> S3a --> S3b --> S3c --> I3

    R4 --> S4a
    I1 --> S4a --> S4b --> S4c --> S4d --> I4

    R3 --> S5a
    I1 --> S5a --> S5b --> S5c --> I5

    R2 --> S6a --> S6b --> I6

    R5 --> S7a --> S7b --> S7c --> I7

    S8a --> S8b --> I8

    I3 --> D1
    I5 --> D1

    R5 --> S9a
    I3 --> S9a --> S9b --> I9

    D1 --> D2
    I4 -.->|taxas| D2
    I2 -.->|distancias e tempos| D2
    I6 -.->|headways| D2
    I7 -.->|capacidades| D2
    I8 -.->|CV_km| D2
    
    D2 --> NSGA
```

> [!IMPORTANT]
> A ordem de execução é fundamental. O módulo de demanda exige a topologia tratada (Dicionário De/Para) para conservar passageiros de pontos aglutinados e manter a coerência nas chaves.

## 2. Ciclo de Vida da Topologia Espacial

Transformação de coordenadas geográficas puras em um grafo unidirecional de distâncias, livre de nós colidentes.

### Extração de Distâncias e Geração do De/Para
**Script:** `src/distancia_entre_pontos.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **Itinerário** | Base Bruta | `data/01_raw/Itinerario/20260504_itinerario_transp_coletivo.csv` |
| **Sobe/Desce** | Intermediária | `data/02_intermed/geral/sobe_desce_linha/` |

**Objetivo:** Projetar as coordenadas GPS no traçado oficial da linha utilizando conversão UTM (SIRGAS 2000), calcular a métrica de distância sequencial e mapear PEDs colidentes para aglutinação.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- Remoção de linhas sem sequência numérica.
- Remoção de coordenadas nulas (`NaN`).
- Pontos com a exata mesma Latitude e Longitude são colapsados.
- Pontos cujas projeções ortogonais resultam no mesmo limite geométrico (distância = 0) são aglutinados.
- Exportação de um Dicionário de Transição (De/Para) mapeando os nós deletados para os nós sobreviventes, prevenindo perda de demanda em scripts futuros (ADR 0009).
</details>

**Saída:** `data/02_intermed/linha_linha/distancias_pontos/{linha}.csv`

## 3. Ciclo de Vida da Dinâmica de Veículos

Transformação de registros operacionais em tempos de viagem por aresta do grafo e intervalos de atendimento.

### 3.1. Rateio de Tempo Real por Ponto
**Script:** `src/tempos_por_ponto.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **MCO** | Base Bruta | `data/01_raw/MatrizConsolidadaOperacional/CONVENCIONAL/mco-09-2025.csv` |
| **Topologia** | Intermediária | `data/02_intermed/linha_linha/distancias_pontos/` |

**Objetivo:** Abandonar tabelas planejadas teóricas e extrair a velocidade real do tráfego. O tempo total médio das viagens produtivas é rateado pelo comprimento do trecho físico.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- Descarte de viagens com coluna `OCORRENCIA` preenchida (viagens desviadas ou incompletas).
- Descarte de viagens onde `TOTAL USUARIOS = 0` (viagens mortas/ociosas).
- Agrupamento direcional (`PC = 1` e `PC = 2`) e por `TIPO DIA`.
- Tratamento explícito para viagens que atravessam a meia-noite (ex: `Saida = 23:50`, `Chegada = 00:30`).
</details>

**Saída:** `data/02_intermed/linha_linha/tempos_por_ponto/{linha}.csv`

### 3.2. Cálculo de Headways
**Script:** `src/calcular_headways.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **MCO** | Base Bruta | `data/01_raw/MatrizConsolidadaOperacional/CONVENCIONAL/mco-09-2025.csv` |

**Objetivo:** Medir o intervalo de tempo (headway) percebido pelos passageiros no início de cada ciclo (Saída do PC1) para alimentar a otimização do NSGA-II.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- Foco exclusivo em Dias Úteis (ADR 0015).
- Descarte de viagens com `OCORRENCIA` preenchida ou vazias (`TOTAL USUARIOS = 0`).
- Viagens de PC=1 (Ida) e PC=2 (Volta) são ordenadas cronologicamente e pareadas para formar ciclos indivisíveis.
- O headway é calculado unicamente pela diferença de tempo entre as saídas consecutivas do PC1.
- Viradas de meia-noite são corrigidas para manter a continuidade cronológica.
</details>

**Saída:** `data/02_intermed/linha_linha/headways/{linha}.csv`

## 4. Ciclo de Vida da Demanda (Carga O-D)

Sintetização das matrizes de embarque/desembarque horário para o veículo virtual.

### 4.1. Taxas de Desembarque Históricas
**Script:** `src/taxas_desembarque.py`

**Objetivo:** Definir o percentual de passageiros que descem do ônibus em cada parada para cada faixa de horário, baseando-se no histórico, pós-aplicação do mapa topológico De/Para.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- **ADR 0019:** Agrupamento via *Rolling Window* (Janela Deslizante). Para resolver o problema de esparsidade de dados (Data Sparsity) da base amostral de 2018 e ainda permitir o cruzamento com o tempo de despacho exato do MCO, as taxas não são calculadas para a "hora cheia" isolada. O cálculo varre o dia a cada 10 minutos (passo), buscando passageiros em uma janela centralizada de 60 minutos (tamanho).
</details>

### 4.2. Extração de Estimativas
**Script:** `src/extrair_estimativas.py`

Filtra as planilhas brutas de estimativa da Prefeitura. Aplica o mapa `De/Para` topológico e implementa a regra de Trip Chaining (ADR 0017) transferindo embarques registrados no PED final para o PED de origem, evitando falsos repiques de lotação.

### 4.3. Simulação de Distribuição Ponto a Ponto (Ancorada no MCO)
**Script:** `src/distribuicao_embarques.py`

**Objetivo:** Distribuir os embarques estimados da Prefeitura entre as viagens exatas do MCO. O cálculo real de lotação (Carga do Veículo) é delegado para a fase de simulação no NSGA-II.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- **ADR 0016:** Os embarques da hora são rateados proporcionalmente entre as viagens daquela hora utilizando a catraca real (`TOTAL USUARIOS`) como peso.
</details>

**Saída:** `data/02_intermed/linha_linha/embarques_rateados/{linha}/{tipo_dia}.csv`

### 4.4. Montagem da Estrutura de Entrada
**Script:** `src/montar_estrutura_entrada.py`

**Objetivo:** Consolidar todos os outputs intermediários (embarques rateados, taxas históricas, distâncias, tempos, headways, parâmetros de frota e custos) em uma única estrutura otimizada (`.pkl`) para rápido consumo em memória pelo NSGA-II.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- **Imputação de Ciclos Órfãos (Fallback de Vizinhança):** Devido ao algoritmo de *nearest-match* (ADR 0020), viagens reais podem se acumular em ciclos adjacentes, deixando alguns ciclos teóricos sem associação (0 embarques). Para impedir que o NSGA-II receba viagens irrealisticamente vazias, o pipeline identifica esses ciclos órfãos e imputa a curva de embarques integral (PED a PED) copiada do ciclo válido cronologicamente mais próximo (ADR 0023).
</details>

**Saída Final:** `data/03_processed/estrutura_nsga2.pkl`

## 5. Ciclo de Vida dos Parâmetros Físicos da Frota

Consolidação das características técnicas (capacidade e lote) dos diferentes padrões de veículos urbanos para a simulação do NSGA-II.

### 5.1. Extração de Capacidades
**Script:** `src/gerar_parametros_frota.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **Cadastro de Frota** | Base Bruta | `data/01_raw/Frota/cadastro_frota_abril_2025.xlsx` |

**Objetivo:** Obter valores realistas de Área Útil (m²) e Assentos (moda) direto da base cadastral em operação real (SUMOB) e aplicar densidades legais (ABNT NBR 15570) para calcular as capacidades operacionais dinâmicas.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- Apenas os 4 padrões regulamentados (Miniônibus, Convencional, BRT Padron e BRT Articulado) são mantidos. O padrão "86" é ignorado.
- Remoção de linhas sem Área Útil reportada.
- Remoção de *outliers* na malha fina (veículos cadastrados com erro de digitação: área > 30 m² ou assentos < 5).
- Densidade legal definida estatisticamente via `PARAMETROS.py` (4 ou 5 passageiros por m² livre).
</details>

**Saída Final:** `data/02_intermed/geral/parametros_frota.json`

## 6. Custo Variável por Quilômetro (CV_km)

Cálculo analítico do custo operacional variável por km para cada tipo de veículo, sem dependência de dados tabulares externos — alimentado exclusivamente por `PARAMETROS.py`.

### 6.1. Cálculo de CV_km por Tipo
**Script:** `src/calcular_cvkm.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **Parâmetros de custo** | Constantes Python | `src/PARAMETROS.py` |

**Objetivo:** Decompor o custo variável por km em seus seis componentes (CMB, CLB, CAR, CRD, CPA_km, CAB) para cada um dos quatro tipos de veículo do TCC (`mini`, `basico`, `padron`, `articulado`), exibir tabela de conferência no terminal e persistir o resultado.

**Fórmula:**
```
CV_km(tipo) = CMB + CLB + CAR + CRD + CPA_km + CAB

CMB     = consumo_diesel(tipo) × preco_diesel(sistema)
CLB     = CMB × coef_lubrificante                        # 2,9% do custo combustível — ANTP 2017
CAR     = consumo_diesel(tipo) × coef_arla × preco_arla  # 5% do volume diesel — ANTP 2017
CRD     = ((preco_pneu + n_recap × preco_recap) × n_pneus) / VDU
CPA_km  = CPA_mensal(tipo) / km_veiculo_mes(sistema)     # Opção B2 — IT SUMOB 005/2025
CAB     = CAB_anual_total / prod_km_anual_conv            # constante global
```

<details>
<summary><b>🛠 Decisões de Modelagem</b></summary>

- **Midiônibus excluído:** TCC opera com 4 tipos (`mini`, `basico`, `padron`, `articulado`). Ver GEMINI.md seção 6.
- **Preço diesel diferenciado:** `mini` usa preço do Sistema Suplementar (R$ 5,750/L); demais usam Sistema Convencional (R$ 4,614/L) — IT SUMOB 005/2025.
- **Conversão CPA (Opção B2):** km/veíc/mês provém da IT SUMOB 005/2025, separado por sistema — `mini` usa 4.483,73 km/veíc/mês (Suplementar); demais usam 4.871,63 km/veíc/mês (Convencional).
- **CAB:** rateado pela produção km anual do sistema convencional (157.957.845,84 km/ano), resultando em R$ 0,0272/km para todos os tipos.

</details>

**Saída Final:** `data/02_intermed/geral/cvkm_por_tipo.json`

## 7. Geração do Cromossomo Base Real

Inferência da alocação empírica de frota observada na operação real para efeitos de comparação no espaço multiobjetivo.

### 7.1. Extração do Baseline
**Script:** `src/gerar_cromossomo_base.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **MCO Filtrado** | Intermediária | `data/02_intermed/mco_linhas/` |
| **Cadastro de Frota** | Base Bruta | `data/01_raw/Frota/cadastro_frota_abril_2025.xlsx` |

**Objetivo:** Cruzar o veículo real que operou a viagem com o cadastro da frota para inferir o Padrão ABNT utilizado. Como a operação sofre flutuações, extrai-se a **Moda** estatística do tipo de ônibus para cada `Ciclo_ID` ao longo dos dias úteis.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- **Sequenciamento Cronológico:** Utiliza a mesma base matemática de emparelhamento do script de headways. Em viagens bidirecionais, a quantidade de ciclos no dia é truncada pelo mínimo de viagens entre PC1 e PC2 para garantir pareamento estrito.
- **Mapeamento de Frota:** O código do veículo é convertido no índice de domínio do NSGA-II (0 a 3). Veículos de padrões ignorados ativam um *fallback* seguro.
- **Moda Agregada:** A matriz de `Ciclo_ID` vs. `Data` é condensada extraindo a moda, garantindo a intenção operacional majoritária para aquele horário, isolando quebras e desvios pontuais.

</details>

**Saída Final:** `data/03_processed/cromossomo_base.json`
