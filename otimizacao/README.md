# Otimização (NSGA-II)

Este módulo é o coração do motor de otimização do projeto MVT-VSP (*Multi-Vehicle Type - Vehicle Scheduling Problem*). Ele consome os dados pré-processados e executa o algoritmo genético multiobjetivo **NSGA-II** para encontrar as melhores alocações de frotas, buscando minimizar simultaneamente o Custo Operacional ($f_1$) e o Desconforto dos Passageiros ($f_2$).

## Organização do Diretório

```text
otimizacao/
├── docs/               # Documentação teórica, regras de negócio e métricas
├── entrada/            # Arquivos de entrada (ex: estrutura_nsga2.pkl) gerados pelo pré-processamento
├── out/                # Saída automatizada das execuções do algoritmo (logs, CSVs, gráficos, relatórios)
├── src/                # Código-fonte principal da engine de otimização
│   ├── PARAMETROS.py       # Configurações globais e hiperparâmetros do NSGA (FONTE DA VERDADE)
│   ├── main.py             # Arquivo orquestrador e ponto de entrada da execução
│   ├── problema.py         # Definição matemática do Problema (MVT_VSP) no formato Pymoo
│   ├── mutacao.py          # Operador de mutação customizado (Problemas Inteiros)
│   ├── resultado_manager.py# Gerenciamento de persistência de dados (pastas, CSVs, metadata)
│   ├── visualizacao.py     # Geração de gráficos (Frente de Pareto, Hypervolume, Evolução)
│   ├── relatorio.py        # Geração automática de relatórios Markdown (.md)
│   └── baseline.py         # Cálculo e avaliação do cromossomo "linha de base" (vida real)
├── handoff.md          # Arquivo de estado atual das tasks e contexto da IA
├── ideias.md           # Rascunhos e anotações de ideias do projeto
└── README.md           # Este arquivo
```

## Como Executar

O pipeline de otimização é orquestrado inteiramente pelo `main.py`. 

Para rodar a otimização de todas as linhas ativas (com o `venv` ativado):
```bash
python src/main.py
```

## Estrutura de Saída (Outputs)

O sistema de versionamento de saídas é construído para garantir reprodutibilidade. Para cada vez que o `main.py` é executado, uma nova pasta com o *timestamp* da execução é gerada dentro de `out/` (ex: `out/20260905_183052/`).

Dentro dessa pasta, o sistema salvará:
1. `metadata.json`: O histórico de hiperparâmetros utilizados na *run*.
2. **Pasta para cada Linha**, contendo:
   - `raw_data.csv`: A Fronteira de Pareto bruta com os genes (`X`) e objetivos (`F`) das soluções.
   - `plot_pareto_front.png`: Gráfico de dispersão da Frente de Pareto.
   - `plot_convergence_hv.png`: Gráfico de convergência pelo indicador Hypervolume.
   - `plot_objectives_evol.png`: Gráfico da evolução do Ideal e Nadir.
   - `relatorio.md`: Um relatório Markdown comparativo destacando os 3 representantes da fronteira (Menor Custo, Menor Desconforto e *Knee Point*) frente ao *baseline* da linha real.

## Parâmetros e Hiperparâmetros

O sistema foi arquitetado para evitar *hardcoding*. A alteração de parâmetros do NSGA-II (como Tamanho da População `POP_SIZE` e Número de Gerações `N_GEN`), quais linhas devem ser avaliadas, e os coeficientes de penalidade da operação devem ser feitos **exclusivamente** no arquivo [`src/PARAMETROS.py`](src/PARAMETROS.py). 

O `PARAMETROS.py` é a Fonte da Verdade de configuração para a execução da `main`.