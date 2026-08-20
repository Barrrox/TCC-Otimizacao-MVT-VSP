# ADR 0015: Foco Exclusivo em Dias Úteis e Suspensão de Finais de Semana

## Status
Aceito

## Contexto
O cruzamento temporal via KNN (ADR 0011) escancarou a esparsidade extrema da base Sobe/Desce aos finais de semana (problema mapeado no ADR 0005). A linha 4802A, por exemplo, apresentou ~95% de viagens "órfãs" (sem vizinhos em raio de 60 minutos) aos domingos. Imputar dados via média diária para 95% da operação invalidaria a precisão da simulação do NSGA-II, base do TCC.

## Decisão
1. **Redução de Escopo:** O TCC focará exclusivamente na otimização de frota em **Dias Úteis**. Sábados e domingos estão suspensos do escopo principal para evitar poluição dos resultados com dados irreais/imputados.
2. **Preservação de Código:** Os scripts de pré-processamento existentes **não serão alterados** para remover a lógica de finais de semana. A arquitetura atual suporta Sábado e Domingo. Essa lógica fica mantida para evitar retrabalho caso os dias voltem ao escopo no futuro (ex: expansão da pesquisa).

## Estado Atual da Implementação (Impacto no Pipeline)
A decisão ocorre exata e imediatamente antes da entrada dos dados no NSGA-II (fase de barreira entre os nós de demanda e o otimizador).

* **Códigos que possuem lógica para os 3 tipos de dia (Mantidos intactos):**
  - `src/filtrar_mco.py`
  - `src/tempos_por_ponto.py`
  - `src/taxas_desembarque.py`
  - `src/extrair_estimativas.py`
  - `src/demanda_viagem_knn.py`
  *(Estes geram pastas `util`, `sabado` e `domingo` em `02_intermed/`)*

* **Códigos futuros (Pós-ADR 0015):**
  - Integração final da demanda, NSGA-II e funções objetivo lerão apenas as saídas referentes a `util`.

## Consequências
- **Positivas:** Destrava o pipeline. Evita viés matemático severo no NSGA-II causado por dados inventados. Foca o esforço no cenário de maior demanda da cidade.
- **Negativas:** Limita a análise do TCC, que não avaliará o desempenho multiobjetivo nos vales extremos de finais de semana.
