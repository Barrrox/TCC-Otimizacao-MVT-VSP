# ADR 0003: Tratamento de Descompasso Histórico de Itinerários

## Status
Aceito

## Contexto
O algoritmo requer cruzamento de dados de demanda ponto a ponto. Contudo, há uma diferença temporal expressiva entre a pesquisa Sobe/Desce (histórica, até 2018) e os dados de Itinerário e Estimativas atuais (2024+). Essa diferença temporal significa que pontos de parada (PEDs) podem ter sido removidos, renomeados, alterados geograficamente ou adicionados, causando quebras de referência cruzada na avaliação das linhas.

## Decisão
1. **Sem Interpolação:** Não será realizada a interpolação ou aproximação geográfica complexa para tentar recuperar ou mapear pontos extintos/alterados.
2. **Avaliação por Correspondência:** O descompasso será avaliado através da métrica de qualidade `Taxa_Correspondencia_Pontos`. Linhas que sofreram muitas alterações estruturais terão uma taxa de *match* (casamento) baixa entre a base de 2018 e a base de 2024.
3. **Poda Indireta:** As linhas com baixa correspondência não serão consertadas, mas sim naturalmente penalizadas e preteridas durante a escolha das linhas finais para o NSGA-II.

## Consequências
- Simplifica a engenharia de dados do projeto, poupando esforço computacional e horas de desenvolvimento.
- Privilegia linhas de transporte que mantiveram estabilidade em suas rotas e pontos de parada ao longo dos últimos anos.
- Pode reduzir o conjunto de opções viáveis para otimização caso o sistema da cidade como um todo tenha sofrido uma reformulação generalizada.
