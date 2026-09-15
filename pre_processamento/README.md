# Pré-Processamento de Dados (NSGA-II)

Este diretório contém o pipeline de engenharia de dados responsável por extrair os dados brutos da Superintendência de Mobilidade do Município de Belo Horizonte (SUMOB / PBH), limpar, cruzar as informações topológicas e gerar as tabelas consolidadas viagem-a-viagem para alimentar a simulação do algoritmo NSGA-II.

A modelagem de transporte assume o conceito de **Viagens Cíclicas Indivisíveis** (Trip Chaining isolado — ADR 0014) com ordenação espacial estrita por Map Matching (ADR 0006).

Para detalhes visuais do fluxo e da arquitetura do pipeline, consulte o diagrama em [docs/pipeline_dados.md](docs/pipeline_dados.md).

## Estrutura do Repositório

- **`data/`**: Diretório exclusivo para dados (planilhas). NUNCA insira código aqui.
  - **`01_raw/`**: Dados originais intocados baixados dos Dados Abertos (MCO, Sobe/Desce, Itinerários, Estimativas). Apenas leitura.
  - **`02_intermed/`**: Arquivos temporários gerados pelas etapas de limpeza, recortes por linha e junções topológicas (como o grafo de distâncias e as taxas parciais).
  - **`03_processed/`**: Saída final do pipeline. Contém o arquivo serializado `estrutura_nsga2.pkl` (agregando embarques, topologia, taxas, custos e capacidades de frota) e o `cromossomo_base.json` (baseline empírico inferido), ambos prontos para ingestão no Simulador Genético NSGA-II.

- **`src/`**: Diretório exclusivo para código fonte Python.
  - **`PARAMETROS.py`**: Definição das constantes globais, caminhos de sistema, parâmetros de frota e custos, e lista de sublinhas ativas (`LINHAS_ALVO`).
  - **Scripts de Processamento**: (ex: `gerar_parametros_frota.py`, `gerar_cromossomo_base.py`, `analise_completa_linhas.py`, `taxas_desembarque.py`, `distancia_entre_pontos.py`, `calcular_headways.py`, `calcular_cvkm.py`) — Projetados em padrão DAG modular (ordem lógica de execução explícita nos docstrings).
  - **`calcular_cvkm.py`**: Calcula o Custo Variável por km (CV_km) para cada tipo de veículo (`MINIÔNIBUS`, `CONVENCIONAL`, `BRT PADRON`, `BRT ARTICULADO`) decomposto em CMB, CLB, CAR, CRD, CPA_km e CAB. Lê exclusivamente de `PARAMETROS.py`. Saída: `data/02_intermed/geral/cvkm_por_tipo.json`.
  - **`plots/`**: Scripts dedicados a extrair perfis e gráficos analíticos sobre os dados pós-processamento (ex: `plot_taxa_desembarque.py`, `informacao_por_tipo.py`).
  - **`old/`**: Arquivos antigos ou rotinas de exploração prévia.

- **`docs/`**: Documentação de apoio.
  - **`adr/`**: Registro estrito de decisões de arquitetura e metodologias físicas (Architecture Decision Records) - **Leitura Obrigatória** para manutenção.
  - **`matheusbarros.md`**: Referência teórica e matemática sobre as restrições de otimização (MVT-VSP).
  - **`pipeline_dados.md`**: Mapeamento do fluxo de tratamento de dados bruto em formato DAG (Mermaid).
  - **`dicionario_mega_planilha.md`**: Dicionário de dados da consolidação.
