# Pipeline de Pré-Processamento de Dados

Este documento mapeia o fluxo de tratamento de dados bruto para o formato consumível pelo algoritmo NSGA-II. O objetivo é assegurar a integridade espacial, temporal e de demanda, eliminando inconsistências operacionais do mundo real.



## 1. Macro-Arquitetura do Pipeline

O fluxo de dados é estruturado como um Grafo Acíclico Dirigido (DAG). O processamento é particionado em etapas sequenciais estritas.

```mermaid
flowchart TD
    R1[Itinerário Bruto]
    R2[MCO - Tempos Reais]
    R3[Estimativas de Embarque]
    R4[Pesquisa Sobe/Desce]
    
    S1(Topologia: distancias)
    S2(Temporal: tempos)
    S3(Taxas: desembarque)
    S4(Demanda: distribuicao)
    
    I1[(Distâncias & De/Para)]
    I2[(Tempos Ponto a Ponto)]
    I3[(Taxas de Desembarque)]
    I4[(Matriz de Carga O-D)]
    
    R1 --> S1 --> I1
    R2 --> S2
    I1 --> S2 --> I2
    
    R4 --> S3 --> I3
    
    R3 --> S4
    I1 --> S4
    I3 --> S4
    R2 --> S4
    S4 --> I4
```

> [!IMPORTANT]
> A ordem de execução é fundamental. O módulo de demanda exige a topologia tratada (Dicionário De/Para) para conservar passageiros de pontos aglutinados.



## 2. Ciclo de Vida da Topologia Espacial

Transformação de coordenadas geográficas puras em um grafo unidirecional de distâncias, livre de nós colidentes.

### Extração de Distâncias e Geração do De/Para
**Script:** `src/distancia_entre_pontos.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **Itinerário** | Base Bruta | [itinerario.csv](file:///C:/Users/mathe/OneDrive%20-%20UNIOESTE/TCC/_Implementacao/pre_processamento/data/01_raw/Itinerario/20260504_itinerario_transp_coletivo.csv) |
| **Sobe/Desce** | Intermediária | [data/02_intermed/geral/sobe_desce_linha/](file:///C:/Users/mathe/OneDrive%20-%20UNIOESTE/TCC/_Implementacao/pre_processamento/data/02_intermed/geral/sobe_desce_linha/) |

**Objetivo:** Projetar as coordenadas GPS no traçado oficial da linha utilizando conversão UTM (SIRGAS 2000), calcular a métrica de distância sequencial e mapear PEDs colidentes para aglutinação.

**Execução:**
```bash
python src/distancia_entre_pontos.py
```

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

Transformação de registros operacionais em tempos de viagem por aresta do grafo.

### Rateio de Tempo Real por Ponto
**Script:** `src/tempos_por_ponto.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **MCO** | Base Bruta | [mco-09-2025.csv](file:///C:/Users/mathe/OneDrive%20-%20UNIOESTE/TCC/_Implementacao/pre_processamento/data/01_raw/MatrizConsolidadaOperacional/CONVENCIONAL/mco-09-2025.csv) |
| **Topologia** | Intermediária | [data/02_intermed/linha_linha/distancias_pontos/](file:///C:/Users/mathe/OneDrive%20-%20UNIOESTE/TCC/_Implementacao/pre_processamento/data/02_intermed/linha_linha/distancias_pontos/) |

**Objetivo:** Abandonar tabelas planejadas teóricas e extrair a velocidade real do tráfego. O tempo total médio das viagens produtivas é rateado pelo comprimento do trecho físico.

**Execução:**
```bash
python src/tempos_por_ponto.py
```

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- Descarte de viagens com coluna `OCORRENCIA` preenchida (viagens desviadas ou incompletas).
- Descarte de viagens onde `TOTAL USUARIOS = 0` (viagens mortas/ociosas).
- Agrupamento direcional (`PC = 1` e `PC = 2`) e por `TIPO DIA`.
- Tratamento explícito para viagens que atravessam a meia-noite (ex: `Saida = 23:50`, `Chegada = 00:30`).
</details>

**Saída:** `data/02_intermed/linha_linha/tempos_por_ponto/{linha}.csv`



## 4. Ciclo de Vida da Demanda (Carga O-D)

Sintetização das matrizes de embarque/desembarque horário para o veículo virtual.

### 4.1. Taxas de Desembarque Históricas
**Script:** `src/taxas_desembarque.py`

| Entrada | Tipo | Caminho |
| :--- | :--- | :--- |
| **Sobe/Desce** | Intermediária | [data/02_intermed/geral/sobe_desce_linha/](file:///C:/Users/mathe/OneDrive%20-%20UNIOESTE/TCC/_Implementacao/pre_processamento/data/02_intermed/geral/sobe_desce_linha/) |
| **De/Para** | Mapa | [mapa_peds](file:///C:/Users/mathe/OneDrive%20-%20UNIOESTE/TCC/_Implementacao/pre_processamento/data/02_intermed/linha_linha/distancias_pontos/) |

**Objetivo:** Definir o percentual de passageiros que descem do ônibus em cada parada para cada faixa de horário, baseando-se no histórico.

### 4.2. Extração de Estimativas
**Script:** `src/extrair_estimativas.py`
Filtra as planilhas brutas de estimativa da Prefeitura (todas as linhas) retendo apenas as rotas-alvo. Aglutina colunas horárias (0-23) aplicando o mapa `De/Para`.

### 4.3. Simulação de Distribuição Ponto a Ponto (Ancorada no MCO)
**Script:** `src/distribuicao_embarques.py`

**Objetivo:** Distribuir os embarques estimados da Prefeitura (que têm granularidade horária) entre as viagens exatas do MCO, gerando a lotação física de cada veículo individual despachado.

<details>
<summary><b>🛠 Regras de Limpeza e Tratamento</b></summary>

- **ADR 0016:** Os embarques da hora são divididos proporcionalmente entre as viagens daquela mesma hora utilizando a catraca real (`TOTAL USUARIOS`) do MCO como peso.
- O cálculo inclui um multiplicador (`n_dias`) para normalizar o volume de um mês do MCO com o único "dia típico" fornecido pelas estimativas.
- Se o histórico do Sobe/Desce não possuir a taxa de desembarque exata para a hora `H`, o algoritmo engatilha um *fallback* para a média diária daquele respectivo Ponto.
- O ônibus é obrigatoriamente esvaziado no PC (`carga_atual = 0` no início de cada viagem). Ninguém "vira" a viagem.
- Intervenção algébrica para forçar a premissa de `Carga >= 0` em todos os nós.
</details>

**Saída Final:** `data/03_processed/{linha}/{tipo_dia}_viagens.csv`
