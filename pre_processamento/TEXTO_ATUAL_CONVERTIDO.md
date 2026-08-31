> texto TCC convertido para markdown em 24/08. esse texto é o entregue na prévia.
# Introdução

Capítulo apresenta contextualização sobre tema e problema, objetivos gerais e específicos.

## Contextualização

Transporte coletivo importante para movimentação urbana. Pessoas dependem de ônibus. Empresas devem manter serviço, enfrentar desafio de arcar custos de forma inteligente e sustentável em sistema de demanda elástica [@ibeas2014].

Literatura comprova ineficiência em horários de vale (menor demanda) devido operação veículos grandes ociosos [@potter2003transport]. Paralelamente, necessário compromisso com qualidade para atender usuários e atrair usuários transporte individual, satisfazendo interesses socioambientais [@perez2018]. Gera conflito objetivos: melhora um piora outro. *Trade-off* entre custo e qualidade [@tian2016]. Conflito clássico conhecido como **Problema de Design e Configuração de Frequências da Rede de Trânsito** (*Transit Network Design and Frequency Setting Problem* - TNDFSP [^1]).

Problemas propícios para simulação e modelagem. Revisões sobre TNDFSP mostram conjunto subproblemas NP-difíceis. Natureza multiobjetivo e dependência requer meta-heurísticas e modelagem robustas. Algoritmos Genéticos (AG) mais utilizados. Métodos como *Non-dominated Sorting Genetic Algorithm II* (NSGA II) [@deb2002nsgaII] aceitos para TNDFSP.

Aplicação prática essencial. Muitos trabalhos resolvem apenas rede Mandl [@mandl1980], instância pequena (15 nós, 21 ligações). Serve *benchmarking* mas não representa complexidade real. Modelos reais necessários. Trabalho utilizará dados reais três linhas Belo Horizonte (BH).

## Objetivos

Avaliar aplicabilidade NSGA-II para otimização frotas ônibus visando diminuir custos e melhorar qualidade. Especificamente:

1.  Compreender características transporte público BH via dados SUMOB;
2.  Identificar estratégias multiobjetivo mais utilizadas para frotas;
3.  Desenvolver modelo multiobjetivo para minimizar custo e desconforto;
4.  Implementar e validar simulações práticas;
5.  Analisar impacto (financeiro e qualidade) redução tamanho ônibus.

