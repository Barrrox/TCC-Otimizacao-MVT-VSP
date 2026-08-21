# 0013 - Alinhamento Contínuo de Índices Topológicos (Seq)

**Status:** Obsoleto (Superado em 2026-08-20)

## Contexto Original
O pipeline cruza bases brutas de origens diferentes (Estimativas vs. Pesquisa Sobe/Desce) geradas em anos diferentes. Identificamos buracos de numeração distintos nas planilhas (ex: base A pula do ponto 19 para o 21; base B pula de outra forma ou termina num número menor). Como os mapeamentos geográficos usavam essa numeração crua (`Seq` ou `PED`), passageiros ficavam "presos" no ônibus no fim da linha circular porque o mapeador não encontrava o número do ponto final de uma base na topologia da outra.

## Decisão Original
Abandonar o uso estrito do ID/Numeração literal original das planilhas para mapeamento lógico. Foi implementada uma etapa de Compactação/Alinhamento de Sequência que reordena as paradas num **Índice Topológico Contínuo (1..N)** em tempo de execução antes do De/Para geográfico.

## Motivo da Obsolescência
A reindexação forçada via `cumcount` (que convertia Seq para 1..N) foi **removida** de `extrair_estimativas.py` por causar um conflito crítico com o dicionário De/Para (ADR 0009):

- O mapa De/Para (`mapa_peds_<linha>.csv`) armazena chaves com os **Seq originais** da SUMOB (ex: 52, 53, 81).
- O `cumcount` reescrevia os Seq para 1..N **antes** da aplicação do mapa, fazendo com que nenhuma chave do De/Para fosse encontrada.
- Consequência direta: fusões de PEDs colidentes (ADR 0007/0008) nunca ocorriam, e as taxas de desembarque (que usam Seq original) caíam todas no fallback zero, gerando perfis de carga distorcidos.

A continuidade topológica é agora garantida **implicitamente** pelo `groupby(['Rota', 'Seq']).sum()` seguido de `sort_values('Seq')`, sem necessidade de reindexação destrutiva. A transferência de embarques do terminal final (ADR 0017) complementa a correção para linhas circulares.
