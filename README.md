# Readme

O diretório atual contém os subdiretórios usados no projeto de TCC

## Estrutura

- `pre_processamento/` : Pré-processamento das planilhas de dados brutos
  - `data/` : Dados brutos, intermediários e output final `.pkl`
  - `docs/` : Documentação do pipeline (DAG) e registros de decisão (ADR)
  - `src/` : Scripts de limpeza, junção e formatação
- `otimizacao/` : Implementação dos experimentos e otimização com NSGA-II
- `validacao/` : Suíte de testes de estresse e auditoria do modelo (pytest)
- `shared/` : Biblioteca compartilhada contendo os modelos (dataclasses) para Type Hinting e comunicação entre o pré-processamento e a otimização
- `mapa/` : Criação do mapa das linhas que está no texto
- `plano_estrutura_entrada_nsga2.md` : Análise e especificação técnica da estrutura de dados de entrada para o NSGA-II
- `.venv/` : Ambiente virtual oficial de desenvolvimento Python 3.11

