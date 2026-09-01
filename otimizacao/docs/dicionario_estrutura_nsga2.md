# Dicionário de Dados: Estrutura de Entrada do NSGA-II

Este documento descreve o esquema de dados exportado pelo script `montar_estrutura_entrada.py` no arquivo `pre_processamento/data/03_processed/estrutura_nsga2.pkl`.

## 1. Estrutura Raiz

Ao carregar o arquivo `.pkl` usando `pickle.load()`, você recebe um `dict` (Dicionário Python) principal com duas chaves principais:

| Chave | Tipo | Descrição |
|---|---|---|
| `dias` | `dict` | Dicionário contendo a hierarquia operacional separada por tipo de dia (ex: `'util'`). |
| `parametros_frota` | `list` | Lista contendo os dados técnicos de cada tipo de veículo (índice 0 = MINIÔNIBUS, 1 = CONVENCIONAL, 2 = BRT PADRON, 3 = BRT ARTICULADO). |

> **Exemplo de acesso:**
> ```python
> dados = pickle.load(open('estrutura_nsga2.pkl', 'rb'))
> dados_uteis = dados['dias']['util']
> capacidade_conv = dados['parametros_frota'][1]['capacidade_media']
> ```

---

## 2. Parâmetros de Frota (`parametros_frota`)

A lista de frota é indexada perfeitamente pelo valor numérico do Gene (variável de decisão) do NSGA-II. A ordem dos índices é:
- **0**: MINIÔNIBUS
- **1**: CONVENCIONAL
- **2**: BRT PADRON
- **3**: BRT ARTICULADO

Para cada padrão, os seguintes dados estão disponíveis no dicionário interno da lista:

| Atributo | Tipo | Descrição |
|---|---|---|
| `area_util_media` | `float` | Área livre do piso do ônibus (m²), descontando caixas de roda, catracas e áreas restritas. |
| `moda_assentos` | `int` | Número mais frequente (Moda) de assentos disponíveis na frota real deste padrão. |
| `media_assentos` | `float` | Média estatística exata de assentos na frota. |
| `densidade_legal` | `int` | Limite normativo (pass/m²) para passageiros em pé (4 para Miniônibus, 5 para o restante). |
| `capacidade_passageiros_pe` | `float` | Capacidade máxima de passageiros em pé (`area_util_media` × `densidade_legal`). |
| `capacidade_media` | `float` | Lotação máxima total do veículo (`media_assentos` + `capacidade_passageiros_pe`). |

---

## 3. Hierarquia de Operação (`dias`)

O dicionário `dias` contém as linhas indexadas pelo código, estruturadas através de **Dataclasses**.

**Caminho de acesso:** `dados['dias']['util']['638_01']` → Retorna um objeto `LinhaData`.

### 3.1 Objeto `LinhaData`
Representa os atributos globais de uma linha e contém todos os seus ciclos.

| Atributo | Tipo | Descrição |
|---|---|---|
| `linha` | `str` | O código da linha (ex: `'638_01'`). |
| `rota_tipo` | `str` | Tipo da linha: `'circular'` (apenas ida) ou `'linear'` (ida e volta). |
| `dist_total_linha_m` | `float` | Distância total da viagem completa da linha em metros (Ida + Volta, se existir). Este valor é fixo para qualquer ciclo. |
| `custo_por_tipo` | `dict[str, float]` | Dicionário contendo o custo fixo despachado para cada ciclo, calculado por tipo de ônibus (ex: `{'MINIÔNIBUS': 35.50, 'CONVENCIONAL': 42.10}`). Ideal para cálculo de O(1) da função F1. |
| `ciclos` | `list[CicloData]` | Lista ordenada cronologicamente contendo todos os ciclos (viagens) operados pela linha. |

### 3.2 Objeto `CicloData`
Representa uma viagem de ciclo completo (Ida e Volta). É análogo ao "Gene" base do seu Algoritmo Genético.

| Atributo | Tipo | Descrição |
|---|---|---|
| `ciclo_id` | `int` | ID do ciclo (inicia em 1), alinhado com o arquivo original de headways. |
| `hora_saida_min` | `float` | Horário de saída do PC1 em **minutos** desde a meia-noite (ex: `420.5` para 07:00:30). |
| `faixa_horaria_key` | `str` | A chave de faixa de horário truncada usada nas taxas (ex: `'07:10'`). |
| `headway_min` | `float` | Tempo de espera (Headway) em **minutos** até a partida do próximo ciclo. Útil para penalidades de espera na F2. |
| `tabela_mestre` | `list[PEDData]` | A sequência topológica de todos os PEDs que o ônibus percorrerá no ciclo (sendo `[Ida]` para circulares e `[Ida] + [Volta]` para lineares). |

### 3.3 Objeto `PEDData`
Representa as métricas exatas do momento que o ônibus para em um Ponto de Embarque/Desembarque (PED) em um ciclo específico.

| Atributo | Tipo | Descrição |
|---|---|---|
| `sequencia_ped` | `int` | O ID Topológico do ponto (corresponde ao `PED_Origem`). Pode haver saltos, não use como índice de array. |
| `embarques` | `float` | Média histórica de pessoas (número contínuo) que embarcam neste PED, neste ciclo. |
| `taxa_desembarque` | `float` | Fator multiplicador de `0.0` a `1.0`. Representa a fração da lotação atual que vai descer neste ponto. *No último PED da rota, será forçado a 1.0*. |
| `distancia_prox_m` | `float` | Distância em metros até o próximo PED da sequência. *Será 0.0 no último PED do ciclo*. |
| `tempo_prox_seg` | `float` | Tempo histórico de viagem em segundos até o próximo PED. *Será 0.0 no último PED do ciclo*. |

---

## 4. Lógica Prática no NSGA-II

Ao projetar sua função de lotação (F2), o fluxo de acesso ficará elegantemente simples:

```python
# Simulando a viagem para o primeiro ciclo da linha usando ônibus Convencional
ciclo = dados_uteis['638_01'].ciclos[0]
lotacao_atual = 0

for ped in ciclo.tabela_mestre:
    # 1. Quantas pessoas descem?
    desceram = lotacao_atual * ped.taxa_desembarque
    lotacao_atual -= desceram
    
    # 2. Quantas tentam subir?
    subiram_tentativa = ped.embarques
    
    # ... aqui entra sua regra de capacidade limite ...
```
