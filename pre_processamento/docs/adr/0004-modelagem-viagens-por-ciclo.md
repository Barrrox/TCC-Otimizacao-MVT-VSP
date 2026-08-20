# ADR 0004: Modelagem Operacional das Viagens por Ciclo Fechado (Encadeamento das viagens)

## Status
Aceito

## Contexto
Na formatação dos dados (Sobe/Desce e MCO) para o algoritmo de otimização (NSGA-II), os registros de viagens aparecem de forma unidirecional, ou seja, divididos pelo sentido da rota (Exemplo: PC1 -> PC2 e PC2 -> PC1). 
Modelar as viagens unidirecionais de forma isolada criaria um erro semântico-físico: permitiria ao algoritmo alocar veículos diferentes para a ida e para a volta, como se os ônibus "desaparecessem" no ponto de controle e "surgissem" aleatoriamente no sentido oposto.

## Decisão
Foi definido que o pré-processamento agrupará os dados em **ciclos operacionais fechados**. 
1. **Unidade Indivisível**: O indivíduo básico (gene) tratado pelo modelo multiobjetivo não será a viagem simples de um sentido, e sim o ciclo completo que o veículo faz (Ex: PC1 -> PC2 -> PC1).
2. **Desbalanço Natural**: Discrepâncias de demanda entre a ida e a volta deixam de ser tratadas como erros estatísticos (anomalias de desbalanço) e passam a ser incorporadas como movimentos pendulares naturais, uma vez que o ônibus vazio na volta representa o custo real de retorno da viagem cheia na ida.
3. **Fusão de Horários**: O script de preparação de demanda cruzará a tabela do MCO para encontrar o par subsequente correspondente, unificando a demanda e o tempo do trecho completo daquele veículo.

## Consequências
- Maior precisão no cálculo do custo do operador (f1), refletindo com fidelidade a alocação do ativo físico (veículo).
- Mitiga o viés analítico que poderia descartar linhas baseadas apenas em desbalanceamento de sentido.
- Adiciona um passo computacional à etapa de pré-processamento: a necessidade de aplicar a lógica de *Encadeamento das viagens* antes da exportação da matriz final.
