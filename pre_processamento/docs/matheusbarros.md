# matheusbarros

**Fonte:** [[matheusbarros.pdf]]

---

## Página 1

UNIVERSIDADE ESTADUAL DO OESTE DO PARANÁ - UNIOESTE
CENTRO DE CIÊNCIAS EXATAS E TECNOLÓGICAS
Colegiado de Ciência da Computação
Curso de Bacharelado em Ciência da Computação
Aplicação de modelo multiobjetivo (NSGA-II) na otimização da
configuração de frota de transporte coletivo
Trabalho de Conclusão de Curso
Matheus Barros
Cascavel–PR

---

## Página 2

UNIVERSIDADE ESTADUAL DO OESTE DO PARANÁ - UNIOESTE
CENTRO DE CIÊNCIAS EXATAS E TECNOLÓGICAS
Colegiado de Ciência da Computação
Curso de Bacharelado em Ciência da Computação
Matheus Barros
Aplicação de modelo multiobjetivo (NSGA-II) na otimização da
configuração de frota de transporte coletivo
Monografia apresentada como requisito parcial para
obtenção do grau de Bacharel em Ciência da Computação, do Centro de Ciências Exatas e Tecnológicas da
Universidade Estadual do Oeste do Paraná - Campus
de Cascavel.
Orientador(a): André Luiz Brun
Cascavel–PR

---

## Página 3

MATHEUS BARROS
APLICAÇÃO DE MODELO MULTIOBJETIVO (NSGA-II) NA
OTIMIZAÇÃO DA CONFIGURAÇÃO DE FROTA DE TRANSPORTE
COLETIVO
Monografia apresentada como requisito parcial para obtenção do Título de Bacharel em Ciência
da Computação, pela Universidade Estadual do Oeste do Paraná, Campus de Cascavel, aprovada
pela Comissão formada pelos professores:
Prof. André Luiz Brun (Orientador)
Colegiado de Ciência da Computação, UNIOESTE
Prof. Simone Aparecida Miloca
Colegiado de Matemática, UNIOESTE
Prof. Davi Marchetti Giacomel
Colegiado de Engenharia de Software, FAG
Cascavel, 28 de junho de 2026

---

## Página 4

Resumo
O transporte coletivo é essencial para a movimentação urbana, mas enfrenta o desafio de manter
a operação eficiente e sustentável. Nos horários de vale (baixa demanda), a operação de ônibus
de grande porte se mostra ineficiente, gerando ociosidade e custos elevados. No entanto, o
simples aumento do intervalo entre as viagens piora a qualidade do serviço, evidenciando o
clássico conflito multiobjetivo entre a redução de custos para o operador e a maximização do
conforto para o usuário. Para mitigar esse problema, a literatura sugere a otimização com frotas
de diferentes tamanhos (MVT-VSP). Como o planejamento dessas redes é um problema de alta
complexidade matemática (NP-difícil), meta-heurísticas como os Algoritmos Genéticos são
amplamente adotadas. Dessa forma, este trabalho tem como objetivo estruturar uma modelagem
matemática multiobjetivo e avaliar a aplicabilidade do algoritmo NSGA-II na alocação de
veículos, visando minimizar o custo operacional e desconforto do usuário. A pesquisa utilizou
dados reais da Superintendência de Mobilidade do Município de Belo Horizonte (SUMOB) para
embasar as variáveis e aproximar a simulação da complexidade real. Como resultados parciais,
o projeto concebeu as equações de custo e desconforto (baseadas na percepção de tempo dos
passageiros em pé) e realizou o tratamento e parametrização dos coeficientes operacionais. O
planejamento e a validação computacional do modelo constituem a próxima etapa da pesquisa.
Palavras-chave: Análise multicritério. Objetivos conflitantes. Metaheurística. TRNDP. MVT-VSP.
Mobilidade urbana. Frotas heterogêneas.

---

## Página 5

Lista de figuras
Figura 1 – Exemplo de cruzamento de dois pontos . . . . . . . . . . . . . . . . . . . .
Figura 2 – Exemplo de um problema de otimização com dois objetivos ( 𝑓1 e 𝑓2) contendo
três frentes de Pareto . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
Figura 3 – Ilustração do cromossomo representando cada indivíduo da população . . .
Figura 4 – Exemplo de mutação adaptada para o problema
. . . . . . . . . . . . . . .
Figura 5 – Mapa com as 3 linhas selecionadas . . . . . . . . . . . . . . . . . . . . . .
Figura 6 – Cronograma planejado para o projeto . . . . . . . . . . . . . . . . . . . . .

---

## Página 6

Lista de quadros
Quadro 1 – Descrição de cada problema e objetivos conflitantes do usuário e operador
Quadro 2 – Caracterização topológica e operacional das linhas selecionadas . . . . . .

---

## Página 7

Lista de tabelas
Tabela 1 – Matriz de Características Físicas da Frota . . . . . . . . . . . . . . . . . . .
Tabela 2 – Estimativa de consumo e custo de combustível por modelo
. . . . . . . . .
Tabela 3 – Custos Operacionais Variáveis (𝐶𝑉𝑘𝑚) por Modelo . . . . . . . . . . . . . .

---

## Página 8

Lista de abreviaturas e siglas
ABNT
Associação Brasileira de Normas Técnicas
AG
Algoritmo Genético
ANTP
Associação Nacional de Transportes Públicos
ARLA
Agente Redutor Líquido Automotivo
BH
Belo Horizonte
CAB
Custos Ambientais
CAR
Custos com ARLA 32
CDP
Custos com Depreciação
CF
Custos Fixos
CLB
Custos com Lubrificantes
CMB
Custos com Combustível
CPA
Custos com Peças e Acessórios
CPS
Custos com Pagamento de Servidores
CRC
Custos de Remuneração do Capital
CRD
Custos com Rodagem
CSP
Problema de Escalonamento de Tripulação (Crew Scheduling Problem)
CV
Custos Variáveis
MG
Minas Gerais
MOCell
Algoritmo Genético Celular Multiobjetivo (Multi-Objective Cellular Genetic
Algorithm)
MOEA
Algoritmos Evolutivos Multiobjetivo (Multi-Objective Evolutionary Algorithms)
MVT-VSP
Problema de Escalonamento com Múltiplos Tipos de Veículos (Multiple
Vehicle Type Vehicle Scheduling Problem)
NSGA-II
Non-dominated Sorting Genetic Algorithm II

---

## Página 9

PBH
Prefeitura de Belo Horizonte
PSO
Otimização por Enxame de Partículas (Particle Swarm Optimization)
PTP
Problema de Transporte de Passageiros
SA
Recozimento Simulado (Simulated Annealing)
SUMOB
Superintendência de Mobilidade do Município de Belo Horizonte
TNDFSP
Problema de Design e Configuração de Frequências da Rede de Trânsito
(Transit Network Design and Frequency Setting Problem)
TNDP
Problema de Design da Rede de Trânsito (Transit Network Design Problem)
TNDSP
Problema de Design e Escalonamento da Rede de Trânsito (Transit Network
Design and Scheduling Problem)
TNFSP
Problema de Configuração de Frequências da Rede de Trânsito (Transit
Network Frequency Setting Problem)
TNSP
Problema de Escalonamento da Rede de Trânsito (Transit Network Scheduling
Problem)
TNTP
Problema de Tabelamento de Horários da Rede de Trânsito (Transit Network
Timetabling Problem)
TRNDP
Problema de Design de Redes de Rotas de Trânsito (Transit Route Network
Design Problem)
VSP
Problema de Escalonamento de Veículos (Vehicle Scheduling Problem)

---

## Página 10

Lista de símbolos
𝐴𝑥𝑣
Número total de assentos disponíveis no veículo 𝑥𝑣
𝛼
Coeficiente constante da equação de regressão de Batarce
𝛽
Coeficiente multiplicador da equação de regressão de Batarce
𝐶𝑓𝑖𝑥𝑜
Custo fixo de operação
𝐶𝑥𝑣
Capacidade total (sentados e em pé) do veículo 𝑥𝑣
𝐶𝑉𝑘𝑚
Custo operacional variável por quilômetro rodado
𝐷𝑣,𝑖
Número base de passageiros desembarcando no ponto 𝑖
𝑑𝑣,𝑖
Distância física (em quilômetros) entre os pontos 𝑖e 𝑖+ 1
𝐸𝑣,𝑖
Número base de passageiros embarcando no ponto 𝑖
𝑓1
Função objetivo de minimização dos custos operacionais do sistema
𝑓2
Função objetivo de minimização do desconforto (minutos-passageiro percebidos)
𝐻𝑣
Headway (intervalo em minutos) até a chegada da próxima viagem
𝑖
Índice identificador do ponto de parada ou trecho analisado
𝑘
Número total de pontos de parada da linha
𝐿𝑣,𝑖
Demanda potencial (ou carregamento esperado) no ponto 𝑖
𝑁
Tamanho da população (número de indivíduos no algoritmo genético)
𝑛
Número total de viagens programadas da linha
𝑃𝑣,𝑖
Número real de passageiros a bordo entre os pontos 𝑖e 𝑖+ 1
𝜌𝑣,𝑖
Densidade de ocupação (passageiros em pé por metro quadrado) no trecho 𝑖
𝑆𝑣,𝑖
Número de passageiros excedentes que sobraram no ponto 𝑖por falta de
capacidade
𝑇𝑣,𝑖
Tempo de viagem (em minutos) entre os pontos 𝑖e 𝑖+ 1
𝑇𝐸𝑣,𝑖
Minutos-passageiro de espera dos usuários que não conseguiram embarcar
no ponto 𝑖

---

## Página 11

𝑇𝑃𝑣,𝑖
Minutos-passageiro percebidos (penalizados) pelos passageiros viajando em
pé no trecho 𝑖
𝑇𝑆𝑣,𝑖
Minutos-passageiro percebidos pelos passageiros viajando sentados no trecho
𝑖
𝑈𝑥𝑣
Área útil disponível para passageiros em pé no veículo 𝑥𝑣
𝑣
Índice identificador de uma viagem
𝑊𝑣,𝑖
Multiplicador de aglomeração de Batarce (penalidade de conforto no trecho
𝑖)
𝑋
Uma solução (indivíduo) contendo a configuração da frota proposta
𝑥𝑣
Tipo ou modelo do veículo alocado especificamente na viagem 𝑣

---

## Página 12

Sumário
Introdução . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
1.1
Contextualização
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
1.2
Objetivos
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2
Revisão Bibliográfica
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2.1
Descrição do problema . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
2.2
Abordagens para o problema . . . . . . . . . . . . . . . . . . . . . . . . . . .
2.2.1
Algoritmos genéticos . . . . . . . . . . . . . . . . . . . . . . . . . . .
2.2.2
Non-dominated Sorting Genetic Algorithm II . . . . . . . . . . . . . .
2.3
Trabalhos Correlatos
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3
Metodologia
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.1
Premissas . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.2
Modelagem . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.2.1
Restrições . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.3
Implementação
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
3.4
Dados . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
4
Resultados
. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .
Referências . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .

---

## Página 13

12
Introdução
Este capítulo apresentará uma breve contextualização sobre o tema e o problema, assim
como os objetivos gerais e específicos desse trabalho.
1.1
Contextualização
O transporte coletivo é um elemento importante para a movimentação urbana. Muitas
pessoas dependem dos ônibus para os afazeres civis em várias cidades do mundo. As empresas
responsáveis por oferecer esse serviço devem manter-se em constante funcionamento e enfrentam
o desafio de arcar com os custos de maneira inteligente e sustentável em um sistema de demanda
elástica (IBEAS et al., 2014).
Ligado a isso, a literatura comprova a ineficiência nos horários de vale (horários de
menor demanda pelos passageiros, como meio da manha e e meio da tarde) devido à operação
de veículos de grande porte rodando ociosos (POTTER, 2003). Paralelamente, deve haver um
compromisso com a qualidade do serviço a fim de atender os interesses dos usuários atuais, bem
como atrair os utilizadores de transporte individual para satisfazer interesses socioambientais
(PÉREZ; REPOLHO, 2018). Isso implica em uma dinâmica de objetivos conflitantes, onde a
melhora de um aspecto piora o outro. Um trade-off entre custo e qualidade (TIAN et al., 2016).
Esse é um conflito clássico conhecido na literatura que se mostra no Problema de Design e
Configuração de Frequências da Rede de Trânsito (em inglês Transit Network Design and
Frequency Setting Problem - TNDFSP 1).
Esses problemas são propícios para a simulação e modelagem computacional. As diversas
revisões realizadas por Kepaptsoglou e Karlaftis (2009), Guihaire e Hao (2008), Iliopoulou,
Kepaptsoglou e Vlahogianni (2019) sobre trabalhos focados no TNDFSP mostram que trata-se um
As abreviações dos termos referentes aos problemas e subproblemas serão escritas seguindo o padrão em língua
inglesa. Exemplo: o Problema de Design e Configuração de Frequências da Rede de Trânsito será abreviado para
a sigla TNDFSP

