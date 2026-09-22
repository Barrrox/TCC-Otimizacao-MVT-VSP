# Mapeamento de Dúvidas e Questões sobre Validação do Modelo

Este documento consolida as dúvidas do usuário levantadas nas `anotações.md` e as novas dúvidas formuladas para estruturação da fase de validação do modelo MVT-VSP.

---

## 1. Dúvidas Formuladas na Conversa Atual

### Item 1: Tipo de Modelagem vs. Modelagem Tradicional
* **Contexto:** A abordagem utilizada apoia-se em dados reais diretamente para replicar o comportamento do sistema (cenário determinístico/sintético baseado em dados) em vez de modelagem estocástica tradicional (como abordado por Sargent).
* **Dúvidas:** Quais tipos de modelos computacionais/simulação existem e como a abordagem deste TCC se encaixa? Qual é o melhor artigo para aprofundar esse entendimento?
* **Comandos/Ações Solicitadas:** 
  - Investigar e explicar tipos de modelos de simulação/otimização.
  - Formulários de perguntas no estilo `/grill-me` para ajudar o usuário a refinar seu próprio entendimento para melhorar sua própria dúvida.
  - Sugerir o artigo ideal de referência.
  

---

### Item 2: O Que Validar no Modelo (Escopo de Validação)
* **Contexto:** Ideias iniciais do usuário incluem validar o cálculo de desconforto (comportamento de embarques e desembarques por ponto/viagem) e os custos variáveis por km (buscando parâmetros de mercado/literatura para diferentes tipos de ônibus).
* **Dúvidas:** O que mais precisa ou deveria ser objeto de validação no modelo MVT-VSP? Quais métricas ou componentes essenciais estão faltando?

---

### Item 3: Como Validar (Metodologia e Limitação de Dados)
* **Contexto:** Dificuldade em encontrar fontes alternativas de validação (ex: falta de base independente para taxa de desembarque por ponto). O risco é usar exatamente as mesmas premissas/processos que construíram o modelo.
* **Dúvidas:** Como realizar uma validação operacional/conceitual independente? É viável validar utilizando dados de outras datas ou cenários sintéticos?

---

### Item 4: Pontos Cegos na Validação
* **Contexto:** Abrangência geral da estratégia de validação do TCC.
* **Dúvidas:** O que mais deveria ser considerado no plano de validação que ainda não foi contemplado nas dúvidas anteriores?

---

## 2. Dúvidas e Apontamentos Extraídos de `anotações.md` (Baseadas em Sargent, 2013)

### Dúvidas Específicas por Técnica de Validação (Sargent)
1. **Animação (Técnica 1):** Dificuldade técnica de implementação visual para acompanhar dinamicamente o fluxo.
2. **Comparação com Outros Modelos (Técnica 2):** Inexistência ou dificuldade de acesso a outros modelos comparáveis com os mesmos dados de BH.
3. **Validade de Eventos (Técnica 4) & Validação por Dados Históricos (Técnica 7):** Como comparar o modelo com a realidade se os próprios dados históricos reais foram utilizados no desenvolvimento do modelo?
4. **Validade de Face (Técnica 6):** Quais especialistas consultar e como estruturar essa avaliação qualitativa?
5. **Métodos Históricos de 3 Estágios (Técnica 8):** Como funcionam e como aplicá-los no contexto de transporte coletivo?
6. **Validade Interna (Técnica 9):** Não se aplica diretamente por não se tratar de um modelo estocástico.
7. **Validação por Predição (Técnica 13):** Como aplicar predição quando o foco é a otimização offline da frota para um quadro fixo de horários?

### Objeto e Método de Validação (`anotações.md`)
* **O que validar:** Comportamento de custo variável e comportamento do desconforto
* **Como validar:** O custo variável pode ser comparado com documentos ANTP ou outra fonte que diga quanto cada ônibus gasta por KM. O desconforto pode ser comparado com outras métricas de desconforto de outros trabalhos.
