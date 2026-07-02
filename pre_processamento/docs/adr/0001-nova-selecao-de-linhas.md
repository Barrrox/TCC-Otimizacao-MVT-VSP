# ADR 0001: Redefinição dos Critérios de Escolha e Poda de Linhas

## Status
Aceito

## Contexto
Durante o desenvolvimento do pré-processamento de dados para a aplicação do NSGA-II, constatou-se que as três linhas previamente selecionadas e caracterizadas no TCC (815, 5503A, 64) podem apresentar inconsistências ou ausência de dados cruciais nas diferentes bases abertas da PBH (Sobe/Desce, Estimativas, Itinerários, MCO). A aplicação do modelo multiobjetivo demanda um conjunto de informações com alto grau de integridade para que os cálculos de desconforto (f2) e custo (f1) sejam coerentes e não provoquem falhas de execução.

## Decisão
Foi definido o desenvolvimento de uma "Mega Planilha" analisadora, visando alterar/substituir as linhas anteriormente escolhidas baseando-se em métricas computacionais restritas de qualidade de dados.
1. **Regras de Poda:** A linha será sumariamente descartada caso não esteja presente e relacionável nas quatro fontes brutas necessárias (Sobe/Desce, Estimativas, Itinerários, MCO) ou caso não possua operação registrada nos três dias típicos (Útil, Sábado, Domingo).
2. **Regras de Qualidade (Fitness):** As linhas sobreviventes foram ranqueadas pelas seguintes métricas de viabilidade: Taxa de Correspondência de Pontos (Sobe/Desce vs. Estimativas), Taxa de Completude do MCO (percentual de viagens sem falhas e com usuários), Fator de Pico (para garantir variação de demanda entre horário de vale e pico) e Ano Mais Recente da Pesquisa. (Nota: O "Desbalanço de Sentido" foi removido da métrica oficial, visto que movimentos pendulares na rotina urbana tornam fluxos assimétricos naturais e devem ser incorporados como realidade do modelo).

## Consequências
- A monografia sofrerá atualização no capítulo "3.4 Dados", onde as linhas originais (815, 5503A e 64) foram substituídas por quatro novas rotas com perfis operacionais diversificados, selecionadas através do script:
  - **4802A_05** (Diametral)
  - **638_01** (Alimentadora)
  - **3030_01** (Radial)
  - **8350_02** (Troncal)
- Maior garantia matemática para a execução do simulador do TCC, uma vez que o algoritmo processará dados validados nas quatro bases.
