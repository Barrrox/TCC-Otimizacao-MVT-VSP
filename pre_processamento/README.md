# Pré-Processamento de Dados (NSGA-II)

Este diretório contém o pipeline de engenharia de dados responsável por extrair os dados brutos da Superintendência de Mobilidade do Município de Belo Horizonte (SUMOB / PBH), limpar, cruzar as informações e gerar as estruturas finais otimizadas (matrizes, dicionários e vetores) em tempo $O(1)$ para consumo do algoritmo NSGA-II.

Para detalhes do fluxo e da arquitetura do pipeline, consulte o diagrama em [pipeline_dados.md](pipeline_dados.md).

## Estrutura do Repositório

- **`data/`**: Diretório exclusivo para dados (planilhas e arquivos serilizados). NUNCA insira código aqui.
  - **`01_raw/`**: Dados originais intocados e planilhas baixadas dos Dados Abertos. Apenas leitura.
  - **`02_intermed/`**: Arquivos temporários gerados pelas etapas iniciais de limpeza (arquivos genéricos, parciais).
  - **`03_processed/`**: Saída final do pipeline. Arquivos serializados (`.pkl`, `.npy`, `.json`) prontos para carregar em memória RAM durante a execução do NSGA-II.

- **`src/`**: Diretório exclusivo para código fonte.
  - **`PARAMETROS.py`**: Definições de instâncias estáticas, configurações financeiras (preço diesel, inflação, etc) e especificações dos modelos de ônibus (Mini, Convencional, Padron, Articulado).
  - **Scripts de Processamento**: (ex: `01_limpeza_base.py`, `extrair_taxas_desembarque.py`) - Ditados por ordem numérica para execução do fluxo em forma de DAG.
  - **`utils.py`**: (Se existir) Funções e regras DRY compartilhadas entre os scripts.

- **`docs/`**: Documentação de apoio.
  - **`matheusbarros.md`**: Referência teórica e matemática sobre a otimização.
