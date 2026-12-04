# Validação do Modelo MVT-VSP

Este diretório concentra todos os testes, scripts e documentações referentes à Fase de Validação do simulador MVT-VSP e do algoritmo NSGA-II.

## Estrutura de Diretórios

```text
validacao/
├── 01_verificacao_base/    # Verificação crítica (rastreamento, demanda zero/infinita)
├── 02_diagnostico_taxas/   # Diagnósticos de taxas de desembarque
├── docs/                   # Documentação, relatórios e auditoria
│   ├── anotações.md        # Notas de pesquisa e modelagem
│   ├── mapa_planilhas.md   # Mapeamento dos dados brutos da SUMOB
│   └── relatorio_validacao.md  # Auditoria de viabilidade técnica
└── todo_validacao.md       # Backlog principal (Plano de Validação)
```

## Dados de Entrada para Validações Analíticas
Validações de convergência, estabilidade e sensibilidade consom os artefatos gerados pelo NSGA-II:
- `otimizacao/out/<timestamp>/<linha>/history.npz`: histórico completo de todas as gerações (`F_i`, `X_i`, `F_opt_i`, `X_opt_i`, `n_eval`).
- `otimizacao/out/<timestamp>/<linha>/raw_data.csv`: frente de Pareto final.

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