---

## Página 14

Capítulo 1. Introdução
conjunto de sub-problemas NP-difíceis. Os estudos ainda ressaltam que a natureza multiobjetivo
e a dependência entre os subproblemas requer o uso de meta-heurísticas e modelagem robustas.
Uma de suas conclusões é que Algoritmos Genéticos (AG) são os métodos mais utilizados para
resolver problemas de tal complexidade em tempo hábil. Destacam que métodos específicos
como o Non-dominated Sorting Genetic Algorithm II (NSGA II) (DEB et al., 2002) são aceitos
pela literatura como algoritmos que melhor se aproximam das soluções ótimas para o TNDFSP.
Diante dessa complexidade, a aplicação prática de modelos é essencial. Como apontado
por Duran-Micco e Vansteenwegen (2022) e Owais (2025), muitos trabalhos resolvem apenas a
rede de Mandl (MANDL, 1980), uma instância pequena do problema composta por apenas 15
nós e 21 ligações entre eles. Isso é uma forma de realizar um benchmarking de modelos mas não
representa suficientemente bem a complexidade de problemas reais. Isso sugere que modelos
e cenários mais realistas sejam pesquisados na comunidade acadêmica. Por isso, esse trabalho
utilizará dados reais de três linhas do município de Belo Horizonte (BH).
1.2
Objetivos
De forma geral, deseja-se avaliar a aplicabilidade do algoritmo NSGA-II para otimização
da configuração de frotas de ônibus para o transporte público visando à diminuição dos custos
demandados para o transporte e à melhora da qualidade do serviço. Mais especificamente,
almeja-se:
1. Compreender características do transporte público de Belo Horizonte através de dados da
SUMOB;
2. Identificar as estratégias multiobjetivo mais utilizadas na literatura para a configuração de
frotas de transporte;
3. O desenvolvimento de um modelo multiobjetivo para minimizar custo operacional e
desconforto (por superlotação);
4. Realizar a implementação e validação de simulações práticas para otimização dos modelos;
5. Realizar uma análise do impacto (financeiro e na qualidade de atendimento) causado pela
redução do tamanho do ônibus em comparação com o cenário atual.
O Capítulo 2 apresenta de maneira geral o problema de carga, aprofundando até o
subproblema reduzido (MVT-VSP) estudado, e relaciona o conflito de interesses entre usuário
e operador nesse contexto, além de fundamentar os conceitos de custo e qualidade. Então,
abordagens para o problema são detalhadas, com foco em Algoritmos Genéticos (AG) e o
Non-Dominated Sorting Algorithm II (NSGA-II). A última sessão do capítulo expõe trabalhos
relacionados ao contexto desta pesquisa, mostrando lacunas existentes. O Capítulo 3 detalha (1)

---

## Página 15

Capítulo 1. Introdução
as premissas adotadas, (2) a modelagem, construída como uma função biobjetivo de minimização
de custos operacionais e de uma métrica de desconforto, (3) as restrições do modelo e (4) a
origem e preparação dos dados.

---

## Página 16

15
Revisão Bibliográfica
Neste capítulo, é realizada uma revisão bibliográfica para evidenciar a lacuna que esse
trabalho preenche. Depois, há uma contextualização que explica sucintamente os problemas de
transporte, sua hierarquia e nomenclaturas da literatura, até chegar ao problema que será estudado
nesse trabalho. Então, são fundamentadas as técnicas que serão utilizadas nesta pesquisa.
2.1
Descrição do problema
O problema de transporte genérico refere-se à logística de distribuir cargas de um conjunto
de origens para um conjunto de possíveis destinos de modo a minimizar o uso de recursos
(HILLIER; LIEBERMAN, 2010), como tempo e custos operacionais. Quando essa carga é
composta por pessoas, determina-se o Problema de Transporte de Passageiros (PTP), em que
passa-se a considerar o comportamento dos indivíduos. Nesse contexto, apresenta-se o conflito
clássico entre o operador e o usuário: em termos gerais, enquanto o primeiro busca minimizar
custos operacionais, os usuários desejam uma maximização de aspectos relativos à qualidade do
serviço. Esse conflito de interesses é o ponto central que motiva a otimização multiobjetivo da
rede.
Ao restringir o PTP ao contexto urbano operado por veículos públicos, o problema recebe
vários nomes, como identificado por Iliopoulou, Kepaptsoglou e Vlahogianni (2019). Nesta
monografia, utilizaremos o termo Problema de Design de Redes de Rotas de Trânsito (TRNDP,
do inglês Transit Route Network Design Problem), que engloba a definição de rotas, frequências
e tipos de veículos.
Os pesquisadores Ceder e Wilson (1986) dividem o processo de planejamento clássico
em 5 níveis hierárquicos, o que nomeia os seus subproblemas centrais: o (1) Problema de Design
da Rede de Rotas (Transit Network Design Problem - TNDP), o (2) Problema de Definição
de Frequências (Transit Network Frequency Setting Problem - TNFSP), o (3) Problema de

---

## Página 17

Capítulo 2. Revisão Bibliográfica
Tabelamento de Horários (Transit Network Timetabling Problem - TNTP), o (4) Problema
de Escalonamento de Veículos (Vehicle Scheduling Problem - VSP) e o (5) Problema de
Escalonamento de Tripulação (Crew Scheduling Problem - CSP).
Por um lado, o operador deseja minimizar seus custos de operação, maximizando seu
lucro. A Associação Nacional de Transportes Públicos (ANTP) estabelece uma divisão dos custos
em custos variáveis (CV), que são dependentes da quilometragem rodada, e custos fixos (CF),
que não variam, independentemente do número de pessoas transportadas ou viagens realizadas.
Os primeiros são formados pela soma dos custos com combustível (CMB), lubrificantes (CLB),
ARLA 32 (CAR), rodagem (CRD), peças e acessórios (CPA) e custos ambientais (CAB).
Já os CF são compostos pela depreciação dos veículos (CDP), remuneração do capital imobilizado (CRC), pagamento de funcionários (CPS), despesas administrativas e de
locação/garagem.
Nesse sentido, ressalta-se que os custos de CMB, CRD, CPA e CDP são sensíveis ao tipo
de ônibus e crescem conforme o tamanho do veículo aumenta. Uma das formas de minimizar
esses custos é maximizando a lotação da frota circulante. Para tentar se aproximar desse estado,
estratégias possíveis e, visíveis ao usuário, são: (1) distanciar e reduzir o número de pontos de
parada, (2) reduzir a quantidade de rotas, (3) reduzir a quantidade de veículos em operação,
(4) reduzir as frequências de saídas e (5) reduzir a capacidade dos veículos. Por outro lado,
o passageiro busca maximizar a qualidade do serviço ofertado, o que pede por tempos de
espera curtos (frequências maiores), menor deslocamento até os pontos de embarque (mais
pontos), viagens rápidas e baixa lotação dentro dos veículos. Nessa visão, os objetivos são
fundamentalmente opostos um ao outro.
A exemplo, considerando uma linha com demanda fixa, substituir os veículos por outros
de menor capacidade vai reduzir custos e aumentar a lotação geral. A Quadro 1 mostra uma
descrição sucinta de cada subproblema do processo de planejamento e a diferença de objetivos
de parte interessada do conflito.
Aprofundando-se na lotação, os ônibus têm uma quantidade de assentos limitada e um
espaço para destinado aos passageiros que viajarão de pé. Devido a fatores como esforço físico e
falta de privacidade, os usuários tendem a preferir viajar sentados. Esse desconforto é um dos
motivos para a fuga de usuários para outros modos de transporte, também conhecido como evasão
modal. Estudos no setor ferroviário britânico (WARDMAN, 2001; WARDMAN; WHELAN,
2011) mostram que há um viés cognitivo na percepção de tempo que um passageiro tem sobre
uma viagem, dependendo da sua posição (em pé ou sentado) e do nível de aglomeração do veículo.
A principal conclusão desses trabalhos é que um passageiro viajando em pé em condições de
superlotação percebe o tempo passar, em média, 2,32 vezes mais devagar do que se estivesse
viajando em condições normais.
Para a quantificação matemática do desconforto atrelada à essa percepção de tempo, os

---

## Página 18

Capítulo 2. Revisão Bibliográfica
Quadro 1 – Descrição de cada problema e objetivos conflitantes do usuário e operador
Problema
Definição / Descrição
Conflito (Usuário vs Operador)
TNDP
Definição das rotas e localização dos
pontos de parada.
Cobertura e acessibilidade vs. quantidade e tamanho de rotas mínimo.
TNFSP
Determinação do número de viagens
e intervalos (headways).
Viagens suficientes para diminuir
tempo de espera vs. viagens espaçadas para reduzir custos.
TNTP
Definição dos horários de partida e
chegada.
Menos tempo de transferência vs.
uso eficiente de turnos.
VSP
Determinação da sequência de viagens (blocos) para cada veículo.
Não afeta usuário.
CSP
Atribuição de motoristas aos serviços de ônibus (jornadas/escalas).
Não afeta usuário.
Fonte: Adaptado de Guihaire e Hao (2008) e Ceder e Wilson (1986)
autores conceituam sobre um multiplicador de aglomeração (Crowding Multiplier), que penaliza
o tempo de viagem. Autores como Tirachini, Hensher e Rose (2013) e Batarce, Muñoz e Ortúzar
(2016) demonstram que é eficaz mensurar isso a partir do número de passageiros por metro
quadrado (pass/𝑚2) de área útil1. A literatura traz tanto abordagens contínuas como discretas
para esses cálculos. Batarce, Muñoz e Ortúzar (2016) comprova empiricamente que a penalidade
de viajar em um veículo superlotado (6 pass/𝑚2) é 2,5 vezes maior do que quando há assentos
disponíveis. A partir disso, ele estrutura o multiplicador de lotação (𝑊) como uma função linear
do tipo 𝑊= 𝛽1 + 𝛽2 · 𝜌, permitindo uma transição suave na penalização do desconforto. Sadrani,
Tirachini e Antoniou (2022) utiliza os conceitos do Manual de Capacidade e Qualidade de
Serviço do Transporte Coletivo (RYUS et al., 2013), que classifica o nível do serviço de A a F
baseado em - mas não apenas - intervalos contínuos de lotação. Assim, estrutura uma tabela que
fornecerá valores fixos para o multiplicador de penalidade, baseado em qual intervalo a lotação
da viagem atual está inserida.
Ainda, a literatura de engenharia (VUCHIC, 2017; CEDER, 2007; RYUS et al., 2013)
utilizam o conceito de passageiros-tempo, que mede o tempo total gasto em trânsito (dentro
do ônibus) pelos passageiros no sistema. Geralmente utiliza-se minutos-passageiro ou horaspassageiro como unidade base. Para calcular, soma-se os tempos de viagem de cada passageiro
do sistema. Por exemplo, considerando um sistema de 2 passageiros, se um passageiro viajou
por 10 minutos e outro por 5 minutos, o sistema terá 15 minutos-passageiro. Por outro lado, se
passageiros compartilham uma viagem, pode-se multiplicar a quantidade de passageiros pelo
tempo da viagem para adquirir a medida: 10 passageiros viajando por 5 minutos cada geram 50
minutos-passageiro. Em conjunto, ao agregar o multiplicador de aglomeração de Wardman e
Whelan (2011), forma-se a medida de minutos-passageiro percebidos. Essa métrica modificada
permite transformar a variável do desconforto físico (medida em pass/𝑚2) em uma medida de
Área disponível para os passageiros em pé. Desconsidera as áreas para cadeirantes, do motorista, dos assentos,
de escadas e de abertura de portas (ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS, 2011)

