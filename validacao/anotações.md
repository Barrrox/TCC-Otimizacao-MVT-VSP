# Modelagem

## Conceitos iniciais
- **Verificação**: Garantir que a implementação do modelo está correta
- **Validação**: Comprovação/Fundamento que o modelo, dentro de seu domínio de aplicação, possui um intervalo de acurácia satisfatório e consistente com a aplicação almejada do modelo.
- **Acreditação**: Determina critérios específicos de acreditação de processos específicos para que o modelo seja aceito como utilizável em aplicações reais.

## Processo de modelagem (simplificado)


- **Validação conceitual**: Confirmar que as teorias e premissas usadas para o modelo estão corretas e que a representação do modelo é razoável
- **Validação operacional**: Confirmar que o comportamento da saída do modelo é suficientemente preciso quanto ao domínio e aplicação pretendidos do modelo.
- **Validação de dados**: Garantir que os dados estão corretos e adequados.

![Processo de modelagem (VERIFICATION AND VALIDATION OF SIMULATION MODELS)](image.png)


## Técnicas de validação 

Fonte: VERIFICATION AND VALIDATION OF SIMULATION MODELS (Sargent)

1. Animação -> Talvez dê pra fazer mas parece difícil.
2. Comparação com outros modelos -> Talvez, mas difícil.
3. Testes degenerativos : colocar entradas e/ou parâmetros específicos para testar a coerência do modelo -> Gráfico de custo e desconforto para cada tipo de ônibus em uma linha para mostrar que as curvas são sempre crescentes ou descrescentes;
4. Validade de eventos: Comparar com a realidade -> Não sei como, já que já estou usando dados reais.
5. Condições extremas -> mostrar o comportamento com entradas absurdas (dias com zero passageiros, com muitos passageiros e dias com alternância de passageiros entre esses dois)
6. Validade de face (tradução certa?) -> Perguntar para especialistas
7. Validação por dados históricos: idem 4.
8. Métodos históricos: 3 estágios. Não entendi bem
9. Validade interna: Fazer muitas runs de modelos estocásticas para determinar de variabilidad estocástica -> Não é nosso caso pois nãos trabalhamos com estocástica.
10. Validação multiestágios: Proposto por Naylor and Finger (1967); Usar os 3 estágios dos métodos históricos em conjunto.
11. Gráficos operacionais: Valores de várias medidas de performance -> ideia em 3. 
12. Variação de parâmetros - Análise de sensibilidade: 
13. Validação por predição: O modelo é usado para prever a realidade -> Não sei como faríamos isso.
14. Rastros: Rastrear o comportamento de entidades no modelo.
15. Testes de Turing: Indivíduos que tem conhecimento no domínio são questionados se conseguem distinguir as saídas do modelo e do sistema real.

O que validar:  Comportamento de custo variável. Comportamento do desconforto -> validar comportamento de embarques e desembarques
Como?
