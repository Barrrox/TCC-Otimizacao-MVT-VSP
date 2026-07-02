# Dicionário de Dados: Mega Planilha de Análise das Linhas

Este documento mapeia a origem e o propósito de cada coluna da planilha final usada para avaliar, podar e ranquear as linhas candidatas ao NSGA-II.

## 1. Identificação
- **`Linha`**: Código identificador único (ex: `1502_01`). (Fonte: Chave primária gerada no pré-processamento).

## 2. Critérios de Poda Imediata (Booleanos)
Todas as colunas abaixo devem ser `Verdadeiro` para a linha sobreviver ao corte. Faltou um dado = Poda.
- **`Tem_SobeDesce`**: Indica se a linha possui dados históricos de movimentação. (Fonte: `data/01_raw/EmbarquesDesmbarques/Pesquisa`).
- **`Tem_Estimativa`**: Indica se a linha consta nos relatórios de estimativa proporcional. Necessário para matriz de embarque P2. (Fonte: `data/01_raw/EmbarquesDesmbarques/Estimativas`).
- **`Tem_Itinerario`**: Indica se há cadastro físico de paradas e rota. Necessário para calcular distâncias. (Fonte: `data/01_raw/Itinerario`).
- **`Tem_MCO`**: Indica se há registros na Matriz Consolidada Operacional para extrair tempos de trecho e extensão real. (Fonte: `data/01_raw/MatrizConsolidadaOperacional`).
- **`Tem_3_Dias_Tipicos`**: Indica se a linha possui operação nos 3 tipos de dia (Útil, Sábado, Domingo). (Fonte: Agrupamento em `EmbarquesDesmbarques/Pesquisa`).

## 3. Métricas de Ranqueamento (Fitness de Qualidade de Dados)
Para as linhas que sobreviverem à poda, a nota final (Fitness) medirá a confiabilidade matemática para uso no NSGA-II.
- **`Ano_Mais_Recente`**: Último ano com dados. Bônus para 2018. (Fonte: `EmbarquesDesmbarques/Pesquisa`).
- **`Qtd_Dias_Historico`**: Número absoluto de dias distintos pesquisados na base. Maior densidade = maior precisão na média. (Fonte: SobeDesce).
- **`Taxa_Cobertura_Viagens`**: % de viagens na escala que de fato possuem registros na MCO e no Sobe/Desce. Aproxima-se a consistência temporal da linha. (Cálculo cruzado).
- **`Taxa_Correspondencia_Pontos`**: % de pontos na pesquisa de demanda que batem perfeitamente com os pontos físicos cadastrados. (Cálculo SobeDesce vs `Itinerario`).
- **`Score_Final_Qualidade`**: Soma normalizada das métricas acima, definindo o quão boa é a linha para testes acadêmicos.