---

## Página 19

Capítulo 2. Revisão Bibliográfica
desconforto generalizada.
Em nosso trabalho será aprofundado o VSP. O problema consiste na alocação de uma
frota limitada de veículos em uma quantidade predeterminada de viagens, de forma a minimizar
o tamanho dos veículos componentes da frota utilizada e atender todas as viagens. Definições
iniciais feitas por Ceder e Wilson (1986) assumem que a capacidade do veículo é um parâmetro
fixo de entrada do problema. Essa ideia é revisitada em Ceder (2007) para agregar o tipo e
o tamanho do veículo como uma variável do escalonamento, com a proposta de adequar a
oferta à flutuação da demanda e reduzir custos ociosos. A pesquisa de Bunte e Kliewer (2009)
discute diferentes abordagens para o VSP e explica (mas não cunha) a variação conhecida como
Problema de Escalonamento de Veículos com Múltiplos Tipos de Veículos (MVT-VSP, do
inglês Multiple Vehicle Type Vehicle Scheduling Problem). O MVT-VSP, em adição ao VSP,
considera que temos um conjunto de tipos de veículos tal que cada tipo de veículo tem uma
capacidade. Cada tipo acompanha outras características próprias, como custos de operação e
velocidades diferentes. Assim, o tamanho do veículo se torna uma variável de decisão para o
problema e afeta o conflito entre operador e usuário.
Em termos gerais, o MVT-VSP assume um conjunto de viagens programadas, um conjunto
de veículos e um conjunto de tipos de veículos, tal que cada veículo é de um tipo. Assim, o
problema consiste em alocar um único veículo para cada viagem de forma que todas as viagens
tenham pelo menos um veículo atribuído e cada veículo tenha uma sequência executável e viável
de viagens. O objetivo é minimizar uma função de custo do sistema, que pode ser definida de
várias formas. É importante ressaltar que neste trabalho é feita uma modificação cuja finalidade
é diminuir o escopo e que altera as características base do MVT-VSP. Como a otimização é
realizada em linhas específicas, desconsidera-se a limitação de disponibilidade de frota, já que
seria necessário observar a rede inteira para modelar essa restrição. Na próxima seção, será
discutido como esse problema de otimização pode ser abordado.
2.2
Abordagens para o problema
Métodos como a Busca Tabu (Tabu Search) (GLOVER, 1989) e a Subida da Encosta (Hill
Climbing) são algoritmos simples de busca local mono-objetivo. São usados em problemas de
roteamento específicos, mas artigos conhecidos de revisão do MVT-VSP (HASSOLD; CEDER,
2014; CEDER, 2011) não mencionam esses métodos. Outra abordagem conhecida no contexto
do TRNDP é o Recozimento Simulado (Simulated Annealing). Ele é um algoritmo de busca
populacional baseado no processo metalúrgico de aquecimento, resfriamento para moldar um
material metálico. Na prática, o algoritmo é inicializado com uma solução aleatória do campo de
busca e uma temperatura inicial. A cada iteração, faz pequenas alterações na solução, baseando-se
na temperatura para determinar o grau de alteração, para buscar resultados melhores. Essa
característica permite que o algoritmo fuja de soluções locais subótimas, sendo eficaz para

---

## Página 20

Capítulo 2. Revisão Bibliográfica
explorar o espaço de busca. A busca tabu e, principalmente, o Recozimento Simulado geralmente
são usados em formatos híbridos com algoritmos de busca baseada em população (ILIOPOULOU;
KEPAPTSOGLOU; VLAHOGIANNI, 2019) pois intensificam a busca em regiões de vizinhos
próximos (TALBI, 2016) com o objetivo de refinar localmente a solução.
Entrando na categoria de Algoritmos Evolucionários, a Otimização por Enxame de
Partículas (Particle Swarm Optimization - PSO) (KENNEDY; EBERHART, 1995) é uma técnica
conhecida e baseada em populações, inspirada no comportamento de bandos de animais, como
aves e peixes. O algoritmo consiste na definição de uma população de soluções iniciais (partículas)
que se moverão pelo espaço de busca, baseando-se na melhor solução que cada partícula já
encontrou e na melhor solução global. Outra forma de atacar o problema é utilizar um algoritmo
genético, proposto por (HOLLAND, 1973), que é um método de busca inspirado na teoria
evolutiva de Darwin. Ele funciona inicializando um conjunto de possíveis soluções e itera
sobre elas fazendo alterações em cada solução com o fim de encontrar a melhor solução global.
Além disso, os AG’s são customizáveis, o que torna-os uma opção interessante para resolver os
problemas do escopo do TRNDP. No próximo parágrafo esse método será explicado em detalhes.
2.2.1
Algoritmos genéticos
Conforme detalhado em (GASPAR-CUNHA; TAKAHASHI; ANTUNES, 2012; RUSSELL; NORVIG; DAVIS, 2010), o AG inicializa um conjunto inicial, chamado de população,
com 𝑁elementos aleatoriamente gerados. Cada elemento é uma possível solução para o problema,
chamado de indivíduo. O intuito do AG é repetir uma série de iterações (gerações) sobre essa
população a fim de encontrar a solução global ou solução ótima. De forma geral, a partir da
população da geração atual, avalia-se cada indivíduo, seleciona-se os melhores indivíduos e
são realizadas operações sobre a população para formar a população da próxima geração. Esse
processo repete até que um critério de parada pré-estabelecido seja atingido.
Antes de executar o AG, é necessário definir a forma de representação dos cromossomos,
o cálculo de avaliação e as operações entre gerações. É válido ressaltar que o projetista do AG
precisa definir restrições relativas ao contexto do problema que ele vai resolver.
Cada indivíduo deve ser representado por um cromossomo que é um conjunto de
elementos (genes). Há várias formas de codificar os cromossomos, sendo as principais a (1)
representação binária e a (2) representação real. A primeira define o cromossomo como uma
sequência de bits, ou seja, cada gene pode ser um ’0’ ou um ’1’. Esse tipo de formatação é
usado em caso como no problema da mochila binária, em que cada configuração possível da
mochila, um indivíduo, é representada por uma sequência de bits (cromossomo), e cada posição
𝑖dessa sequência, o gene, representa a presença ou ausência do item 𝑥𝑖na mochila. Por outro
lado, a representação real define o cromossomo como um grupo de valores, podendo também ser
restrita apenas aos inteiros. Esse modo é escolhido em situações em que o gene deve conter uma
informação de quantidade, e não apenas presença ou ausência, como o problema da mochila

---

## Página 21

Capítulo 2. Revisão Bibliográfica
fracionária. Outra forma de ver a representação inteira é considerando que cada valor represente
um elemento de um conjunto, de forma que cada gene se torna uma informação qualitativa, e não
mais quantitativa. Existem formas mais específicas de representações (ROTHLAUF, 2006) e sua
definição depende das características do problema.
Para avaliar um indivíduo, deve ser definida uma função matemática de aptidão, que
mensura a qualidade de dado indivíduo. Em termos simples, o quão bom aquele indivíduo é, ou
quão bem ele se adapta ao problema em análise. Também pode ser chamada de função de custo,
função de adequação, ou função de fitness e depende do contexto. Assim, pode-se dizer que para
um indivíduo 𝑥, e uma função de fitness 𝑓, 𝑓(𝑥) é o fitness desse indivíduo.
Além disso, a função de fitness pode ser definida como uma função de maximização ou de
minimização. A primeira determina que a qualidade de um indivíduo é diretamente proporcional
ao fitness. Em outras palavras, quanto maior o fitness de um indivíduo, maior é a qualidade
daquele indivíduo. Por outro pado, uma função de minimização determina que quanto menor o
fitness, melhor é o indivíduo (por exemplo, quando o indivíduo representa tempo de execução
de um código e deseja-se minimizar esse tempo de execução). As operações entre gerações são
usualmente chamadas (1) seleção, (2) cruzamento (ou recombinação) e (3) mutação que serão
descritas nos parágrafos que seguem.
A seleção consiste na escolha dos indivíduos da população atual para o cruzamento,
ou seja, servirão de progenitores e passarão suas características para a população seguinte. As
técnicas de seleção são listadas a seguir:
- Amostragem aleatória: escolha de 𝑛indivíduos aleatórios de forma que todos os elementos
têm as mesma chance de serem escolhidos. Pode impedir o AG de convergir para as áreas
com soluções melhores.
- Amostragem direta: escolha dos 𝑛melhores indivíduos com os melhores fitness. Essa
abordagem pode fazer o AG convergir prematuramente dada a falta de diversidade nas
escolhas.
- Seleção por torneio: consiste em duas etapas. A primeira é a formação de subconjuntos
com 𝑛indivíduos escolhidos aleatoriamente. A segunda é a realização de um torneio dentro
de cada subconjunto, selecionando o melhor indivíduo e submetendo-o ao processo de
cruzamento. Essa forma permite somar as vantagens das duas técnicas anteriores.
- Seleção por roleta: atribui a cada indivíduo uma probabilidade de seleção proporcional
ao seu fitness. Assim, indivíduos mais aptos têm maiores chances de serem escolhidos,
mantendo uma chance de indivíduos menos aptos serem escolhidos. Essa técnica é a mais
utilizada na literatura.
- Seleção por ranking: os indivíduos são ordenados (ranqueados) de acordo com sua aptidão,
e a probabilidade de seleção baseia-se na sua posição no ranking em vez do valor absoluto

---

## Página 22

Capítulo 2. Revisão Bibliográfica
do fitness. Essa abordagem pode ser útil quando há diferenças muito grandes de aptidão
entre os indivíduos.
Ainda, a técnica de elitismo permite a seleção uma porção, geralmente pequena, dos
melhores indivíduos para passarem diretamente para a próxima geração, mantendo sempre as
melhores soluções entre as gerações.
A próxima operação é o cruzamento (ou recombinação), onde ocorre a troca de genes
entre os progenitores com o objetivo de formar descendentes que combinem as características
herdadas. Essa fase depende do tipo de representação do cromossomo escolhida. Conforme
classificado por Umbarkar e Sheth (2015), as principais técnicas são:
- Cruzamento de um ponto (One-point crossover): técnica original proposta por Holland
(1973). Consiste na escolha aleatória de um ponto de corte que divide os cromossomos em
duas partes. Essas partes são recombinadas entre os progenitores para formar dois novos
filhos.
- Cruzamento de múltiplos pontos (Multi-point crossover): generalização do método de um
ponto em que se sorteiam 2 ou mais pontos de corte distintos, dividindo o cromossomo
em vários segmentos (limitando-se até o número total de genes menos um). Os dois filhos
são construídos de forma que recebam as partes complementares de cada pai de forma
que os índices de cada gene se mantenham os mesmos .A exemplo, o Cruzamento de
Dois Pontos particiona o indivíduo em três partes, e os filhos herdam as extremidades de
um pai e o meio do outro. A Figura 1 mostra um exemplo dessa técnica em representação
inteira. É possível ver que a parte central do pai da esquerda e as extremidades do pai da
direita formaram o filho da direita, e a parte central do pai da direita com as extremidades
do pai da esquerda formaram o filho da esquerda.
- Cruzamento uniforme (Uniform Crossover): dispensa o particionamento temporal em
blocos. Avalia-se cada gene individualmente jogando-se uma máscara de probabilidade
para decidir qual progenitor cederá seu gene para a exata mesma posição do descendente.
Maximiza a dispersão genética, mas pode desfazer blocos lógicos importantes.
- Cruzamentos para representação real: como a manipulação de números reais pode ser
feita de várias maneiras, existem técnicas focadas em realizar operações matemáticas para
criar novas soluções. Exemplos são o Cruzamento Aritmético, que gera filhos baseados na
média ponderada dos genes dos pais, e o Simulated Binary Crossover (SBX) (DEB et al.,
2002), que tenta emular o cruzamento de um ponto no domínio contínuo.
Após o cruzamento ocorre a mutação, que aplica modificações aleatórias nos genes dos
novos indivíduos. Esse processo gera uma aleatoriedade que possibilita a exploração de áreas
não visitadas do espaço de busca e pode impedir uma estagnação prematura do AG. Para decidir

