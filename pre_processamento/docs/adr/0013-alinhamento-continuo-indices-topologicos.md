# 0013 - Alinhamento Contínuo de Índices Topológicos (Seq)

## Contexto
O pipeline cruza bases brutas de origens diferentes (Estimativas vs. Pesquisa Sobe/Desce) geradas em anos diferentes. Identificamos buracos de numeração distintos nas planilhas (ex: base A pula do ponto 19 para o 21; base B pula de outra forma ou termina num número menor). Como os mapeamentos geográficos usavam essa numeração crua (`Seq` ou `PED`), passageiros ficavam "presos" no ônibus no fim da linha circular porque o mapeador não encontrava o número do ponto final de uma base na topologia da outra.

## Decisão
Abandonar o uso estrito do ID/Numeração literal original das planilhas para mapeamento lógico. Foi implementada uma etapa de Compactação/Alinhamento de Sequência que reordena as paradas num **Índice Topológico Contínuo (1..N)** em tempo de execução antes do De/Para geográfico.

## Consequências
- **Positivas:** Universaliza as referências espaciais do trajeto. Buracos na base original (ex: exclusão de um ponto na via em anos passados) não quebram o esvaziamento matemático da linha nem deslocam a lógica de Encadeamento das viagens.
- **Negativas:** Exige conhecimento prévio do desenvolvedor de que a coluna `Sequencia_PED` nos arquivos intermediários (`.csv`) não corresponde ao identificador físico real de banco de dados da prefeitura.
