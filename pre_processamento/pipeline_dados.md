# Visão Geral do Pré-Processamento de Dados (Pipeline)

Este diagrama demonstra como os dados brutos fluem pelo sistema e são transformados. A saída final para o NSGA-II não é em planilhas, mas sim em estruturas de dados rápidas (arquivos serializados `.pkl`, `.json` ou binários `.npy`) que serão carregadas em matrizes/dicionários na memória (tempo $O(1)$) antes da execução do algoritmo.

```mermaid
flowchart TD
    %% Estilo
    classDef raw fill:#f9d0c4,stroke:#333,stroke-width:2px,color:#000;
    classDef intermed fill:#fcf4cd,stroke:#333,stroke-width:2px,color:#000;
    classDef final fill:#d4f0f0,stroke:#333,stroke-width:2px,color:#000;
    classDef process fill:#e1d5e7,stroke:#333,stroke-width:2px,color:#000;
    classDef doc fill:#fff2cc,stroke:#d6b656,stroke-width:2px,stroke-dasharray: 5 5,color:#000;

    %% Fontes RAW (Apenas Leitura)
    subgraph RAW ["data/01_raw/ (Fontes)"]
        A1[Pesquisas Históricas S/D]:::raw
        A2[Estimativas de Embarque]:::raw
        A3[Itinerários e Paradas]:::raw
        A4[Tempos de Viagem MCO]:::raw
        A5[Cadastro de Frota]:::raw
    end
    
    %% Documentos externos
    subgraph DOCS ["Documentos Oficiais (Transcrições)"]
        D1[IT 005/2025]:::doc
        D2[Relatório de Custos 2022]:::doc
        D3[Manual ANTP 2017]:::doc
    end

    %% Processamento (src/)
    subgraph PROCESS ["Regras de Negócio (src/...)"]
        P1(Extração: Taxa Média Desembarque):::process
        P2(Distribuição: Embarque Proporcional ao Headway):::process
        P3(Distribuição: Tempo Ponto a Ponto via Distância):::process
        P4(Agrupamento: Moda/Média Físicas da Frota):::process
        P5(Cálculos: Custos CVkm e Consumo Diesel):::process
        P6(Inferência: Lotação a Bordo):::process
    end

    %% Intermed
    subgraph INTERMED ["data/02_intermed/"]
        I1[(Arquivos Temporários Limpos)]:::intermed
        I2[(Distâncias Entre Pontos)]:::intermed
    end

    %% Final / Output em Memória O(1)
    subgraph PROCESSED ["Saída Final NSGA-II (data/03_processed/ -> Python RAM)"]
        F1[("Matrizes/Numpy Arrays<br/>Demanda Ponto a Ponto")]:::final
        F2[("Dicionários Hash/Arrays<br/>Tempos por Trecho")]:::final
        F3[("Matrizes/Numpy Arrays<br/>Lotação a Bordo")]:::final
    end
    
    %% Código estático
    subgraph PARAM ["Configurações Globais"]
        C1["src/PARAMETROS.py<br/>(Constantes)"]:::final
    end

    %% Fluxos Top-Down Estritos
    A1 --> P1 --> I1
    
    A3 --> P3
    A4 --> P3
    P3 --> I2
    P3 --> F2
    
    A2 --> P2
    P2 -. "Lê" .-> I1
    P2 --> F1
    
    P6 -. "Lê" .-> I2
    P6 -. "Lê" .-> F1
    P6 --> F3
    
    A5 --> P4
    D1 --> P5
    D2 --> P5
    D3 --> P5
    P4 --> C1
    P5 --> C1

    %% Forçar cascata visual entre componentes desconectados
    I1 ~~~ F1
    I1 ~~~ C1
```

### Estrutura Final (Performance Otimizada)

A otimização no NSGA-II exige velocidade (milhares de avaliações de indivíduos). Ler planilhas durante a execução inviabiliza o processo. Portanto:

1.  **Parâmetros Estáticos (`src/PARAMETROS.py`)**: Veículos e custos em memória (já instanciados).
2.  **Pré-Carregamento (`data/03_processed/`)**: O pré-processamento exportará **Pickle (`.pkl`)**, **JSON** ou binários do Numpy (`.npy`).
3.  **Memória RAM (Tempo de Execução)**: No script de otimização, esses arquivos são carregados de uma vez no setup da classe do *pymoo*. A avaliação acessa índices de vetores e chaves de dicionário. Tempo de acesso: $O(1)$.

### Árvore de Dependências de Dados

- Matrizes/Numpy Arrays Demanda Ponto a Ponto (Saída Final):
  - Estimativas de Embarque (data/01_raw/)
  - Arquivos Temporários Limpos / Taxas Desembarque (data/02_intermed/)
    - Pesquisas Históricas S/D (data/01_raw/)

- Dicionários Hash/Arrays Tempos por Trecho (Saída Final):
  - Tempos de Viagem MCO (data/01_raw/)
  - Distâncias Entre Pontos (data/02_intermed/)
    - Itinerários e Paradas (data/01_raw/)

- Matrizes/Numpy Arrays Lotação a Bordo (Saída Final):
  - Matrizes/Numpy Arrays Demanda Ponto a Ponto (Saída Final)
  - Distâncias Entre Pontos (data/02_intermed/)
    - Itinerários e Paradas (data/01_raw/)

- Constantes Globais (src/PARAMETROS.py):
  - Agrupamento: Moda/Média Físicas da Frota
    - Cadastro de Frota (data/01_raw/)
  - Cálculos: Custos CVkm e Consumo Diesel
    - IT 005/2025 (Documentos Oficiais)
    - Relatório de Custos 2022 (Documentos Oficiais)
    - Manual ANTP 2017 (Documentos Oficiais)