---

## Página 23

Capítulo 2. Revisão Bibliográfica
Figura 1 – Exemplo de cruzamento de dois pontos
Fonte: Elaborada pelo autor
se um indivíduo vai sofrer mutação, define-se uma taxa de mutação, geralmente menor que 5%.
Então, se um valor sorteado para aquele indivíduo for menor que a taxa, o indivíduo deve sofrer
mutação. As modificações aplicáveis variam de acordo com a representação. Na representação
binária, a mutação consiste na negação do bit sorteado. Assim como no cruzamento, várias formas
de aplicar a mutação foram criadas para a representação numérica (KATOCH; CHAUHAN;
CHAHAR, 2020). Algumas estratégias notórias são:
- Mutação Aleatória (Random Mutation): O gene sorteado é substituído por um novo valor
aleatório (dentro dos limites da representação). A Figura 4 mostra um exemplo disso com
um indivíduo fictício formado por 10 genes com valores no intervalo [1, 4]. Na terceira
posição, havia o valor 1 que foi substituído pelo valor 2 e na décima posição, o valor 4 foi
substituído pelo valor 1.
- Mutação de Troca (Swap Mutation): Sorteiam-se dois genes no mesmo cromossomo e
suas posições são invertidas.
- Mutação por Rastejamento (Creep Mutation): Adiciona-se ou subtrai-se um pequeno valor
ao gene original. Em representações contínuas usa-se uma distribuição, e em representações
inteiras altera-se para o valor validamente vizinho.
Para o critério de parada, Gaspar-Cunha, Takahashi e Antunes (2012) cita 3 ideias
comumente utilizadas: (1) estabelecer um número máximo de iterações, (2) definir um valor
alvo de fitness e (3) terminar a execução caso a qualidade das soluções não aumente depois de
determinado número de gerações. Assim, o AG retorna a saída, que pode ser o melhor indivíduo,
a população final, ou outra forma customizada de mostrar os resultados.

---

## Página 24

Capítulo 2. Revisão Bibliográfica
É importante lembrar que o comportamento randômico pode causar a geração de
indivíduos duplicados e/ou inválidos. Os primeiros não são desejados pois reduzem a diversidade
da próxima população se forem escolhidos e os últimos não podem representar uma solução no
contexto do problema. Por exemplo, o problema da mochila, um indivíduo inválido é aquele em
que a soma dos pesos dos itens excede a capacidade da mochila. Logo, durante a concepção do
AG, o arquiteto terá que projetar restrições para contornar a geração desses indivíduos. Para
as duplicatas, é necessário verificar se uma solução vinda das operações genéticas já existe na
população atual, descarta-se a primeira. Os indivíduos inválidos podem ser tratados (1) com
penalização durante a avaliação, (2) criando uma função de reparação, que analisa o indivíduo
formado a cada operação genética e tenta corrigi-lo (também aplicável a duplicatas), ou (3) com
uma representação que elimine a possibilidade de cromossomos inadequados.
Por fim, o AG foi criado para resolver problemas de objetivo único, mas há formas
de direcioná-los para lidar com problemas multiobjetivo. Gaspar-Cunha, Takahashi e Antunes
(2012) explica que essas formas são (1) tornar a função de fitness uma soma ponderada de
2 ou mais funções objetivo ou (2) manter apenas um objetivo como função objetivo e tratar
todos os outros como restrições. No entanto, o autor questiona essa abordagem, explicando
que solucionar problemas multiobjetivo na prática geralmente se refere a tomar decisões para
priorizar ou equilibrar objetivos. Sendo assim, esses formatos dependem de escolhas adequadas e
possivelmente vão omitir informação por fornecer uma única solução como saída. Essas e outras
constatações foram base para o desenvolvimento dos Algoritmos Evolutivos Multi-Objetivo
(Multi-Objective Evolutionary Algorithms - MOEA) e posteriormente o NSGA-II.
2.2.2
Non-dominated Sorting Genetic Algorithm II
O NSGA-II (DEB et al., 2002) é um extensão do AG clássico e baseia-se na teoria
de otimização multiobjetivo. O foco do NSGA-II não é mais encontrar uma única solução de
qualidade, mas um conjunto de soluções de alta qualidade, conhecido como conjunto Paretoótimo ou fronteira Pareto-ótima. As soluções desse conjunto devem apresentar uma relação de
não-dominância mútua (isso será explicado nos próximos parágrafos) e estar suficientemente
distribuídas para representar o conflito entre as funções objetivo. Esse algoritmo ainda segue
de forma geral o mesmo processo de um AG tradicional, mas com diferenças para aderir essas
características. Nos próximos parágrafos essas ideias serão aprofundadas.
O processo do NSGA-II segue um padrão um pouco diferente do AG, mas o primeiro tem
conceitos repetidos do segundo. Inicializa-se uma população aleatória de tamanho 𝑁e, enquanto
um critério de parada não for atingido, repete-se o ciclo: (1) Aplicar as operações de seleção,
cruzamento e mutação em toda a população para formar uma nova população de igual tamanho,
(2) unir a população nova com a atual formando um conjunto 𝑃de tamanho 2𝑁e (3) selecionar
dos 𝑁melhores indivíduos para compor a próxima geração.
Antes de explicar a fronteira de Pareto, é preciso explicar o conceito de dominância.

---

## Página 25

Capítulo 2. Revisão Bibliográfica
Assumindo uma função multiobjetivo de minimização 𝑓(𝑥) representada por um vetor de funções
𝑓(𝑥) = [ 𝑓1(𝑥), 𝑓2(𝑥), ..., 𝑓𝑛(𝑥)], é possível representar um vetor de objetivos para um indivíduo
X como 𝑓(𝑋) = [ 𝑓1(𝑋), 𝑓2(𝑋), ..., 𝑓𝑛(𝑋)]. Então, diz-se que um indivíduo 𝑎tem uma relação
de dominância para um indivíduo 𝑏se para toda função 𝑓𝑖∈𝑓, em que 𝑓𝑖(𝑎) ≤𝑓𝑖(𝑏) com
𝑓(𝑎) ≠𝑓(𝑏). Em palavras simples, (1) se 𝑎é melhor ou igualmente bom a 𝑏para cada objetivo
do problema e (2) 𝑎é melhor em pelo menos um objetivo em relação a 𝑏, então 𝑎domina 𝑏.
Um conjunto Pareto, pode ser definido então por um grupo de indivíduos não dominantes entre
si (mas que dominam os outros indivíduos que não fazem parte do pareto). A partir disso, são
precisos outros dois conceitos para compreender o processo do NSGA-II para avaliar a população:
(1) o índice de ordenação e (2) o indicador de aglomeração (Crowding Distance).
O primeiro hierarquiza a população em níveis. Há várias definições para esse índice
e as principais são descritas por Fonseca, Fleming et al. (1993), Srinivas e Deb (1994), Deb
et al. (2002). Para os autores, é possível afirmar que se um individuo 𝑎domina um indivíduo
𝑏então o índice 𝐼(𝑎) de 𝑎é menor que o índice 𝐼(𝑏) de 𝑏. O índice de valor 0 representa a
fronteira em que os indivíduos são não-dominantes entre si e dominam todos os outros indivíduos
(também conhecidos como soluções eficientes). O segundo conceito atua internamente em cada
nível e mensura o quão distante um indivíduo está em relação aos seus vizinhos. Ele se baseia
na ideia de que deve haver uma distribuição adequada nas fronteiras de modo a melhorar a
diversidade das soluções e a representação da curva de Pareto. É definido que os indivíduos que
melhor representam a fronteira de Pareto são aqueles que estão mais distantes uns dos outros,
pois isso evita aglomerações de indivíduos. Esse cálculo também pode ser definido de várias
formas (ROSENMAN; GERO, 1985; DEB et al., 2002; GASPAR-CUNHA; COVAS, 2004) e
é representado pelo símbolo 𝛿. A Figura 2 representa as fronteiras de pareto. É possível ver 3
frentes de pareto, P1 (verde), P2 (vermelho) e P3 (azul) de soluções não dominantes entre si.
Comparando os conjuntos, todos os elementos de P1 estabelecem uma relação de dominância
para P2 e P3 simultaneamente, nesse caso, sendo o conjunto pareto-ótimo. P2 domina P3 mas é
dominado por P1, enquanto os elementos de P3 não dominam ninguém. Assim, pode ser definida
a função 𝑅de ranqueamento de indivíduos que terá o papel de função de aptidão.

---

## Página 26

Capítulo 2. Revisão Bibliográfica
Figura 2 – Exemplo de um problema de otimização com dois objetivos ( 𝑓1 e 𝑓2) contendo três
frentes de Pareto
Fonte: Elaborada pelo autor
Em termos matemáticos, dado um conjunto 𝑃de soluções do espaço de busca, a função
𝑅compara os indivíduos dois a dois. Para cada 𝑃𝑖e 𝑃𝑗em que 𝑖≠𝑗, se 𝐼(𝑃𝑖) < 𝐼(𝑃𝑗),
então 𝑅(𝑃𝑖) < 𝑅(𝑃𝑗)2. Caso 𝐼(𝑃𝑖) = 𝐼(𝑃𝑗), deve-se avaliar a métrica de aglomeração: se
𝛿(𝑃𝑖) > 𝛿(𝑃𝑗) então 𝑅(𝑃𝑖) < 𝑅(𝑃𝑗)3. Na rara situação de empate em ambos os critérios
(𝐼(𝑃𝑖) = 𝐼(𝑃𝑗) e 𝛿(𝑃𝑖) = 𝛿(𝑃𝑗)), faz-se um sorteio para definir qual solução prevalece. Assim, é
possível definir a função de seleção4 do NSGA-II como a escolha dos 𝑛indivíduos que estão nas
𝑛primeiras posições do ranqueamento para formar a próxima geração.
2.3
Trabalhos Correlatos
Vários autores já realizaram trabalhos computacionais no contexto do TRNDP. A pesquisa
de Owais (2025) é o estado de arte atual da revisão do TRNDP, mostrando marcos de evolução
de abordagens na área. Esse estudo mostrou que as soluções migraram de modelos analíticos
para a utilização de meta-heurísticas avançadas mostrando que métodos não ótimos se tornaram
amplamente utilizados por serem mais viáveis. Além disso, é perceptível a tendência de considerar
a heterogeneidade da frota e demanda elástica nos modelos nas últimas 2 décadas.
Nesse cenário, é importante diferenciar os conceitos de demanda elástica e demanda
variável (ou dinâmica, flutuante). A primeira parte da ideia de que os usuários negligenciam o
transporte público devido à má qualidade do serviço e priorizam outros modos de transporte
(como transporte por aplicativo e transportes individuais), evento conhecido como evasão modal.
A segunda diz respeito à variabilidade temporal da demanda, isto é, as diferenças de volume de
usuários conforme cada período do dia (picos e vales). Mesmo com a evolução, os próximos
Quanto menor o ranking, melhor a solução.
Quanto maior o "isolamento", mais importante.
Tal qual o AG convencional.

---

## Página 27

