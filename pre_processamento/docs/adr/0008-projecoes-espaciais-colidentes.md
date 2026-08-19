# 0008 - Tratamento de Projeções Espaciais Colidentes

## Contexto
Mesmo após a resolução de coordenadas idênticas (ADR 0007), identificamos trechos com distâncias nulas (0.0m) entre pontos fisicamente distantes (ex: linha `8350_02`, com ~400 metros de diferença).
Isso ocorre porque o traçado oficial em linha (`LineString`) fornecido pelo órgão gestor é ocasionalmente menor que o trajeto físico dos ônibus. 
Quando PEDs que estão "atrás" do ponto inicial do traçado são projetados para a linha oficial, o projetor geométrico (`Shapely`) faz com que todos eles escorreguem e colidam no ponto exato de início da geometria (`Distancia_Acumulada = 0.0`). Isso gerava trechos onde a distância acumulada não avançava, resultando em delta = 0.

## Decisão
Foi decidido **agrupar PEDs que colidem na mesma projeção espacial (`Distancia_Acumulada`)**.
1. Após projetar todos os PEDs na linha oficial, qualquer duplicata no valor de distância acumulada será removida da topologia do grafo, mantendo-se apenas o último nó projetado naquele ponto.
2. Assim como no ADR 0007, a demanda desses pontos será agregada ao nó sobrevivente através do arquivo de mapeamento "De/Para".

## Consequências
- **Negativas:** Pode haver pequenos deslocamentos lógicos de onde os passageiros subiram. Na prática, como a colisão geralmente ocorre nos pontos terminais (início/fim), os passageiros são logicamente empurrados para o "portão" mais próximo da rota oficial, o que é plenamente aceitável para o propósito macroscópico da simulação NSGA-II.

## Nota Técnica sobre a Variável "PED"
Como decorrência natural das sucessivas compactações de nós (ADR 0007 e 0008) e do descompasso de planilhas (ADR 0003), os buracos e repetições nas sequências de pontos brutos foram eliminados via software. 
A variável denominada `Sequencia_PED` (ou apenas `Seq`) utilizada internamente pelos scripts de pré-processamento (`extrair_estimativas.py`, `demanda_viagem_knn.py`, gráficos, etc.) **NÃO representa o ID físico** do ponto de ônibus na cidade (ex: Ponto 3034), nem a sequência literal crua da BHTrans com buracos (ex: pular do 19 pro 21). Ela atua estritamente como um **Índice Topológico Contínuo (1..N)** que define a posição relativa, ordenada e ininterrupta da parada ao longo do trajeto matemático final.
