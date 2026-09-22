# Validação do Modelo MVT-VSP

Este diretório concentra todos os testes, scripts e documentações referentes à Fase de Validação do simulador MVT-VSP e do algoritmo NSGA-II.

## Estrutura de Diretórios

```text
validacao/
├── docs/                   # Documentação, relatórios e auditoria
│   ├── anotações.md        # Notas de pesquisa e modelagem
│   ├── duvidas.md          # Questões em aberto
│   ├── mapa_planilhas.md   # Mapeamento dos dados brutos da SUMOB
│   └── relatorio_validacao.md  # Auditoria de viabilidade técnica
│
├── src/                    # Scripts de teste automatizados (pytest)
│   ├── test_extreme_infinito.py
│   └── test_extreme_zero.py
│
└── todo_validacao.md       # Backlog principal (Plano de Validação)
```

*(Nota: Alguns scripts temporários ou de backup podem aparecer na raiz, mas o código oficial de teste reside em `src/`)*.

## Ambiente Virtual e Execução

Existe um ambiente virtual Python (venv) funcional e configurado para rodar os testes desta pasta (inclui `pytest`, `pytest-sugar`, etc.).

**Para ativar o ambiente (Windows):**
```powershell
.\Implementacao\.venv\Scripts\activate
```

**Para executar a bateria de testes:**
Após ativar o venv, navegue até a raiz do projeto e execute:
```powershell
pytest validacao/src/ -v
```
