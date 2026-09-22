# Plano de Validação do TCC (MVT-VSP com NSGA-II)

## 📌 Contexto da Validação
Como a abordagem deste TCC baseia-se em uma **Simulação Orientada a Rastros (Trace-Driven Simulation) 100% determinística**, as técnicas estatísticas clássicas para dados estocásticos (como Output Analysis e Intervalos de Confiança para Monte Carlo) não se aplicam. O rigor científico da validação recairá em uma separação estrita entre **Verificação** (código correto) e **Validação** (parâmetros reais e otimização robusta).

---

## 📋 Lista de Tarefas (Ordenada por Prioridade de Execução)

Abaixo, as tarefas estão ordenadas de forma lógica e sequencial. Não adianta plotar um gráfico de Benchmarking (Prioridade 4) se a matemática base de contagem de passageiros (Prioridade 1) estiver errada.

### 🔴 Prioridade 1: Verificação Crítica (O Motor Funciona?)
*Se o simulador não contar passageiros e sobras corretamente, todos os passos seguintes gerarão dados falsos (Lixo entra, Lixo sai).*

- [ ] **Traces (Rastreamento Lógico):** Isolar 1 viagem de 1 ônibus com log conhecido. Calcular embarques/sobras na mão (Excel) e comparar com o Python.
- [ ] **Extreme Condition (Demanda Zero):** Injetar 0 passageiros no dia. Validar se Custo = Fixo + Morta e Desconforto = 0.
- [ ] **Extreme Condition (Demanda Infinita):** Injetar demanda além da capacidade da frota. Validar se o código acumula as sobras corretamente sem travar a memória.

### 🟠 Prioridade 2: Validação de Parâmetros (Os Preços estão Certos?)
*Se o custo do diesel e os multiplicadores de R$/Km estiverem fora da realidade, o NSGA-II vai priorizar os ônibus errados.*

- [ ] **Historical Data Validation (Custos vs Realidade):** Alimentar o simulador com frota/demanda de um mês fechado. Comparar o *Custo Operacional Total* do Python com os balanços financeiros reportados pela SUMOB.
- [ ] **Face Validity:** Submeter as equações de custo finais à revisão do Orientador.

### 🟡 Prioridade 3: Confiabilidade do NSGA-II (A Resposta é Sólida?)
*Antes de celebrar os resultados, precisamos provar que o algoritmo convergiu e não achou a resposta "por sorte".*

- [ ] **Prova de Convergência:** Gráfico (Eixo X: Geração, Eixo Y: Melhor Fitness) para provar visualmente que a curva de melhoria "achata", demonstrando que o algoritmo não foi parado cedo demais.
- [ ] **N-Runs (Análise de Estabilidade):** Rodar a mesma otimização 10 a 30 vezes (seeds diferentes). Plotar as fronteiras; elas devem se sobrepor, provando que o modelo converge sem depender da "sorte".

### 🟢 Prioridade 4: O Grande Resultado (Nós Ganhamos do Status Quo?)
*O coração do TCC. Aqui plotamos a nossa vitória analítica.*

- [ ] **Baseline Benchmarking (Plotly):** Executar a frota homogênea atual (Cenário Base da SUMOB). Plotar esse Custo x Desconforto contra a Fronteira de Pareto do nosso NSGA-II para mensurar a porcentagem de ganho em economia e qualidade.

### 🔵 Prioridade 5: Defesa Anti-Banca (O Modelo Quebra no Mundo Real?)
*Provas finais de generalização e robustez matemática.*

- [ ] **Out-of-Sample Test (Cross-Validation Temporal):** Otimizar a frota com a Semana 1. Congelar essa frota e testar com os dados reais da Semana 2. Prova que não houve *overfitting* aos dados.
- [ ] **Sensitivity Analysis:** Dobrar drasticamente a penalidade por deixar pessoas no ponto. Provar que o NSGA-II muda sua alocação priorizando ônibus maiores, garantindo a lógica direcional da meta-heurística.
