# ADR 0021: Tratamento Topológico Unificado para Linhas Circulares

## Status
Aceito

## Contexto
O algoritmo NSGA-II otimiza o ciclo de transporte como uma Viagem Indivisível (Trip Chaining - ADR 0014). Para linhas lineares (ex: 4802A, 8350), isso significa parear a perna de "Ida" (PC1->PC2) com a perna de "Volta" (PC2->PC1). 
Contudo, o sistema de transporte possui linhas de natureza **Circular** (ex: 638, 3030). Nessas linhas:
- O veículo sai do PC1, percorre os bairros e retorna ao PC1 em um loop contínuo.
- A base de dados topológica e de embarques registra todo o percurso sob um único sentido (`Ida`) ou a rota `Pc1->Pc2` (que engloba a ida e a volta física do ônibus).
- A coluna `Saida_PC2_Min` no arquivo de *headways* apresenta `NaN`, pois não há despacho intermediário no outro extremo da linha.

## Decisão
Foi formalizada matematicamente na estrutura de dados a regra de que **linhas circulares devem ser tratadas topologicamente como uma única viagem de Ida Estendida**.
- Nos scripts topológicos (`tempos_por_ponto`, `distancias_pontos`), extrai-se unicamente a cadeia originada do sentido disponível.
- Na consolidação do *pipeline* (`montar_estrutura_entrada.py`), a ausência de dados em `Saida_PC2_Min` atua como flag estrutural (`rota_tipo = 'circular'`).
- Para essas linhas, o objeto `CicloData` terá sua `tabela_mestre` preenchida exclusivamente com os Pontos de Embarque/Desembarque (PEDs) da Ida, cobrindo o loop de ponta a ponta. 
- O último PED receberá compulsoriamente a taxa de desembarque de $1.0$ (esvaziamento total, garantindo o *reset* de carga, conforme modelagem do problema).

## Consequências
- **Positivas:** O modelo avaliador do NSGA-II processará a viagem circular de forma transparente. A função objetivo iterará sobre a `tabela_mestre` única de forma contínua, sem buscar um "PC2" que não existe.
- **Negativas:** Nenhuma perda matemática. Apenas exige que a função de lotação no NSGA-II não dependa rigidamente de chaves fixas como `"Ida"` e `"Volta"`, mas sim itere sobre a matriz contígua provida no arquivo `.pkl`.