Capítulo 2. Revisão Bibliográfica
parágrafos mostram que há poucos estudos focados na combinação de aplicação de algoritmos
multiobjetivo e cenários de demanda variável, utilizando o tamanho do ônibus como variável de
decisão.
Há trabalhos que incluem partes dessa combinação. Em sua pesquisa, Dell’Olio, Ibeas e
Ruisánchez (2012) otimizam o tamanho do ônibus da frota e os headways (tempo de espera entre
um ônibus e outro em determinado ponto de parada de uma linha) para minimizar custos e mostra
que a configuração ótima acontece em frotas heterogêneas, mas utiliza um modelo heurístico de
objetivo único. A pesquisa de Ibeas et al. (2014) é uma continuação direta do trabalho anterior,
dessa vez considerando a elasticidade da demanda.
Outros trabalhos utilizam abordagens meta-heurísticas para minimizar custo e desconforto
mas restringem o escopo à frota homogênea. Exemplos são a obra de Park et al. (2022), que foca
na alocação das linhas proporcional à necessidade de cada zona urbana, e a pesquisa de Almasi et
al. (2021), que otimiza custo e qualidade do serviço utilizando o NSGA-II, considera a demanda
elástica e trabalha a integração multimodal (ônibus e metrô), mas restringe o contexto à apenas
um modelo de ônibus. Já Liu et al. (2021), por sua vez, utilizaram um Algoritmo Genético focado
no dimensionamento de frota considerando múltiplos tipos de veículos e a demanda flutuante,
mas minimiza custos de usuário e de operador de maneira sequencial e repetitiva com um AG
mono-objetivo.
Avanços recentes mostram trabalhos que incorporaram a heterogeneidade de frota à
variação temporal de demanda para buscar múltiplas soluções eficientes. Morales et al. (2018)
aplicam um um modelo multiobjetivo usando o algoritmo MOCell (NEBRO et al., 2009) e
apresentam uma redução de 26% dos custos sem que haja degradação na qualidade do serviço.
Recentemente, Lin et al. (2023) consolidaram o uso do NSGA-II para o MVT-VSP, objetivando
a satisfação do passageiro (conforto) e o lucro da operadora em um modelo bi-nível aplicado
a grandes metrópoles chinesas. Os autores concluíram que a introdução de frotas mistas com
veículos menores nos horários de vale foi capaz de reduzir substancialmente os custos operacionais
(combustível e depreciação) sem penalizar os passageiros com tempos de espera longos, validando
a eficácia da otimização multiobjetivo para esse conflito.
Os trabalhos anteriores mostram princípios e metodologias concretos no contexto de
computação e modelagem multiobjetivo aplicada à demanda dinâmica no transporte público.
Seguindo essa linha de progresso, realizamos um estudo de caso das linhas de Belo Horizonte
utilizando a capacidade do ônibus como variável de decisão para avaliar o trade-off entre custo e
qualidade. Assim o trabalho oferece evidências empíricas nesse âmbito de pesquisa.

---

## Página 28

27
Metodologia
Este capítulo detalha a modelagem multiobjetivo proposta para lidar com a configuração
de frotas heterogêneas, fundamentando inicialmente as premissas adotadas no modelo. Em
seguida, a formulação matemática das funções de custo operacional e de desconforto são
descritas, bem como as restrições lógicas aplicadas. Por fim, são apresentadas a arquitetura
de implementação computacional e o processo de mineração e tratamento dos dados reais que
embasarão os experimentos.
3.1
Premissas
Antes de apresentarmos como estamos modelando o problema precisamos apresentar
algumas premissas que guiaram nossas escolhas durante a etapa de modelagem. A fim de definir
o escopo e viabilizar o modelo, as seguintes premissas são estabelecidas:
1. Desconsidera-se limitações espaciais que possam impedir o deslocamento dos veículos, ou
seja, assume-se que qualquer um dos veículos pode trafegar pelas vias das linhas escolhidas;
2. Desconsidera-se a variação de velocidade dos veículos pelo trajeto e assume-se um headway
constante baseado na hora de saída da viagem atual e da próxima viagem. Nossa justificativa
nesse ponto é que os horários de início e término da linha já estão pré-fixados;
3. Desconsidera-se limitação de frota, ou seja, sempre haverá veículos disponíveis, independente da categoria;
4. Desconsidera-se custos envolvidos na troca de veículos entre viagens, por exemplo,
deslocamentos entre a garagem e a origem da viagem.
5. Os usuários que não conseguem embarcar por falta de capacidade do veículo não desistem
das viagens e esperam para entrar no primeiro ônibus não lotado que aparecer;

---

## Página 29

Capítulo 3. Metodologia
6. Os usuários preferem sempre sentar ao permanecer em pé, de forma que não haverão ao
mesmo tempo assentos livres e pessoas em pé.
3.2
Modelagem
Para modelar o problema, define-se que 𝑉= {𝑣1, . . . , 𝑣𝑛} é a sequência de viagens de
uma linha em um dia típico1, 𝑇= {Mini, Convencional, Padron, Articulado} guarda os tipos de
veículos disponíveis e 𝑥𝑣∈𝑇é a variável de decisão que representa o tipo de veículo alocado
para a viagem 𝑣∈𝑉. Forma-se então um vetor de decisão 𝑋= [𝑥1, . . . , 𝑥𝑛] que representa a
designação dos veículos para as 𝑛viagens de um dia típico de serviço. Assim, assume-se uma
representação inteira para o cromossomo (Mini = 1, Convencional = 2, Padron = 3, Articulado =
4)2. A Figura 3 ilustra o cromossomo, mostrando que para cada viagem, há um ônibus alocado.
Ainda, para cada 𝑡∈𝑇, existe um 𝐴𝑡que representa o número de assentos e um 𝐶𝑡que representa
a capacidade total3 do veículo 𝑡.
Figura 3 – Ilustração do cromossomo representando cada indivíduo da população
Para orientar a busca pela solução mais adequada foi construída uma função de minimização 𝑓= 𝑓1, 𝑓2 em que, para dada solução 𝑋, 𝑓1(𝑋) visa minimizar os custos operacionais e 𝑓2(𝑋)
minimiza o índice de minutos-passageiro percebidos. Nos próximos parágrafos, desmembramos
as duas funções.
Para focar a otimização no que realmente diferencia os veículos, a função 𝑓1 desconsidera
os custos institucionais (como infraestrutura de garagens, tributos, despesas administrativas e
taxas ambientas fixas) que foram removidos da equação por serem invariáveis ao tipo de ônibus
escolhido. Custos fixos de capital, como a depreciação do chassi e a remuneração de capital,
ocorrem de forma contínua independente do veículo ter sido selecionado pelo algoritmo para
uma viagem específica. Para o custo de tripulação, dado que não estamos trabalhando com o
problema de alocação de tripulação, assumimos que é invariável em relação ao tipo de ônibus e
não é influenciado pelas trocas. Isso foi decidido para focar o escopo do trabalho.
Cada linha tem uma sequência de viagens diferente. A construção do dia típico é explicada na seção 3.4
A caracterização dos tipos de veículos pode ser vista na seção 3.4
Capacidade total = Assentos disponíveis + número limite de pessoas em pé.

---

## Página 30

Capítulo 3. Metodologia
Assim, O cálculo do modelo considera exclusivamente o Custo Variável por quilômetro
(𝐶𝑉𝑘𝑚), dependente do tipo de veículo 𝑥𝑣. Sendo 𝐷𝐿a distância da linha, a função 𝑓1 (Equação 1)
soma o custo operacional das 𝑛viagens do dia típico.
𝑓1(𝑋) =
𝑛
∑︁
𝑣=1
 𝐶𝑉𝑘𝑚(𝑥𝑣) · 𝐷𝐿

(1)
O 𝐶𝑉𝑘𝑚isola as despesas sensíveis ao tamanho do veículo: combustível, lubrificantes,
aditivo ARLA 32, desgaste de pneus e manutenção. Os cálculos para adquirir cada um desses
parâmetros são detalhados na seção 3.4, assim como a evidência de que as despesas diminuem
conforme o tamanho (Tabela 3). Matematicamente, para cada modelo 𝑥𝑣, ele é definido como o
somatório dos cinco componentes de gasto, conforme a Equação 2.
𝐶𝑉𝑘𝑚(𝑥𝑣) = 𝐶𝑐𝑜𝑚𝑏(𝑥𝑣) + 𝐶𝑙𝑢𝑏(𝑥𝑣) + 𝐶𝑎𝑟𝑙𝑎(𝑥𝑣) + 𝐶𝑝𝑛𝑒𝑢(𝑥𝑣) + 𝐶𝑚𝑎𝑛(𝑥𝑣)
(2)
em que:
- 𝐶𝑐𝑜𝑚𝑏(𝑥𝑣) é o custo de consumo de óleo diesel;
- 𝐶𝑙𝑢𝑏(𝑥𝑣) é o custo de óleos lubrificantes;
- 𝐶𝑎𝑟𝑙𝑎(𝑥𝑣) é o custo de consumo de aditivo ARLA 32;
- 𝐶𝑝𝑛𝑒𝑢(𝑥𝑣) é o custo com desgaste da rodagem (pneus e recapagens);
- 𝐶𝑚𝑎𝑛(𝑥𝑣) é o custo atrelado a peças, acessórios e manutenção.
Para definir 𝑓2, considera-se uma viagem 𝑣com 𝑖paradas em que 𝑖∈[1, 𝑘]. Importante:
Note que o intervalo começa em 1 e inclui 𝑘, ou seja, o ponto 1 é o ponto inicial e o ponto
𝑘é o ponto final, com um total de 𝑘paradas. Isso foi uma decisão de projeto pois alguns
cálculos do modelo requerem resultados anteriores. Assim, a viagem de índice 0 é reservada para
inicialização de variáveis (processo visível nas restrições na Equação 13) e pode ser interpretada
como o momento antes do ônibus chegar ao ponto de partida da viagem.
A função 𝑓2 (Equação 3) minimiza o total de minutos-passageiro percebidos, somando
três componentes de tempo para cada trecho 𝑖de cada viagem 𝑣: (1) o tempo para os passageiros
que viajam sentados (𝑇𝑆𝑣,𝑖), (2) o tempo penalizado para os que viajam em pé (𝑇𝑃𝑣,𝑖), e (3) o
tempo dos passageiros que não conseguiram embarcar por falta de espaço no veículo (𝑇𝐸𝑣,𝑖),
penalizado pelo valor 3,5 (SADRANI; TIRACHINI; ANTONIOU, 2022). O multiplicador de
aglomeração 𝑊é formulado com base em Batarce, Muñoz e Ortúzar (2016) e calculado ponto a
ponto.

---

## Página 31

Capítulo 3. Metodologia
𝑓2(𝑋) =
𝑛
∑︁
𝑣=1
𝑘−1
∑︁
𝑖=1

𝑇𝑆𝑣,𝑖+ 𝑇𝑃𝑣,𝑖+ 3, 5 · 𝑇𝐸𝑣,𝑖

(3)
em que:
- 𝑇𝑆𝑣,𝑖é o tempo total percebido entre os pontos 𝑖e 𝑖+ 1 pelos passageiros sentados;
- 𝑇𝑃𝑣,𝑖é o tempo total percebido (com penalização aplicada) pelos passageiros em pé entre
os pontos 𝑖e 𝑖+ 1;
- 𝑇𝐸𝑣,𝑖é o tempo total de espera dos passageiros excedentes entre no ponto 𝑖.
O valor de 𝑇𝑆𝑣,𝑖(Equação 4) é calculado pelo tempo de viagem do trecho multiplicado
pelo menor valor entre (1) o número de passageiros a bordo entre os pontos 𝑖e 𝑖+ 1 e (2) o
número total de assentos do veículo. Calcula-se 𝑇𝑃𝑣,𝑖(Equação 5) como o produto entre o tempo
de viagem do trecho, o multiplicador de penalidade e a quantidade de passageiros em pé, que é
representada pela diferença positiva entre o número de passageiros a bordo e os assentos. Por
fim, 𝑇𝐸𝑣,𝑖é definido na Equação 6 como o headway até a próxima viagem multiplicado pelo
número de passageiros que não conseguiram embarcar.
𝑇𝑆𝑣,𝑖= 𝑇𝑣,𝑖· min(𝑃𝑣,𝑖, 𝐴𝑥𝑣)
(4)
𝑇𝑃𝑣,𝑖= 𝑇𝑣,𝑖· 𝑊𝑣,𝑖· max(0, 𝑃𝑣,𝑖−𝐴𝑥𝑣)
(5)
𝑇𝐸𝑣,𝑖= 𝐻𝑣,𝑖· 𝑆𝑣,𝑖
(6)
em que:
- 𝑇𝑣,𝑖é o tempo de viagem do ponto atual 𝑖até o ponto 𝑖+ 1. Sua definição é explicada na
seção 3.4;
- 𝑃𝑣,𝑖é o número real de passageiros a bordo imediatamente após a saída do ponto 𝑖;
- 𝐴𝑥𝑣é o número total de assentos do veículo 𝑥𝑣;
- 𝑊𝑣,𝑖é o multiplicador de penalidade de desconforto devido à aglomeração;
- 𝐻𝑣é o headway (em minutos) até a chegada do ônibus da próxima viagem 𝑣+ 1;
- 𝑆𝑣,𝑖é a sobra atualizada de passageiros que não conseguiram embarcar no ponto 𝑖.
O tempo 𝐻𝑣é definido a partir da tabela de horários da linha e é a diferença entre o
horário de saída da próxima viagem para o horário de saída da viagem atual. Para o cálculo das
outras variáveis, os seguintes desdobramentos matemáticos são realizados para cada viagem
sequencialmente. Primeiramente, define-se o cálculo da lotação nominal na Equação 7, que soma

