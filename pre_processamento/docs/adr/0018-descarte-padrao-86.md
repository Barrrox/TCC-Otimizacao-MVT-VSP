# ADR: Descarte da Categoria "86" (BRT Misto) da Frota

## Contexto
Durante o levantamento de parâmetros físicos (área útil, assentos e capacidade) para os tipos de ônibus da modelagem matemática, identificou-se na planilha de Cadastro de Frota da SUMOB a presença de um `PADRAO_VEICULO` com o código `"86"`. 
A análise demonstrou que essa categoria engloba cerca de 171 veículos de modelo "BRT Misto" (chassis MERCEDES BENZ OF 1726 e VOLKSWAGEN 17.260 S), que possuem configuração especial de portas, diferindo dos padrões clássicos.

A modelagem proposta no projeto e os padrões da ABNT considerados no texto contemplam apenas 4 categorias principais: Miniônibus, Convencional, Padron e Articulado.

## Decisão
Decidiu-se **descartar (ignorar)** todos os veículos rotulados como padrão `"86"` na etapa de consolidação de constantes (média de área útil e moda de assentos). 

## Consequências
- A limpeza de dados removerá as linhas cujo padrão é "86", focando exclusivamente nas 4 classes almejadas.
- O modelo NSGA-II não terá a variável de decisão alocando ônibus do tipo "BRT Misto".
- O processo de extração de parâmetros no script de pré-processamento ganha maior fidelidade e fica alinhado às premissas já documentadas na monografia.
