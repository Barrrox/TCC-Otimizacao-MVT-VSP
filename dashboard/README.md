# Dashboard NSGA-II — MVT-VSP

Dashboard interativo desenvolvido com Streamlit e Plotly para a fase de Validação Visual (Face Validity) do modelo NSGA-II biobjetivo (Custo Operacional × Desconforto).

## Funcionalidades

- **Navegador da Frente de Pareto**: Visualização do trade-off entre Custo e Desconforto das soluções geradas pelo algoritmo e comparação com a operação real (Baseline SUMOB).
- **Timeline (Gantt) do Dia**: Comparação temporal da alocação de frota do NSGA-II contra o baseline, com alertas visuais para viagens com sobra de passageiros.
- **Painel de Detalhes da Viagem (Visão Micro)**:
  - KPIs operacionais (Custo, Lotação Máxima, Sobras, Aproveitamento).
  - Gráfico combinado (Combo Chart) mostrando a lotação ponto a ponto vs. capacidade do veículo.
  - Gráfico de cascata (Waterfall Chart) com o fluxo de embarques, desembarques e passageiros deixados para trás.

## Arquitetura

- `app.py`: Arquivo principal da aplicação Streamlit. Responsável pela interface de usuário, carregamento de dados brutos das execuções (`raw_data.csv`) e renderização dos gráficos interativos.
- `trace_engine.py`: Motor determinístico de *trace*. Replica a lógica de avaliação (`_evaluate`) passo a passo para reconstruir o estado do veículo em cada ponto de parada a partir do cromossomo otimizado.

## Como Executar

Certifique-se de que o ambiente virtual do projeto está ativo e as dependências (`streamlit`, `plotly`, `pandas`) estão instaladas.

No terminal, a partir da pasta raiz `Implementacao/`, execute:

```bash
streamlit run dashboard/app.py
```
