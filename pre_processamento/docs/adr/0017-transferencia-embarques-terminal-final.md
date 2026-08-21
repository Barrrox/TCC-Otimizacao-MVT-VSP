# ADR 0017: Transferência de Embarques do Terminal Final para Origem

**Data:** 2026-08-20
**Status:** Aceito

## 1. Contexto

Durante a validação do perfil de carga gerado pelo script de distribuição (`distribuicao_embarques.py`), observou-se um "repique" irreal de lotação nos últimos Pontos de Embarque e Desembarque (PEDs) de diversas rotas, em especial na linha 638_01. Em uma análise aprofundada, constatou-se que o último PED da linha (PED 34) acumulava um volume massivo de embarques registrados nas estimativas da Prefeitura. 

Pela física do Trip Chaining com viagens individuais (ADR 0004 e ADR 0014), a lotação atual de uma viagem (`carga_atual`) deve começar em 0 e terminar em 0 no terminal final. Passageiros não embarcam na exata conclusão de um ciclo de viagem para realizar aquele mesmo trajeto; eles embarcam fisicamente no terminal para iniciar o **próximo** ciclo (a próxima viagem).

Entretanto, as catracas validam a entrada muitas vezes enquanto o veículo ainda não registrou a virada sistêmica da rota, ou devido a cadastros duplicados do terminal nas bases. Processar cegamente a demanda registrando esses embarques no último PED causava um pico de lotação ("passageiros fantasmas") instantes antes do ônibus esvaziar, distorcendo o conforto simulado no NSGA-II.

## 2. Decisão

Para corrigir a alocação temporal e espacial da demanda:
- Todos os embarques estimados originalmente alocados no **último PED** de uma rota foram programaticamente movidos para o **primeiro PED** da mesma rota.
- Essa transformação foi injetada diretamente na etapa de consolidação (`extrair_estimativas.py`), imediatamente após a aplicação da correção topológica (De/Para), antes da agregação final.

## 3. Consequências

**Positivas:**
- Eliminação total dos repiques e picos falsos de carga nos finais de trajeto.
- A conservação de passageiros do dia é estritamente mantida (nenhum embarque é deletado).
- Para linhas circulares (ex: 638, 3030), a modelagem reflete com precisão a realidade: a demanda integral do terminal (início e fim físicos coincidentes) é unificada e aplicada com o veículo vazio (`carga = 0`), simulando corretamente a fila no ponto inicial.

**Negativas:**
- Para linhas estritamente lineares (Estação a Estação, ex: 8350), embarques marginais que ocorrem na Estação de Chegada são mapeados para a Estação de Saída. Contudo, como o volume é muito pequeno em relação ao total da linha e a simulação ocorre viagem-a-viagem isoladamente, optou-se por priorizar a ausência de distorção de lotação de fim de rota sobre a precisão geográfica estrita dessa minoria.
