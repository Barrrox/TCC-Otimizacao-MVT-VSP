# ADR 0019: Janela Deslizante (Rolling Window) para Taxas Históricas de Desembarque

**Data:** 25 de Agosto de 2026
**Status:** Aceito

## 1. Contexto

O pipeline de dados do TCC cruza as viagens operacionais despachadas no MCO de 2025 com dados amostrais de Sobe/Desce (pesquisa da SUMOB de 2018).

Anteriormente, o agrupamento das taxas de desembarque no script `taxas_desembarque.py` era feito pela string exata do minuto da pesquisa (ex: `07:59`), o que inviabilizava o cruzamento dinâmico pelo simulador NSGA-II com os horários de despacho do MCO (ex: `07:41`).

Reduzir a granularidade para agrupamento por "hora cheia" resolveria o problema, mas mascararia variações importantes na curva de demanda (um ônibus que sai 07:05 tem perfil distinto do que sai 07:55). Por outro lado, fatiar os dados em janelas estritas de 10 ou 15 minutos resultaria em severa esparsidade de dados (Data Sparsity), criando pontos cegos com `Taxa = 0` (falsos negativos).

Adicionalmente, tentou-se sugerir a aplicação da taxa com base no horário em que o veículo passa no ponto intermediário (tempo de viagem cumulativo), contudo percebeu-se que isso rompe com a matriz Origem-Destino histórica da coorte (ver seção de Consequências).

## 2. Decisão

Implementar uma **Janela Deslizante (Rolling Window)** no cálculo das taxas históricas de desembarque.
O algoritmo varre o dia saltando em blocos regulares de minutos definidos por parâmetros em `PARAMETROS.py` e, para cada chave gerada, agrupa um raio de observações maior ao redor da chave central.

As constantes padrão definidas foram:
- `TAXA_PASSO_MINUTOS = 10`: As chaves alvo entregues ao NSGA-II geram blocos a cada 10 min (ex: `07:00`, `07:10`, `07:20`).
- `TAXA_JANELA_MINUTOS = 60`: O agrupamento estatístico para a chave alvo considera ±30 minutos (ex: a chave das `07:30` consolida amostras de `07:00` até `08:00`).

## 3. Consequências

- **Compatibilidade no Simulador (NSGA-II):** As chaves padronizadas (a cada 10 min) permitem que o algoritmo de simulação apenas aplique um truncamento no horário de saída original do MCO (ex: viagem às `07:14` consome a chave das `07:10` nativamente).
- **Tratamento da Esparsidade:** Garante a robustez da divisão, assegurando que toda taxa seja suportada por uma amostragem maciça (1 hora), sem perder a resolução temporal fina da matriz de transição.
- **Identidade da Coorte Protegida:** A taxa segue vinculada *Hora de Saída* da viagem e acompanha o veículo integralmente por todos os nós da rota, conservando o perfil e probabilidade condicional original (quem pegou o ônibus naquele horário).
