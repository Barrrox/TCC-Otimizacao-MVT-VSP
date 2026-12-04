# ADR 0001: Mutação Inteira Aleatória com Salto Circular (Shift Modulo)

## Contexto
O algoritmo de otimização NSGA-II aplicado ao problema MVT-VSP (Multi-Vehicle Type - Vehicle Scheduling Problem) decide o tamanho do ônibus alocado para cada viagem de um quadro de horários fixo. As variáveis de decisão assumem valores inteiros representando a categoria da frota (0 = Mini, 1 = Convencional, 2 = Padron, 3 = Articulado).
Inicialmente, o Pymoo estava configurado com o `PolynomialMutation`, que aplica distorções voltadas a números contínuos, sendo conceitualmente inadequado para categorias nominais (onde um salto de 0 para 3 tem o mesmo peso de 0 para 1).
Durante a implementação de uma mutação aleatória customizada (`numpy.random.randint`), notou-se que o sorteio uniforme poderia selecionar o **mesmo tipo de ônibus** já existente no gene. Isso resultava em "falsas mutações", desperdiçando processamento e reduzindo a taxa real de exploração (diversity) da população no algoritmo genético.

## Decisão
Foi decidido implementar um operador customizado (`MutacaoAleatoriaInteira`) utilizando uma técnica matemática de **Salto Circular (Shift Modulo)** aliada à vetorização estrita do `numpy`.
1. A matriz inteira da população é submetida a uma roleta booleana de probabilidade, sem o uso de laços `for` lentos.
2. Para os genes que sofrerão mutação, em vez de sortear diretamente o novo tipo de frota, sorteia-se uma magnitude de "salto" (`1` a `n_opcoes - 1`).
3. O novo tipo de ônibus é calculado somando o ônibus original ao salto, aplicando a operação de módulo pelo total de opções disponíveis (`% 4`), garantindo a ciclagem dentro do domínio legal `[0, 3]`.

## Consequências
- **Positivas:** 
  - **Eficiência de Exploração:** A mutação tem efetividade de 100%. Sempre que o operador atua, o gene é forçado a assumir um alelo diferente do original, enriquecendo a Frente de Pareto.
  - **Performance Computacional:** A ausência de blocos `while` (esperando cair num valor diferente) e a vetorização nativa no *Numpy* garantem que essa modificação em larga escala ocorra em frações de milissegundo, preservando o tempo de vida útil do pipeline.
- **Negativas:** 
  - Aumenta ligeiramente a complexidade de leitura do código `src/mutacao.py`. O uso de aritmética modular em detrimento de lógicas simples de `.choice()` exige um nível maior de abstração algébrica para manutenção futura por pesquisadores terceiros.