---

## Página 32

Capítulo 3. Metodologia
os passageiros já a bordo, vindos da viagem anterior, com os novos embarques e a sobra de
passageiros da viagem anterior, subtraindo os desembarques.
𝐿𝑣,𝑖= 𝑃𝑣,𝑖−1 + 𝐸𝑣,𝑖−𝐷𝑣,𝑖+ 𝑆𝑣−1,𝑖
(7)
em que:
- 𝐿𝑣,𝑖é a lotação nominal no ponto 𝑖;
- 𝑃𝑣,𝑖−1 é o número de passageiros a bordo na viagem 𝑣imediatamente antes de chegar ao
ponto 𝑖;
- 𝐸𝑣,𝑖é o número base de embarques base no ponto 𝑖, sem considerar a sobra de viagens
anteriores;
- 𝐷𝑣,𝑖é o número de desembarques no ponto 𝑖;
- 𝑆𝑣−1,𝑖é o número de passageiros da sobra da viagem anterior 𝑣−1 no ponto 𝑖.
A quantidade de passageiros que desembarcam (𝐷𝑣,𝑖) é definida a partir de uma taxa
𝛼𝑖. A explicação para inferência dessa taxa é explicada na seção 3.4. Dessa forma, a variável é
definida pela Equação 8:
𝐷𝑣,𝑖= 𝑃𝑣,𝑖−1 · 𝛼𝑖
(8)
em que:
- 𝛼𝑖é a taxa média histórica de desembarque no ponto 𝑖. 𝛼𝑖∈[0, 1] e 𝛼𝑖∈R
Para simplificar a escrita das funções e facilitar a implementação, a sobra real de
passageiros e o número efetivo de passageiros a bordo são modelados usando funções de máximo
e mínimo. A sobra é o número de passageiros que excedem a capacidade do veículo (Equação 9),
definida como o máximo entre zero (0) e a diferença entre a lotação nominal e a capacidade do
ônibus. Os passageiros efetivamente a bordo (Equação 10) são limitados à capacidade máxima e
são calculados como o mínimo entre a lotação nominal e a capacidade do veículo:
𝑆𝑣,𝑖= max(0, 𝐿𝑣,𝑖−𝐶𝑥𝑣)
(9)
𝑃𝑣,𝑖= min(𝐿𝑣,𝑖, 𝐶𝑥𝑣)
(10)
Com base na fundamentação teórica de Batarce, Muñoz e Ortúzar (2016), o multiplicador de
aglomeração 𝑊𝑣,𝑖é calculado como uma função linear da densidade (Equação 11).
𝑊𝑣,𝑖= 1.0 + 0.25 · 𝜌𝑣,𝑖
(11)

---

## Página 33

Capítulo 3. Metodologia
em que 𝜌𝑣,𝑖é a densidade de passageiros em pé medida pelo máximo entre (1) zero e (2) a
diferença entre passageiros a bordo e número de assentos, dividido pela área útil do veículo.
Cálculo mostrado na Equação 12.
𝜌𝑣,𝑖= max(0, 𝑃𝑣,𝑖−𝐴𝑥𝑣)
𝑈𝑥𝑣
(12)
em que:
- 𝜌𝑣,𝑖é a densidade de passageiros em pé (pass/𝑚2);
- 𝑈𝑥𝑣é a área útil do veículo 𝑥𝑣.
Para garantir a coesão lógica da simulação, estabelecem-se as condições a seguir para o
início e o fim do trajeto de cada veículo.


𝑃𝑣,0 = 0
O veículo está vazio antes do ponto inicial (quando 𝑖= 1)
𝑆𝑣,0 = 0
Não há sobra acumulada antes do ponto inicial
𝐷𝑣,1 = 0
Não ocorrem desembarques no primeiro ponto
𝐸𝑣,𝑘= 0
Não ocorrem novos embarques no último ponto
𝐷𝑣,𝑘= 𝑃𝑣,𝑘−1
Esvaziamento obrigatório no último ponto
𝑇𝑣,𝑘= 0
Como não há uma viagem 𝑘+ 1, 𝑇𝑣,𝑘recebe valor 0
(13)
3.2.1
Restrições
As restrições estabelecidas são:


𝑃𝑣,0 =


𝐸𝑣,0
se 𝐸𝑣,0 ≤𝐶𝑣𝑥
𝐶𝑣𝑥
caso contrário
𝐷𝑣,0 = 0
𝐷𝑣,𝑘= 𝑃𝑣,𝑘−1
(14)
3.3
Implementação
Para a execução dos experimentos e validação do modelo, será desenvolvido um ambiente
com a linguagem de programação Python. O tratamento e processamento dos dados brutos será
feito com auxílio da biblioteca pandas. Para a aplicação do NSGA-II, será utilizado o framework
pymoo (BLANK; DEB, 2020), uma biblioteca especializada em otimização multiobjetivo. O
pymoo implementa o NSGA-II de forma a facilitar a customização dos problemas e facilitar a
implementação.

---

## Página 34

Capítulo 3. Metodologia
Figura 4 – Exemplo de mutação adaptada para o problema
Fonte: Elaborada pelo autor
Para a implementação do problema, há duas opções de classes no framework, Problem
e ElementwiseProblem. A primeira é a classe padrão e utiliza cálculos vetorizados para a
avaliação da população inteira de uma vez só, o que é inviável para problemas sequencias como
este, pois os cálculos de lotação atual dependem dos anteriores. A segunda permite a avaliação
solução a solução (e portanto, computação paralela), então criaremos uma classe customizada
herdada dela. Também, foram implementadas classes customizadas para a geração de população
inicial (Sampling), cruzamento (Crossover), mutação (Mutation) e eliminação de duplicatas
(ElementwiseDuplicateElimination).
Para os operadores genéticos, planejamos utilizar o cruzamento de dois pontos e a
mutação aleatória. A Figura 4 mostra um processo exemplo para a mutação com um indivíduo
fictício formado por 10 viagens. Na terceira viagem, havia um miniônibus (1) que foi substituído
por um ônibus convencional (2) e na décima viagem, o ônibus articulado (4) foi substituído pelo
miniônibus (1).
O indivíduo será definido na classe Sampling e foi implementado como um vetor de
inteiros restritos ao intervalo [0,3]. Dentro da classe do problema será implementada a função de
avaliação que calcula os valores de Custo ( 𝑓1) e Desconforto ( 𝑓2) para os indivíduos.
Visando a otimização da execução, a arquitetura de dados foi pensada baseando-se em
pré-processamento. Como o custo variável de cada modelo é fixo por quilômetro, é possível
computar de antemão o custo da viagem para cada modelo de acordo com a distância da linha,
formando um vetor simples por linha. Planejamos salvar isso em uma estrutura de dados que
também fornecerá os parâmetros invariáveis da simulação, tais como a capacidade física dos
veículos (𝐶𝑡e 𝐴𝑡), os tempos médios por trecho e as taxas históricas de desembarque 𝛼𝑖. Dessa
forma, durante o processo no pymoo, a avaliação do problema apenas realizará consultas em tempo
constante a essa estrutura para encontrar o valor de 𝑓1, reduzindo processamento computacional.
Os valores dos hiperparâmetros envolvidos no problema, tais como tamanho da população,
critério de parada (que será o limite máximo de gerações) e taxas e índices do cruzamento
e mutação ainda serão definidos com experimentação empírica. Assim, o processo consistirá

---

## Página 35

Capítulo 3. Metodologia
em chamar a interface minimize do framework, que receberá a instância do problema (classes
customizadas), o algoritmo parametrizado, e executará a otimização. Se tudo ocorrer bem, deve
ser retornado o conjunto e a fronteira de Pareto.
3.4
Dados
Com o fim de validar o modelo em um cenário real, foram adquiridos dados reais do
transporte público do município de Belo Horizonte (MG). A cidade foi escolhida pela vasta
quantidade de informação atualizada disponível publicamente. Foi feito um cruzamento de
informações de várias fontes para mapear e inferir os dados necessários a fim de construir a
estrutura de parâmetros de entrada para o modelo. Os próximos parágrafos apresentam as fontes,
o mapeamento dos dados adquiridos, a construção dos dados inferidos e caracterização dos tipos
de ônibus (Tabela 1) e linhas escolhidas (Quadro 2).
Os parâmetros adquiridos diretamente para modelar o cenário foram extraídos de três
fontes principais. Ressalta-se que devido à variação de publicação e atualização dos dados, há
diferença temporal entre os mesmos, logo, o cenário base criado para a simulação terá teor
sintético (e foram escolhidos os conjuntos de dados mais recentes para cada). Em primeiro lugar,
(1) dados históricos de subidas e descidas4, (2) dados estimados de embarque5, (3) as informações
geoespaciais das linhas (extensão e pontos de parada)6, (4) as características físicas da frota do
sistema todo (área útil e número de assentos)7 e (5) os tempos de viagem8 foram adquiridos por
meio do Portal de Dados Abertos da Prefeitura de Belo Horizonte (PBH)9. Em segundo lugar, os
coeficientes operacionais e custos de capital (depreciação, combustível e salários) baseiam-se
no Relatório Final de Custos homologado de 2022 10 e em Informações Técnicas recentes (IT
005/2025) 11. Esses documentos também proporcionaram os limites regulatórios de conforto
(densidade máxima de passageiros). A partir dessas bases, foi possível inferir para cada linha
e ponto de parada a demanda de passageiros e a lotação interna. Os procedimentos feitos para
inferir esses dados são explicados a seguir.
Para o número de embarques e desembarques, há uma limitação, conhecida na literatura,
que é a escassez de dados de desembarque nos sistemas de transporte público (PELLETIER;
TRÉPANIER; MORENCY, 2011). Os sistemas geralmente utilizam um sistema de catracas e
cartões eletrônicos que facilitam a contagem de embarques, mas não permitem o entendimento
<https://dados.pbh.gov.br/dataset/dados-das-pesquisas-de-embarque-e-desembarque-de-passageiros-do-trans
porte-coletivo>
<https://dados.pbh.gov.br/dataset/estimativa-de-embarque-nos-pontos-de-parada>
<https://dados.pbh.gov.br/dataset/itinerario-transporte-coletivo>
<https://dados.pbh.gov.br/dataset/cadastro-de-frota-do-sistema-convencional>
<https://dados.pbh.gov.br/dataset/mapa-de-controle-operacional-mco-consolidado-a-partir-de-abril-de-202
2>
<https://dados.pbh.gov.br/>
10 <https://prefeitura.pbh.gov.br/sumob/custos-2022-stpcco>
11 <https://prefeitura.pbh.gov.br/sumob/maisonibus>

---

## Página 36

