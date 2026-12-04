# Plano de Validação do TCC (MVT-VSP com NSGA-II)

## 📌 Contexto da Validação
Como a abordagem deste TCC baseia-se em uma **Simulação Orientada a Rastros (Trace-Driven Simulation) 100% determinística**, as técnicas estatísticas clássicas para dados estocásticos (como Output Analysis e Intervalos de Confiança para Monte Carlo) não se aplicam. O rigor científico da validação recairá em uma separação estrita entre **Verificação** (código correto) e **Validação** (parâmetros reais e otimização robusta).

---

## 📦 Artefatos de Execução e Histórico (`history.npz`)

Cada execução do NSGA-II (`otimizacao/src/main.py`) persiste o histórico evolutivo completo por linha em:
`otimizacao/out/<timestamp>/<linha>/history.npz`

Estrutura de chaves do arquivo:
- `n_gen`: Total de gerações avaliadas.
- `n_eval`: Array 1D com contagem cumulativa de avaliações por geração.
- `F_<i>`: Matriz de objetivos da população inteira na geração `i` (shape: `pop_size x 2`).
- `X_<i>`: Matriz de cromossomos da população inteira na geração `i` (shape: `pop_size x n_ciclos`).
- `F_opt_<i>`: Matriz de objetivos da frente não-dominada na geração `i`.
- `X_opt_<i>`: Matriz de cromossomos da frente não-dominada na geração `i`.

Validações como Prova de Convergência, Estabilidade (N-Runs) e Sensibilidade devem consumir diretamente este `.npz`, eliminando reexecução do otimizador.

---

## 📋 Lista de Tarefas (Ordenada por Prioridade de Execução)

Abaixo, as tarefas estão ordenadas de forma lógica e sequencial. Não adianta plotar um gráfico de Benchmarking (Prioridade 4) se a matemática base de contagem de passageiros (Prioridade 1) estiver errada.

### 🔴 Prioridade 1: Verificação Crítica (O Motor Funciona?)
*Se o simulador não contar passageiros e sobras corretamente, todos os passos seguintes gerarão dados falsos (Lixo entra, Lixo sai).*

- [x] **Traces (Rastreamento Lógico):** Isolar 1 viagem de 1 ônibus com log conhecido. Calcular embarques/sobras na mão (Excel) e comparar com o Python.
- [x] **Extreme Condition (Demanda Zero):** Injetar 0 passageiros no dia. Validar se Custo = Fixo + Morta e Desconforto = 0.
- [x] **Extreme Condition (Demanda Infinita):** Injetar demanda além da capacidade da frota. Validar se o código acumula as sobras corretamente sem travar a memória.

### 🟡 Prioridade 3: Confiabilidade do NSGA-II (A Resposta é Sólida?)
*Antes de celebrar os resultados, precisamos provar que o algoritmo convergiu e não achou a resposta "por sorte".*

- [x] **Prova de Convergência:** Gráfico (Eixo X: Geração, Eixo Y: Melhor Fitness) para provar visualmente que a curva de melhoria "achata", demonstrando que o algoritmo não foi parado cedo demais.
- [x] **N-Runs (Análise de Estabilidade):** Rodar a mesma otimização 10 a 30 vezes (seeds diferentes). Plotar as fronteiras; elas devem se sobrepor, provando que o modelo converge sem depender da "sorte".

### 🟢 Prioridade 4: O Grande Resultado (Nós Ganhamos do Status Quo?)
*O coração do TCC. Aqui plotamos a nossa vitória analítica.*

- [x] **Baseline Benchmarking (Plotly):** Executar a frota homogênea atual (Cenário Base da SUMOB). Plotar esse Custo x Desconforto contra a Fronteira de Pareto do nosso NSGA-II para mensurar a porcentagem de ganho em economia e qualidade.

### 🔵 Prioridade 5: Defesa Anti-Banca (O Modelo Quebra no Mundo Real?)
*Provas finais de generalização e robustez matemática.*

- [x] **Sensitivity Analysis:** Dobrar drasticamente a penalidade por deixar pessoas no ponto. Provar que o NSGA-II muda sua alocação priorizando ônibus maiores, garantindo a lógica direcional da meta-heurística.
