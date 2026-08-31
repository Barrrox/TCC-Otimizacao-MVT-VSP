# ADR 0022: Módulo Offline de Poda e Análise (A "Mega Planilha")

## Status
Aceito

## Contexto
O algoritmo de otimização NSGA-II requer dados extremamente densos e íntegros das linhas escolhidas para não gerar avaliações irreais. Muitas linhas de ônibus apresentam lacunas (ex: rotas sem operação em finais de semana, buracos de dados na pesquisa Sobe/Desce, problemas no MCO).
Como relatado no **ADR 0001**, era necessário trocar as linhas de teste do TCC. Para isso, foi escrito um script analítico (`analise_completa_linhas.py`).
Esse script agiu como um "Pré-filtro" estrutural, iterando sobre todas as linhas da cidade nas 4 bases brutas e gerando uma pontuação (*Fitness*) de qualidade de dados.

## Decisão
O script `analise_completa_linhas.py` e o artefato resultante (`megadados_linhas.csv`) não fazem parte da esteira contínua de execução diária (o DAG do *pipeline* de dados). 
Eles formam um **Módulo Offline (Etapa 0)** de uso acadêmico/arquitetural.
- Sua única função documentada é avaliar a sanidade primária dos dados abertos e justificar, de maneira estatística, a escolha das 4 linhas definitivas do TCC (`4802A_05`, `638_01`, `3030_01`, `8350_02`).
- Após essa escolha matemática ser cravada em `PARAMETROS.py` (`LINHAS_ALVO`), o script de análise é "desligado" do fluxo da otimização.

## Consequências
- **Positivas:** Reduz a complexidade de tempo de execução do pipeline principal (não precisa processar centenas de linhas inúteis). Mantém o foco estrito nas linhas comprovadamente maduras para simulação.
- **Negativas:** Se no futuro a PBH atualizar os dados brutos e desejarmos encontrar novas linhas aptas, o pesquisador precisará rodar essa etapa zero manualmente de fora do script mestre.
