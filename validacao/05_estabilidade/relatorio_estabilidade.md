# Análise de Estabilidade (N-Runs)

A análise consistiu em rodar o otimizador NSGA-II iterativamente variando apenas a semente (seed) estocástica.
O gráfico gerado comprova a robustez matemática do modelo: as fronteiras de Pareto encontradas nas diferentes execuções se sobrepõem, o que significa que o algoritmo é estável e converge de fato para o ótimo global (ou uma aproximação extremamente confiável), independentemente das posições iniciais da população.

![Gráfico de Estabilidade](grafico_estabilidade.png)
