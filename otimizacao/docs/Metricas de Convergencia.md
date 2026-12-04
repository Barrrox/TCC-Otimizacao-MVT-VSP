# Métricas de avaliação de convergência pymoo

A pymoo se fundamenta no artigo **A Running Performance Metric and Termination Criterion for Evaluating Evolutionary Multi- and Many-objective Optimization Algorithms** para suas métricas de avaliação. Essas métricas aparecem nos prints do verbose ao executar a função de minimização do pymoo como abaixo:

```terminal
==========================================================
n_gen  |  n_eval  | n_nds  |      eps      |   indicator  
==========================================================
...
    25 |     2400 |     27 |  0.0139465632 |             f
    26 |     2600 |     29 |  0.0463201093 |         ideal
    27 |     2700 |     27 |  0.0138069469 |             f
    28 |     2800 |     21 |  0.0485698711 |         nadir
    29 |     2900 |     23 |  0.0510493305 |         nadir
...
``` 

Legenda:

| Coluna | Descrição |
| :--- | :--- |
| **n_gen** | Número de gerações até o momento |
| **n_eval** | Número de vezes que chamou a função de avaliação |
| **n_nds** | Número de soluções não dominadas na fronte de Pareto |
| **eps** | Maior variação entre os 3 indicadores (nadir, ideal, f) comparando com a geração anterior |
| **indicator** | Indicador que mais sofreu variação (eps) |


Indo mais a fundo na coluna `indicator`, o algoritmo analisa três pontos (métricas) diferentes da Fronteira de Pareto a cada geração para verificar a convergência:

* **ideal**: É a métrica que avalia a variação dos melhores valores possíveis para cada objetivo alcançados pela geração (não necessariamente em uma única solução). Ele oscila bastante nas fases iniciais da otimização, quando o algoritmo está explorando os limites extremos do problema (Fase de Convergência).
* **nadir**: É a métrica que avalia a variação dos piores valores da atual fronteira não-dominada. Assim como o *ideal*, ele indica a estabilidade das "bordas" da Fronteira de Pareto.
* **f**: É a métrica de soluções intermediárias (Fitness). Representa o conjunto como um todo e o preenchimento da curva. Quando o `indicator` é **f**, significa que as bordas (*ideal* e *nadir*) mudaram pouco, e o foco da otimização passou a ser encontrar soluções melhores e mais diversas entre os dois extremos (Fase de Diversidade).

Abaixo a representação visual:
<p align="center">
  <img src="assets/pontosIndicadores.png" alt="Representação visual dos indicadores de convergência "width="400" />
</p>

Abaixo, a comparação entre 2 gerações consecutivas. As flechas pretas representam o movimento:

<p align="center">
  <img src="assets/comparacaoIndicadores.png" width="400" alt="Comparação entre os indicadores de convergência entre 2 gerações consecutivas" />
</p>