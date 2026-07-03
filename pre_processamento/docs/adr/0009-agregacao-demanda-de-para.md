# 0009 - Agregação de Demanda via Dicionário De/Para

## Contexto
Após as decisões de unificar pontos com erro de cadastro ou geometria (ADRs 0007 e 0008) no script de cálculo de distância, os nós "duplicados" foram removidos da topologia do grafo. No entanto, o arquivo original da SUMOB continha passageiros que embarcaram ou desembarcaram especificamente nesses nós excluídos. O descarte direto dos nós causaria perda irrecuperável de volume de passageiros, corrompendo as taxas de desembarque do modelo NSGA-II.

## Decisão
Foi implementado um **Mapeamento de Transição (De/Para)**.
1. O script `distancia_entre_pontos.py` rastreia todos os nós aglutinados (Caso 1 e 2) e gera um dicionário mapeando o `PED_Original` (removido) para o `PED_Final` (sobrevivente físico).
2. O arquivo de mapa é exportado em disco (ex: `mapa_peds_4802A_05.csv`).
3. O script `taxas_desembarque.py` foi alterado para carregar obrigatoriamente esse mapa. Antes de qualquer agrupamento ou filtro, ele faz uma substituição (`.replace`) da sequência original do PED pela sequência final. Como o script já possuía uma lógica de agregação com `.sum()`, os passageiros de pontos adjacentes colididos são automaticamente somados no novo nó raiz.

## Consequências
- **Positivas:** Lei de conservação de massa respeitada (nenhum passageiro é perdido). Topologia permanece enxuta e matematicamente válida (distâncias `> 0`).
- **Negativas:** Gera acoplamento/dependência de execução entre scripts. O script `taxas_desembarque.py` agora requer que `distancia_entre_pontos.py` seja executado primeiro para prover os mapas. (Adere à arquitetura de DAG prevista no pipeline).