Capítulo 3. Metodologia
direto do comportamento de desembarque dos usuários. Isso pode ser contornado com pesquisas
de campo, em que são contabilizados de forma empírica e manual quantas pessoas entram e saem
no percurso de uma viagem. Belo Horizonte realizou pesquisas assim até 2018 e depois disso
passou a realizar estimações para conseguir apenas os dados de embarques. Ambos conjuntos
(pesquisas e estimativas) mostram as informações ponto a ponto, mas o primeiro conjunto mostra
o comportamento (subidas e descidas) sequencial de cada viagem enquanto o segundo mostra
o volume total de subidas em intervalos de uma hora. Por causa dessas diferenças, optou-se
por seguir as seguintes medidas: Primeiro, a demanda agrupada (embarques) das estimativas
foi distribuída, proporcionalmente ao headway, pelas viagens de cada hora, formando-se uma
sequência de embarques por ponto. Em segundo, dos dados de pesquisa (2018 para trás), foi
extraída uma taxa de desembarque média por ponto para identificar o comportamento dos usuários,
assumindo que esse comportamento não mudou drasticamente com o passar dos anos. Essa
taxa será usada durante a execução da otimização para determinar o número de desembarques
ponto a ponto. Esse processo é feito para com valores médios considerando dias úteis, sábados e
domingos. Assim, pudemos estimar quantos passageiros sobem e quantos descem em cada ponto
𝑖de uma determinada linha para cada dia típico (útil, sábado e domingo), o que nos permite
determinar o número de passageiros presentes no veículo e, dessa forma, estimar métricas de
conforto dos indivíduos.
A Tabela 1 detalha a característica da frota definida neste estudo. Foram escolhidos 4
padrões de ônibus para a experimentação, que são (do menor para o maior): miniônibus, convencional, padron e articulado. Esses tipos são classificações feitas pela ABNT (ASSOCIAÇÃO
BRASILEIRA DE NORMAS TÉCNICAS, 2011) e cada um abrange diferentes intervalos de
capacidade e número de assentos, dentre outras características. Além disso, a área útil interna
também varia de acordo com o layout interno do veículo (disposição de portas, assentos, áreas
para cadeirantes, etc). Os dados de Cadastro de Frota12 (abril de 2025) identificam e caracterizam
cada veículo da frota e mostram que BH não padronizou chassis/carrocerias para cada classe.
Isso significa que dois ônibus de uma mesma classificação (por exemplo, padron) podem ter
características de capacidade diferentes no sistema de BH. Além disso, as planilhas fornecem os
dados para cada ônibus da frota do sistema, mas apenas a área útil e número de assentos. Por esses
motivos aplicou-se a seguinte inferência: Primeiramente, para cada uma das quatro classificações,
extraiu-se a moda de assentos e a média de área útil, definindo assim um perfil padrão. Em
seguida, a capacidade máxima de pessoas em pé foi calculada pelo produto (arredondado para
baixo) entre a área útil e a densidade máxima legal de passageiros em pé. Esta última medida é
estipulada pelos regulamentos da prefeitura (sendo 4 pass/𝑚2 quadrado para o miniônibus e 5
pass/𝑚2 para os demais). Então calcula-se a lotação máxima de cada ônibus como a soma entre
os assentos e o número máximo de passageiros em pé.
12 <https://dados.pbh.gov.br/dataset/cadastro-de-frota-do-sistema-convencional>

---

## Página 37

Capítulo 3. Metodologia
Tabela 1 – Matriz de Características Físicas da Frota
Modelo (𝑥𝑣)
Assentos (𝐴𝑥𝑣)
Capacidade em Pé
Lotação Máxima (𝐶𝑥𝑣)
Área Útil (𝑈𝑥𝑣)
Miniônibus
16
4,01 𝑚2
Convencional
34
6,87 𝑚2
Padron
49
9,88 𝑚2
Articulado
78
15,64 𝑚2
Fonte: Elaborada pelo autor
Para a simulação, foram selecionadas três linhas do sistema de Belo Horizonte. O objetivo
foi escolher linhas com perfis de demanda e de trajeto diferentes para testar diferentes contextos
operacionais. As linhas escolhidas estão caracterizadas no Quadro 2.
Quadro 2 – Caracterização topológica e operacional das linhas selecionadas
Linha
Perfil
Extensão
Tempo médio
Paradas
Demanda diária média
Alimentadora
19,5 km
∼56 min
2.721
5503A
Radial
26,3 km
∼71 min
3.640
Circular
39,2 km
∼85 min
5.051
Fonte: Elaborada pelo autor
O "Perfil"de cada linha indica o seu papel funcional na rede de transporte da cidade:
- A linha 815 atua como Alimentadora, conectando ruas locais de um bairro periférico a
uma Estação de Integração (Estação São Gabriel). Por ter essa função capilar, possui o
trajeto mais curto (19,5 km) e o menor tempo de viagem, mas concentra uma altíssima
densidade de paradas (60 no total).
- A linha 5503A possui perfil Radial, fazendo a ligação direta entre uma região de origem
(bairro Goiânia) e o centro da cidade, sem a obrigatoriedade de transbordo em estações.
- A linha 64 opera com perfil Circular (ou troncal), cruzando grandes distâncias da
cidade e conectando importantes polos atratores de viagem (Estação Venda Nova à
região da Assembleia). É a rota com maior extensão (39,2 km), maior tempo de ciclo e,
consequentemente, concentra o maior volume de demanda diária (5.051 passageiros).
A demanda diária nesse contexto é o número médio de embarques diários pela linha.
Calculada a partir dos dados estimados de maio de 2024. O tempo médio é a duração média de um
percurso inteiro da viagem, correspondente aos registros operacionais de setembro de 2025. Por
fim, a extensão corresponde à distância do percurso da linha. As três rotas podem ser visualizados
na Figura 5. Nele é possível ver a linha 64 (Azul), a linha 5503A (Amarelo) e a linha 815 (Verde).

---

## Página 38

Capítulo 3. Metodologia
Figura 5 – Mapa com as 3 linhas selecionadas
Fonte: Elaborada pelo autor
Os círculos coloridos são os pontos de parada da linha. Os marcadores vermelhos com ícone de
ônibus representam os pontos de início e fim das linhas. A linha pontilhada representa os limites
do município de Belo Horizonte.
Ainda sobre os dados operacionais, a simulação do índice de desconforto exige o
conhecimento do tempo de viagem entre cada par de pontos consecutivos (𝑇𝑣,𝑖). Uma vez que
os registros do Mapa de Controle Operacional (MCO) fornecem o tempo total consolidado
do percurso, foi feita uma distribuição baseada nas distâncias de cada ponto. O valor de cada
segmento foi calculado a partir das coordenadas dos pontos de parada13. Cada trecho então
recebe o valor de tempo proporcional à distância em relação ao tempo e distâncias totais. Essa
inferência assume uma velocidade operacional invariável e garante que o modelo matemático
seja alimentado com tempos ponto a ponto.
Por fim, para alimentar a primeira função objetivo ( 𝑓1), os coeficientes operacionais
da frota foram extraídos das planilhas oficiais de remuneração do município. O custo variável
13 <https://dados.pbh.gov.br/dataset/itinerario-transporte-coletivo>

---

## Página 39

Capítulo 3. Metodologia
é calculado por quilômetro rodado e incorpora os gastos com combustível (diesel), rodagem
(pneus) e manutenção, com valores atualizados pelos documentos de Informação Técnica da
SUMOB (IT 005/2025).
O gasto com combustível por quilômetro foi calculado por modelo como o produto do
preço médio por litro do óleo diesel com o coeficiente de consumo de cada padrão de ônibus.
Utilizamos o valor R$4, 614 por litro de diesel, apurado entre julho a novembro de 2025 (IT
005/2025). Para o consumo, ressalta-se que há diferença de valores para ônibus com e sem
climatização interna. Cálculos feitos sobre a planilha de Cadastro de Frota (que mostram se há
ou não climatização interna para cada elemento da frota) mostram que aproximadamente 75%
da frota tem ar-condicionado. O manual ANTP (ANTP, 2017) mostra os valores de referência
mínimos e máximos para ônibus sem climatização. Adaptamos os valores baseando-se em
D’Agosto, Gonçalves e Queiroz (2016), que comprova que os coeficientes aumentam em 33,83%
para veículos com ar14. A Tabela 2 mostra os valores de consumo e custo já adaptados e a relação
entre eles considerando o miniônibus como base. É possível ver que o articulado tem um custo de
combustível 2,5 vezes maior que o miniônibus, um aumento significativo que justifica a alocação
de veículos menores nos horários de vale.
Tabela 2 – Estimativa de consumo e custo de combustível por modelo
Modelo
Consumo estimado (L/km)
Custo de Combustível (R$/km)
Fator
Miniônibus
0,4015
R$ 1,8525
1,00x
Convencional
0,5485
R$ 2,5308
1,36x
Padron
0,7360
R$ 3,3959
1,83x
Articulado
1,0040
R$ 4,6325
2,50x
Fonte: Elaborada pelo autor com base nos manuais da ANTP adaptados e IT
SUMOB 005/2025.
Além do combustível, as demais despesas operacionais variáveis (𝐶𝑉𝑘𝑚) englobam
o consumo de lubrificantes, aditivo ARLA 32, desgaste de rodagem (pneus e recapagens) e
manutenção (peças e acessórios). Esses índices foram extraídos diretamente do Estudo de Custos
de 2022 e atualizados pela Informação Técnica 005/2025 da SUMOB. A Tabela 3 consolida
os valores finais por quilômetro rodado para os quatro modelos. Nela, é mostrado que o custo
variável por quilômetro rodado de um veículo Articulado (R$ 5,92) é aproximadamente 148%
maior que o de um Miniônibus (R$ 2,39).
14 Nota: A SUMOB aplica a mesma metodologia (no Estudo de Custos) para encontrar o consumo para veículos
com ar-condicionado, mas apenas para os padrões convencional, padron e articulado.

---

## Página 40

Capítulo 3. Metodologia
Tabela 3 – Custos Operacionais Variáveis (𝐶𝑉𝑘𝑚) por Modelo
Modelo
Combustível
Lub/ARLA
Rodagem
Manutenção
Total (𝐶𝑉𝑘𝑚)
Miniônibus
R$ 1,8525
R$ 0,0797
R$ 0,2053
R$ 0,2528
R$ 2,3903
Convencional
R$ 2,5308
R$ 0,1089
R$ 0,2136
R$ 0,3383
R$ 3,1916
Padron
R$ 3,3959
R$ 0,1462
R$ 0,2269
R$ 0,4493
R$ 4,2183
Articulado
R$ 4,6325
R$ 0,1994
R$ 0,3782
R$ 0,7185
R$ 5,9286
Fonte: Elaborada pelo autor com base nos dados da SUMOB (2025).

---

## Página 41

40
Resultados
Os resultados parciais alcançados até a data de entrega da prévia concentraram-se na
concepção do modelo matemático e ao extenso processo de mapeamento e inferência dos dados
reais que serão utilizados nos experimentos. Planejamos implementar e executar o modelo logo
ao entregar a prévia e apresentar resultados parciais do modelo durante a banca de prévia. O
cronograma (de abril de 2026) do projeto está na Figura 6 e a descrição das etapas está a seguir.
As etapas 4 e 5 serão executadas depois da entrega da prévia.
Figura 6 – Cronograma planejado para o projeto
Fonte: Elaborada pelo autor
- Etapa 1: Levantamento bibliográfico;
- Etapa 2: Levantamento das estratégias de otimização;
- Etapa 3: Escrita do texto;
- Etapa 4: Implementação dos modelos de otimização;

---

## Página 42

Capítulo 4. Resultados
- Etapa 5: Validação dos modelos;
- Etapa 6: Entrega da prévia do TCC;
- Etapa 7: Execução dos modelos sobre o conjunto de dados reais;
- Etapa 8: Análise comparativa dos resultados;
- Etapa 9: Apresentação final;
- Etapa 10: Entrega da correção do TCC

---

## Página 43