[2](#revisao){reference-type="ref+label" reference="revisao"} apresenta problema carga, subproblema MVT-VSP, relaciona conflito usuário-operador, fundamenta custo e qualidade. Detalha AG e NSGA-II. Expõe trabalhos relacionados. [3](#metodologia){reference-type="ref+label" reference="metodologia"} detalha (1) premissas, (2) modelagem biobjetivo, (3) restrições e (4) dados.

# Revisão Bibliográfica {#revisao}

Capítulo revisa bibliografia, evidencia lacuna. Contextualiza problemas transporte, hierarquia, nomenclaturas até chegar problema estudado. Fundamenta técnicas.

## Descrição do problema

Problema transporte genérico: distribuir cargas origens para destinos minimizando recursos [@IntroducaoPesquisaOperacional]. Carga pessoas = **Problema de Transporte de Passageiros** (PTP). Conflito operador vs usuário: operador minimiza custos, usuário maximiza qualidade. Conflito motiva otimização multiobjetivo.

PTP urbano veículos públicos = **Problema de Design de Redes de Rotas de Trânsito** (TRNDP). Engloba rotas, frequências, veículos.

Planejamento clássico 5 níveis: (1) Design Rede Rotas (TNDP), (2) Frequências (TNFSP), (3) Tabelamento Horários (TNTP), (4) Escalonamento Veículos (VSP), (5) Escalonamento Tripulação (CSP).

Operador minimiza custos. ANTP divide: custos variáveis (CV) dependentes quilometragem (combustível, lubrificantes, ARLA 32, rodagem, peças, ambientais); custos fixos (CF) invariáveis (depreciação, remuneração capital, salários, despesas).

Custos crescem com tamanho veículo. Operador busca maximizar lotação via: (1) distanciar pontos, (2) reduzir rotas, (3) reduzir veículos, (4) reduzir frequências, (5) reduzir capacidade. Usuário busca oposto: tempos espera curtos, mais pontos, viagens rápidas, baixa lotação. Objetivos opostos.

[\[quad:NomeclaturaDefinicaoTNP\]](#quad:NomeclaturaDefinicaoTNP){reference-type="ref+label" reference="quad:NomeclaturaDefinicaoTNP"} descreve subproblemas.

::: quadro
  **Problema**   **Definição / Descrição**                                             **Conflito (Usuário vs Operador)**
  -------------- --------------------------------------------------------------------- ----------------------------------------------------------------------------------------------
  TNDP           Definição das rotas e localização dos pontos de parada.               Cobertura e acessibilidade vs. quantidade e tamanho de rotas mínimo.
  TNFSP          Determinação do número de viagens e intervalos (*headways*).          Viagens suficientes para diminuir tempo de espera vs. viagens espaçadas para reduzir custos.
  TNTP           Definição dos horários de partida e chegada.                          Menos tempo de transferência vs. uso eficiente de turnos.
  VSP            Determinação da sequência de viagens (blocos) para cada veículo.      Não afeta usuário.
  CSP            Atribuição de motoristas aos serviços de ônibus (jornadas/escalas).   Não afeta usuário.
:::

Lotação: ônibus têm assentos limitados e espaço em pé. Usuários preferem sentar. Desconforto gera evasão modal. Estudos [@wardman2001; @wardman2011] mostram viés cognitivo: passageiro em pé sente tempo 2,32 vezes mais devagar.

Quantificação desconforto: multiplicador aglomeração (*Crowding Multiplier*). Mensurado por passageiros/m² útil[^2]. Abordagens contínuas/discretas. Penalidade superlotação ($6 \text{ pass}/m^2$) 2,5 vezes maior. Multiplicador linear: $W = \beta_1 + \beta_2 \cdot \rho$. usa níveis serviço [@TCQSM2013].

Literatura [@vuchic2017urban; @ceder2007public; @TCQSM2013] usa minutos-passageiro (tempo total trânsito). Multiplicador lotação forma **minutos-passageiro percebidos**, métrica desconforto generalizada.

Trabalho aprofunda VSP (alocar frota em viagens minimizando tamanho). assume capacidade fixa. agrega tamanho veículo variável. Variável **Problema de Escalonamento de Veículos com Múltiplos Tipos de Veículos** (MVT-VSP). MVT-VSP considera tipos veículos, capacidades, custos. Tamanho afeta conflito operador-usuário.

MVT-VSP visa alocar veículo para cada viagem minimizando custo. Trabalho desconsidera limitação disponibilidade frota.

## Abordagens para o problema

Busca Tabu [@buscatabu], Subida Encosta: mono-objetivo. Recozimento Simulado (*Simulated Annealing*): busca populacional, evita subótimas. Usados híbridos [@iliopoulou2019metaheuristics; @talbi2016].

Algoritmos Evolucionários: Otimização Enxame Partículas (PSO) [@kennedy1995PSO]. Algoritmo Genético (AG) [@holland1973AG]: baseado evolução Darwin. Inicializa soluções, itera para encontrar ótima. Customizáveis, adequados TNDP.

### Algoritmos genéticos

AG inicializa **população** $N$ elementos aleatórios (**indivíduos** = soluções). Itera gerações: avalia, seleciona, opera (cruzamento/mutação).

Representação cromossomos: (1) binária (bits), (2) real/inteira (quantidades/conjuntos).

Avaliação via função *fitness* (qualidade). Maximização ou minimização.

Seleção para cruzamento:
- Amostragem aleatória
- Amostragem direta
- Seleção por torneio: subconjuntos, escolhe melhor.
- Seleção por roleta: probabilidade proporcional *fitness*. Mais utilizada.
- Seleção por *ranking*: probabilidade baseada posição.
Elitismo: mantém melhores soluções.

Cruzamento (recombinação):
- Cruzamento um ponto (*One-point crossover*)
- Cruzamento múltiplos pontos. **Cruzamento de Dois Pontos**.
- Cruzamento uniforme (*Uniform Crossover*)
- Cruzamentos representação real (Aritmético, SBX)

<figure id="fig:cruzamento">
<p><img src="cruzamento.png" style="width:100.0%" alt="image" /> <span
id="fig:cruzamento" data-label="fig:cruzamento"></span></p>
<figcaption>Exemplo de cruzamento de dois pontos</figcaption>
</figure>

Mutação: modificações aleatórias evita estagnação. Taxa mutação < 5%.
- Mutação Aleatória **(***Random Mutation***)**
- Mutação de Troca **(**Swap Mutation**)**
- Mutação por Rastejamento **(***Creep Mutation***)**

Critério parada: limite iterações, alvo *fitness*, estagnação. Duplicatas/inválidos tratados com penalização ou reparação.

AG resolve objetivo único. Multiobjetivo: soma ponderada ou restrições. Requer MOEA e NSGA-II.

### Non-dominated Sorting Genetic Algorithm II {#nsgaii}

NSGA-II [@deb2002nsgaII] extensão AG para multiobjetivo. Busca conjunto Pareto-ótimo (soluções não dominadas).
Processo: (1) Seleção, cruzamento, mutação; (2) união $2N$; (3) seleciona melhores $N$.

Dominância: $a$ domina $b$ se $a$ melhor/igual em todos objetivos, melhor em pelo menos um.

Índice ordenação: hierarquiza níveis. Indicador aglomeração (*Crowding Distance* $\delta$): distância vizinhos. Mantém diversidade.

<figure id="fig:pf">
<p><img src="pareto.png" style="width:45.0%" alt="image" /> <span
id="fig:pf" data-label="fig:pf"></span></p>
<figcaption>Exemplo de um problema de otimização com dois objetivos
(<span class="math inline"><em>f</em><sub>1</sub></span> e <span
class="math inline"><em>f</em><sub>2</sub></span>) contendo três frentes
de Pareto</figcaption>
</figure>

Seleção NSGA-II usa função ranqueamento $R$ baseada índice $I$ e $\delta$.

## Trabalhos Correlatos

TRNDP usa meta-heurísticas, frotas heterogêneas, demanda elástica.
Demanda elástica: evasão modal. Demanda variável: variação temporal (pico/vale). Poucos estudos unem multiobjetivo, demanda variável, tamanho ônibus.

otimizam frota/headways, mono-objetivo. adiciona demanda elástica.
, ,  (multiobjetivo/AG) consideram demanda variável mas frota homogênea.
usa MOCell multiobjetivo demanda variável heterogênea. usa NSGA-II MVT-VSP em metrópoles chinesas: frotas mistas reduzem custos sem penalizar passageiros.

Trabalho atual aplica NSGA-II, capacidade ônibus variável, estudo BH.

# Metodologia

Modelo multiobjetivo frota heterogênea. Premissas, funções matemática, restrições, implementação, dados.

## Premissas

1.  Desconsidera limitações espaciais vias;
2.  Desconsidera variação velocidade, assume *headway* constante;
3.  Desconsidera limitação quantidade frota;
4.  Desconsidera custos troca veículos;
5.  Usuários excedentes esperam próximo ônibus;
6.  Usuários preferem sentar.

## Modelagem

$V = \{v_1, \dots , v_n\}$ viagens linha[^6],
$T = \{\text{Mini, Convencional, Padron, Articulado}\}$ tipos veículos. $x_v \in T$ variável decisão (tipo veículo).
Vetor $X = [x_1, \dots ,x_n]$. Representação inteira (Mini=1, Conv=2, Padron=3, Art=4)[^7].
$A_t$ assentos, $C_t$ capacidade total[^8].

<figure id="fig:Cromossomo">
<p><img src="cromossomo.png" style="width:100.0%" alt="image" /> <span
id="fig:Cromossomo" data-label="fig:Cromossomo"></span></p>
<figcaption>Ilustração do cromossomo representando cada indivíduo da
população</figcaption>
</figure>

Função minimização $f = {f_1, f_2}$: $f_1$ minimiza custos operacionais, $f_2$ minimiza minutos-passageiro percebidos.

$f_1$ foca Custo Variável quilômetro ($CV_{km}$). Desconsidera custos fixos.
$D_L$ distância linha, $f_1$ soma custos viagens ([\[eq:f1\]](#eq:f1){reference-type="ref+label" reference="eq:f1"}).

$$\label{eq:f1}
    f_1(X) = \sum_{v=1}^{n} \big(CV_{km}(x_v) \cdot D_L\big)$$

$CV_{km}$ isola combustível, lubrificantes, ARLA 32, pneus, manutenção ([\[eq:cv_km\]](#eq:cv_km){reference-type="ref+label" reference="eq:cv_km"}).

$$\label{eq:cv_km}
    CV_{km}(x_v) = C_{comb}(x_v) + C_{lub}(x_v) + C_{arla}(x_v) + C_{pneu}(x_v) + C_{man}(x_v)$$
em que:
-   $C_{comb}(x_v)$ custo diesel;
-   $C_{lub}(x_v)$ custo lubrificantes;
-   $C_{arla}(x_v)$ custo ARLA 32;
-   $C_{pneu}(x_v)$ custo rodagem;
-   $C_{man}(x_v)$ custo manutenção.

Para $f_2$, viagem $v$ paradas $i \in [1,k]$.
Índice desconforto baseado minutos-passageiro penalizado $PMP(X)$ ([\[eq:f2\]](#eq:f2){reference-type="ref+label" reference="eq:f2"}).

$$\label{eq:f2}
    f_2(X) = \sum_{v=1}^{n} \sum_{i=1}^{k-1} \big(TS_{v,i} + TP_{v,i}\big) + \sum_{v=1}^{n} \sum_{i=1}^{k} \big(TE_{v,i}\big)$$
em que:
-   $TS_{v,i}$ tempo percebido sentados trecho $i$ a $i+1$;
-   $TP_{v,i}$ tempo percebido penalizado em pé trecho $i$ a $i+1$;
-   $TE_{v,i}$ tempo espera excedentes ponto $i$.

Cálculos ([\[eq:ts\]](#eq:ts){reference-type="ref+label" reference="eq:ts"}, [\[eq:tp\]](#eq:tp){reference-type="ref+label" reference="eq:tp"}, [\[eq:te\]](#eq:te){reference-type="ref+label" reference="eq:te"}):
$$\label{eq:ts}
    TS_{v,i} = T_{v,i} \cdot \min(P_{v,i}, A_{x_v})$$ $$\label{eq:tp}
    TP_{v,i} = T_{v,i} \cdot W_{v,i} \cdot \max(0, P_{v,i} - A_{x_v})$$
$$\label{eq:te}
    TE_{v,i} = H_{v,i} \cdot S_{v,i}$$ em que:
-   $T_{v,i}$ tempo viagem $i$ até $i+1$;
-   $P_{v,i}$ passageiros bordo após saída $i$;
-   $A_{x_v}$ assentos veículo $x_v$;
-   $W_{v,i}$ multiplicador penalidade desconforto;
-   $H_{v}$ *headway* até próxima viagem $v+1$;
-   $S_{v,i}$ sobra atualizada não embarcaram $i$.

Lotação nominal ([\[eq:l_nominal\]](#eq:l_nominal){reference-type="ref+label" reference="eq:l_nominal"}):
$$\label{eq:l_nominal}
    L_{v,i} = P_{v,i-1} + E_{v,i} - D_{v,i} + S_{v-1,i}$$ em que:
-   $L_{v,i}$ lotação nominal $i$;
-   $P_{v,i-1}$ passageiros bordo antes $i$;
-   $E_{v,i}$ embarques base $i$;
-   $D_{v,i}$ desembarques $i$;
-   $S_{v-1,i}$ sobra viagem anterior $v-1$ ponto $i$.

Desembarques ([\[eq:desembarque\]](#eq:desembarque){reference-type="ref+label" reference="eq:desembarque"}):
$$\label{eq:desembarque}
    D_{v,i} = P_{v,i-1} \cdot \alpha_i$$ em que:
-   $\alpha_i$ taxa desembarque $i$. $\alpha_i \in [0,1]$ e $\alpha_i \in \mathbb{R}$

Sobra e a bordo ([\[eq:sobra\]](#eq:sobra){reference-type="ref+label" reference="eq:sobra"}, [\[eq:a_bordo\]](#eq:a_bordo){reference-type="ref+label" reference="eq:a_bordo"}):
$$\label{eq:sobra}
    S_{v,i} = \max(0, L_{v,i} - C_{x_v})$$ $$\label{eq:a_bordo}
    P_{v,i} = \min(L_{v,i}, C_{x_v})$$
Multiplicador aglomeração linear densidade ([\[eq:w_peso\]](#eq:w_peso){reference-type="ref+label" reference="eq:w_peso"}):
$$\label{eq:w_peso}
    W_{v,i} = 1.0 + 0.25 \cdot \rho_{v,i}$$
Densidade em pé ([\[eq:densidade\]](#eq:densidade){reference-type="ref+label" reference="eq:densidade"}):
$$\label{eq:densidade}
    \rho_{v,i} = \frac{\max(0, P_{v,i} - A_{x_v})}{U_{x_v}}$$ em que:
-   $\rho_{v,i}$ densidade em pé ($\text{pass}/m^2$);
-   $U_{x_v}$ área útil $x_v$.

Restrições lógicas ([\[eq:restricoes\]](#eq:restricoes){reference-type="ref+label" reference="eq:restricoes"}):
$$\label{eq:restricoes}
\begin{cases}
    P_{v,0} = 0           & \text{O veículo está vazio antes do ponto inicial (quando $i=1$)} \\
    S_{v,0} = 0           & \text{Não há sobra acumulada antes do ponto inicial} \\
    D_{v,1} = 0           & \text{Não ocorrem desembarques no primeiro ponto} \\
    E_{v,k} = 0           & \text{Não ocorrem novos embarques no último ponto} \\
    D_{v,k} = P_{v,k-1}   & \text{Esvaziamento obrigatório no último ponto} \\
    T_{v,k} = 0         & \text{Como não há uma viagem $k+1$, $T_{v,k}$ recebe valor 0}
\end{cases}$$

## Implementação

Python, *pandas*, *pymoo* [@pymoo] (NSGA-II).

Problema sequencial, classe `ElementwiseProblem`. Classes: `Sampling` (população), `Crossover` (cruzamento), `Mutation` (mutação), `ElementwiseDuplicateElimination` (duplicatas).
Cruzamento dois pontos, mutação aleatória.

<figure id="fig:mutacaoAdaptada">
<p><img src="Imagens/mutacaoAdaptada.png" style="width:75.0%"
alt="image" /> <span id="fig:mutacaoAdaptada"
data-label="fig:mutacaoAdaptada"></span></p>
<figcaption>Exemplo de mutação adaptada para o problema</figcaption>
</figure>

Indivíduo vetor inteiros \[0,3\].
Arquitetura dados pré-processada (vetores custo). Consultas rápidas, menos processamento.

## Dados

Dados reais Belo Horizonte (MG). Fontes:
1. Pesquisas embarque/desembarque[^9];
2. Estimativas embarque[^10];
3. Dados geoespaciais (extensão, paradas)[^11];
4. Frota (área útil, assentos)[^12];
5. Tempos viagem[^13] do Portal Dados Abertos PBH[^14].
Custos baseados Relatório 2022[^15] e IT 005/2025[^16].

Falta dados desembarque. Metodologia: distribui estimativas proporcionais *headway*, usa taxa desembarque pesquisas até 2018.

Tabela [\[tab:caracteristicas_frota\]](#tab:caracteristicas_frota){reference-type="ref" reference="tab:caracteristicas_frota"} 4 padrões ABNT [@abnt15570]: Miniônibus, Convencional, Padron, Articulado. Moda assentos, média área útil. Densidade legal 4 pass/m² (Mini) e 5 pass/m² (demais).

Selecionadas três linhas perfis diferentes ([\[quad:linhas\]](#quad:linhas){reference-type="ref+label" reference="quad:linhas"}):

::: quadro
  **Linha**   **Perfil**      **Extensão**          **Tempo médio**          **Paradas**   **Demanda diária média**
  ----------- -------------- -------------- ------------------------------- ------------- --------------------------
  815         Alimentadora      19,5 km      $\sim$`<!-- -->`{=html}56 min       60                 2.721
  5503A       Radial            26,3 km      $\sim$`<!-- -->`{=html}71 min       60                 3.640
  64          Circular          39,2 km      $\sim$`<!-- -->`{=html}85 min       75                 5.051
:::

- **815** Alimentadora: curta (19,5 km), rápida, muitas paradas (60).
- **5503A** Radial: bairro-centro (26,3 km).
- **64** Circular/troncal: longa (39,2 km), demorada (85 min), alta demanda (5.051).

<figure id="fig:mapa_linhas">
<p><img src="mapa_linhas.png" style="width:75.0%" alt="image" /> <span
id="fig:mapa_linhas" data-label="fig:mapa_linhas"></span></p>
<figcaption>Mapa com as 3 linhas selecionadas</figcaption>
</figure>

Tempo distribuído proporcional distância pontos[^18].

Custos operacionais (IT 005/2025). Diesel R$ 4,614/litro. Coeficientes maiores com ar-condicionado (+33,83%).
[\[tab:consumo_combustivel\]](#tab:consumo_combustivel){reference-type="ref+label" reference="tab:consumo_combustivel"} mostra Articulado consome 2,5 vezes mais que Miniônibus.
[\[tab:custos_variaveis\]](#tab:custos_variaveis){reference-type="ref+label" reference="tab:custos_variaveis"} mostra CV km Articulado (R$ 5,92) 148% maior que Miniônibus (R$ 2,39).

# Resultados

Resultados parciais focados modelagem, mapeamento, inferência dados.
Cronograma ([4.1](#fig:cronograma){reference-type="ref+label" reference="fig:cronograma"}):

<figure id="fig:cronograma">
<p><img src="Imagens/cronograma.png" style="width:100.0%" alt="image" />
<span id="fig:cronograma" data-label="fig:cronograma"></span></p>
<figcaption>Cronograma planejado para o projeto</figcaption>
</figure>

-   Etapa 1: Levantamento bibliográfico;
-   Etapa 2: Levantamento das estratégias de otimização;
-   Etapa 3: Escrita do texto;
-   Etapa 4: Implementação dos modelos de otimização;
-   Etapa 5: Validação dos modelos;
-   Etapa 6: Entrega da prévia do TCC;
-   Etapa 7: Execução dos modelos sobre o conjunto de dados reais;
-   Etapa 8: Análise comparativa dos resultados;
-   Etapa 9: Apresentação final;
-   Etapa 10: Entrega da correção do TCC

[^1]: Abreviar termos padrão inglês. TNDFSP.
[^2]: Área útil pé. Desconsidera cadeirantes, motorista, assentos, escadas, portas [@abnt15570]
[^3]: Menor ranking, melhor solução.
[^4]: Maior "isolamento", mais importante.
[^5]: Igual AG convencional.
[^6]: Sequência viagens linha. [3.4](#dados){reference-type="ref+label" reference="dados"}
[^7]: Tipos veículos [3.4](#dados){reference-type="ref+label" reference="dados"}
[^8]: Capacidade = Assentos + pé limite.
[^9]: <https://dados.pbh.gov.br/dataset/dados-das-pesquisas-de-embarque-e-desembarque-de-passageiros-do-transporte-coletivo>
[^10]: <https://dados.pbh.gov.br/dataset/estimativa-de-embarque-nos-pontos-de-parada>
[^11]: <https://dados.pbh.gov.br/dataset/itinerario-transporte-coletivo>
[^12]: <https://dados.pbh.gov.br/dataset/cadastro-de-frota-do-sistema-convencional>
[^13]: <https://dados.pbh.gov.br/dataset/mapa-de-controle-operacional-mco-consolidado-a-partir-de-abril-de-2022>
[^14]: <https://dados.pbh.gov.br/>
[^15]: <https://prefeitura.pbh.gov.br/sumob/custos-2022-stpcco>
[^16]: <https://prefeitura.pbh.gov.br/sumob/maisonibus>
[^17]: <https://dados.pbh.gov.br/dataset/cadastro-de-frota-do-sistema-convencional>
[^18]: <https://dados.pbh.gov.br/dataset/itinerario-transporte-coletivo>
[^19]: SUMOB aplica metodologia ar-condicionado apenas convencional, padron, articulado.