42
Referências
ALMASI, M. H. et al. Urban transit network optimization under variable demand with single
and multi-objective approaches using metaheuristics: The case of daejeon, korea. International
Journal of Sustainable Transportation, v. 15, n. 5, p. 386–406, 2021. Disponível em: <https:
//doi.org/10.1080/15568318.2020.1821414>. Citado na página 26.
ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. ABNT NBR 15570: Transporte –
Especificações técnicas para fabricação de veículos de características urbanas para transporte
coletivo de passageiros. Rio de Janeiro, 2011. Citado 2 vezes nas páginas 17 e 35.
ASSOCIAÇÃO NACIONAL DE TRANSPORTES PÚBLICOS. Custos dos serviços de transporte público por ônibus: Método de Cálculo. São Paulo, 2017. 191 p. Disponível em:
<https://files.antp.org.br/2017/8/21/1.-metodo-de-calculo--final-impresso.pdf>. Acesso em:
19 jun. 2026. Citado na página 38.
BATARCE, M.; MUÑOZ, J. C.; ORTÚZAR, J. d. D. Valuing crowding in public transport:
Implications for cost-benefit analysis. Transportation Research Part A: Policy and Practice,
Elsevier, v. 91, p. 358–378, 2016. Citado 3 vezes nas páginas 17, 29 e 31.
BLANK, J.; DEB, K. pymoo: Multi-objective optimization in python. IEEE Access, v. 8, p.
89497–89509, 2020. Citado na página 32.
BUNTE, S.; KLIEWER, N. An overview on vehicle scheduling models. Public Transport, v. 1, p.
299–317, nov. 2009. Citado na página 18.
CEDER, A. Public Transit Planning and Operation: Modeling, Practice and Behavior, 1st
Edition. [S.l.]: CRC Press, 2007. ISBN 9780429214004. Citado 2 vezes nas páginas 17 e 18.
CEDER, A.; WILSON, N. H. Bus network design. Transportation Research Part B: Methodological, v. 20, n. 4, p. 331–344, 1986. ISSN 0191-2615. Disponível em: <https://www.sciencedirec
t.com/science/article/pii/0191261586900470>. Citado 3 vezes nas páginas 15, 17 e 18.
CEDER, A. A. Public-transport vehicle scheduling with multi vehicle type. Transportation
Research Part C: Emerging Technologies, v. 19, n. 3, p. 485–497, 2011. ISSN 0968-090X. Disponível em: <https://www.sciencedirect.com/science/article/pii/S0968090X10001166>. Citado
na página 18.
D’AGOSTO, M. d. A.; GONÇALVES, D. N. S.; QUEIROZ, R. C. d. Comparativo de consumo de
combustível entre ônibus equipados com aparelhos de ar condicionado e ônibus convencionais.
Rio de Janeiro, 2016. Citado na página 38.
DEB, K. et al. A fast and elitist multiobjective genetic algorithm: Nsga-ii. IEEE Transactions on
Evolutionary Computation, v. 6, n. 2, p. 182–197, 2002. Citado 4 vezes nas páginas 13, 21, 23
e 24.
DELL’OLIO, L.; IBEAS, A.; RUISáNCHEZ, F. Optimizing bus-size and headway in transit
networks. Transportation, v. 39, n. 2, p. 449–464, mar. 2012. Disponível em: <https://ideas.repec.
org/a/kap/transp/v39y2012i2p449-464.html>. Citado na página 26.

---

## Página 44

Referências
DURAN-MICCO, J.; VANSTEENWEGEN, P. A survey on the transit network design and
frequency setting problem. Public Transport, v. 14, mar. 2022. Citado na página 13.
FONSECA, C. M.; FLEMING, P. J. et al. Genetic algorithms for multiobjective optimization:
formulationdiscussion and generalization. In: Icga. [S.l.: s.n.], 1993. v. 93, n. jul., p. 416–423.
Citado na página 24.
GASPAR-CUNHA, A.; COVAS, J. A. Rpsgae — reduced pareto set genetic algorithm: Application
to polymer extrusion. In: GANDIBLEUX, X. et al. (Ed.). Metaheuristics for Multiobjective
Optimisation. Berlin, Heidelberg: Springer Berlin Heidelberg, 2004. p. 221–249. ISBN 978-3642-17144-4. Citado na página 24.
GASPAR-CUNHA, A.; TAKAHASHI, R.; ANTUNES, C. H. Manual de computação evolutiva
e metaheurística. [S.l.]: Imprensa da Universidade de Coimbra/Coimbra University Press, 2012.
Citado 3 vezes nas páginas 19, 22 e 23.
GLOVER, F. Tabu search—part i. ORSA Journal on computing, Informs, v. 1, n. 3, p. 190–206,
1989. Citado na página 18.
GUIHAIRE, V.; HAO, J. K. Transit network design and scheduling: A global review. Transportation Research Part A: Policy and Practice, Pergamon, v. 42, p. 1251–1273, dez. 2008. ISSN
0965-8564. Disponível em: <https://www.sciencedirect.com/science/article/abs/pii/S096585640
8000888>. Citado 2 vezes nas páginas 12 e 17.
HASSOLD, S.; CEDER, A. A. Public transport vehicle scheduling featuring multiple vehicle
types. Transportation Research Part B: Methodological, v. 67, p. 129–143, 2014. ISSN 01912615. Disponível em: <https://www.sciencedirect.com/science/article/pii/S0191261514000654>.
Citado na página 18.
HILLIER, F. S.; LIEBERMAN, G. J. Introduction to Operations Research. 9. ed. New York:
McGraw-Hill, 2010. ISBN 978-0073376295. Citado na página 15.
HOLLAND, J. H. Genetic algorithms and the optimal allocation of trials. SIAM journal on
computing, SIAM, v. 2, n. 2, p. 88–105, 1973. Citado 2 vezes nas páginas 19 e 21.
IBEAS, A. et al. Bus size and headways optimization model considering elastic demand. Journal
of Transportation Engineering, v. 140, abr. 2014. Citado 2 vezes nas páginas 12 e 26.
ILIOPOULOU, C.; KEPAPTSOGLOU, K.; VLAHOGIANNI, E. Metaheuristics for the transit
route network design problem: A review and comparative analysis. Public Transport, Springer
Nature BV, v. 11, n. 3, p. 487–521, 2019. Citado 3 vezes nas páginas 12, 15 e 19.
KATOCH, S.; CHAUHAN, S.; CHAHAR, V. A review on genetic algorithm: past, present, and
future. Multimedia Tools and Applications, v. 80, p. 8091–8126, out. 2020. Citado na página 22.
KENNEDY, J.; EBERHART, R. Particle swarm optimization (pso). In: Proc. IEEE international
conference on neural networks, Perth, Australia. [S.l.: s.n.], 1995. v. 4, n. 1, p. 1942–1948. Citado
na página 19.
KEPAPTSOGLOU, K.; KARLAFTIS, M. Transit route network design problem: Review. Journal
of Transportation Engineering, v. 135, p. 491–505, ago. 2009. Citado na página 12.

---

## Página 45

Referências
LIN, P. et al. Bus timetable optimization model in response to the diverse and uncertain
requirements of passengers for travel comfort. Electronic Research Archive, v. 31, n. 4, p.
2315–36, 2023. Citado na página 26.
LIU, H. et al. Optimization model of transit route fleet size considering multi vehicle type.
Sustainability, v. 14, p. 193, dez. 2021. Citado na página 26.
MANDL, C. Applied network optimization. The Journal of the Operational Research Society,
v. 31, dez. 1980. Citado na página 13.
MORALES, D. P. et al. Operating cost and quality of service optimization for multi-vehicle-type
timetabling for urban bus systems. Journal of Parallel and Distributed Computing, v. 133, fev.
2018. Citado na página 26.
NEBRO, A. J. et al. Mocell: A cellular genetic algorithm for multiobjective optimization. Int. J.
Intell. Syst., John Wiley and Sons Ltd., GBR, v. 24, n. 7, p. 726–746, jul. 2009. ISSN 0884-8173.
Citado na página 26.
OWAIS, M. Transit network design problem: a half century of methodological research. Innovative
Infrastructure Solutions, v. 11, p. 3, 2025. ISSN 2364-4184. Disponível em: <https://doi.org/10.1
007/s41062-025-02356-5>. Citado 2 vezes nas páginas 13 e 25.
PARK, S. J. et al. Multiobjective approach to the transit network design problem with variable
demand considering transit equity. Journal of Advanced Transportation, v. 2022, n. 1, p. 5887985,
2022. Disponível em: <https://onlinelibrary.wiley.com/doi/abs/10.1155/2022/5887985>. Citado
na página 26.
PELLETIER, M.-P.; TRÉPANIER, M.; MORENCY, C. Smart card data use in public transit: A
literature review. Transportation Research Part C: Emerging Technologies, v. 19, n. 4, p. 557–568,
2011. ISSN 0968-090X. Disponível em: <https://www.sciencedirect.com/science/article/pii/S0
968090X1000166X>. Citado na página 34.
PÉREZ, A. E. F.; REPOLHO, H. M. V. Análise da relação entre a eficiência e eficácia do
transporte coletivo de passageiros por ônibus no município do rio de janeiro. In: Anais do XXXII
Congresso de Pesquisa e Ensino em Transportes (ANPET). Gramado, RS, Brasil: [s.n.], 2018.
Citado na página 12.
POTTER, S. Transport energy and emissions: Urban public transport. Handbook of Transport
and the Environment, v. 4, nov. 2003. Citado na página 12.
ROSENMAN, M.; GERO, J. Reducing the pareto optimal set in multicriteria optimization (with
applications to pareto optimal dynamic programming). Engineering Optimization, Taylor &
Francis, v. 8, n. 3, p. 189–206, 1985. Citado na página 24.
ROTHLAUF, F. Representations for genetic and evolutionary algorithms. [S.l.]: Springer, 2006.
9–32 p. Citado na página 20.
RUSSELL, S.; NORVIG, P.; DAVIS, E. Artificial Intelligence: A Modern Approach. Upper
Saddle River, NJ: Prentice Hall, 2010. (Prentice Hall series in artificial intelligence). ISBN
9780136042594. Disponível em: <https://books.google.com.br/books?id=8jZBksh-bUMC>.
Citado na página 19.
RYUS, P. et al. Transit Capacity and Quality of Service Manual, 3rd ed. Washington, DC, 2013.
Citado na página 17.

---

## Página 46

Referências
SADRANI, M.; TIRACHINI, A.; ANTONIOU, C. Optimization of service frequency and
vehicle size for automated bus systems with crowding externalities and travel time stochasticity.
Transportation Research Part C: Emerging Technologies, v. 143, p. 103793, 2022. ISSN 0968090X. Disponível em: <https://www.sciencedirect.com/science/article/pii/S0968090X2200220
0>. Citado 2 vezes nas páginas 17 e 29.
SRINIVAS, N.; DEB, K. Multiobjective optimization using nondominated sorting in genetic
algorithms. Evolutionary Computation, v. 2, n. 3, p. 221–248, set. 1994. ISSN 1063-6560.
Disponível em: <https://doi.org/10.1162/evco.1994.2.3.221>. Citado na página 24.
TALBI, E.-G. Combining metaheuristics with mathematical programming, constraint programming and machine learning. Annals of Operations Research, Springer, v. 240, n. 1, p. 171–215,
2016. Citado na página 19.
TIAN, S. et al. Bus frequency allocation model based on bus service mode. In: AMERICAN
SOCIETY OF CIVIL ENGINEERS. CICTP 2016: Green and Smart Technology with Sensor
Applications. Shanghai, China, 2016. p. 724–734. Citado na página 12.
TIRACHINI, A.; HENSHER, D. A.; ROSE, J. M. Crowding in public transport systems: Effects
on users, operation and implications for the estimation of demand. Transportation Research Part
A: Policy and Practice, Elsevier, v. 53, p. 36–52, 2013. Citado na página 17.
UMBARKAR, D. A.; SHETH, P. Crossover operators in genetic algorithms: A review. ICTACT
Journal on Soft Computing, v. 6, p. 1083–1092, out. 2015. Citado na página 21.
VUCHIC, V. R. Urban Transit: Operations, Planning, and Economics. Hoboken, NJ: John Wiley
& Sons, 2017. Citado na página 17.
WARDMAN, M. A review of british evidence on time and service quality valuations. Transportation Research Part E: Logistics and Transportation Review, v. 37, n. 2, p. 107–128,
2001. ISSN 1366-5545. Advances in the Valuation of Travel Time Savings. Disponível em:
<https://www.sciencedirect.com/science/article/pii/S1366554500000120>. Citado na página 16.
WARDMAN, M.; WHELAN, G. Twenty years of rail crowding valuation studies: Evidence and
lessons from british experience. Transport Reviews, Routledge, v. 31, n. 3, p. 379–398, 2011.
Disponível em: <https://doi.org/10.1080/01441647.2010.519127>. Citado 2 vezes nas páginas
16 e 17.

---
