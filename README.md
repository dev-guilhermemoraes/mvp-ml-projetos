# Preditor de Resultado de Projetos de Infraestrutura

MVP da pós-graduação em Engenharia de Software (Sprint: Qualidade de Software, Segurança e Sistemas Inteligentes).

A aplicação prevê se um **projeto de investimento em infraestrutura** tende a ter resultado **satisfatório** ou **insatisfatório** a partir das características conhecidas na aprovação: região, área técnica, instrumento de financiamento, tipo de acordo, perfil do país, ano e duração. O modelo foi treinado com cerca de 8 mil projetos avaliados pelo *Independent Evaluation Group* (IEG) do Banco Mundial.

## Links 

**🎥 Vídeo de apresentação:** https://www.youtube.com/watch?v=H3TuQsWvLFY

**📓 Notebook no Colab:** https://colab.research.google.com/github/dev-guilhermemoraes/mvp-ml-projetos/blob/main/notebook/MVP_Preditor_Projetos_Banco_Mundial.ipynb

## Estrutura do repositório

```
├── notebook/   Notebook do Colab: carga, preparação, modelagem, avaliação e exportação do modelo
├── data/       Cópia do dataset (lida pelo notebook via URL raw do GitHub)
├── api/        Back-end em Flask com o modelo embarcado + testes PyTest
│   ├── model/      modelo_projetos.pkl, dataset_teste.csv, metadados_modelo.json, preditor.py
│   ├── schemas/    Esquemas Pydantic de entrada e saída
│   └── tests/      Teste de desempenho do modelo e testes das rotas
└── front/      Interface (HTML, CSS e JavaScript puro)
```

## Notebook

Abra `notebook/MVP_Preditor_Projetos_Banco_Mundial.ipynb` no Google Colab e execute todas as células. O dataset é carregado pela URL raw deste repositório, sem nenhuma configuração.

Resumo: comparação de **KNN, Árvore de Classificação, Naive Bayes e SVM** em pipelines com padronização/normalização e *one-hot encoding*, otimização com `GridSearchCV` e validação cruzada estratificada. O modelo escolhido foi um **SVM com classes balanceadas**, com recall de ~0,60, F1 de ~0,44 e acurácia balanceada de ~0,62 na classe "insatisfatório", no conjunto de teste.

## Como executar a aplicação

Requer Python 3.10 ou superior.

```bash
cd api
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

A API sobe em `http://127.0.0.1:5000`, e a documentação Swagger fica em `http://127.0.0.1:5000/openapi/swagger`.

Com a API rodando, abra o arquivo `front/index.html` no navegador.

### Rotas

| Método | Rota | Descrição |
|---|---|---|
| GET | `/opcoes` | Valores aceitos em cada campo e métricas do modelo |
| POST | `/predicao` | Recebe os dados de um projeto e devolve a classe prevista |

## Teste automatizado do modelo

```bash
cd api
pytest -v
```

O arquivo `tests/test_modelo.py` aplica o modelo embarcado ao conjunto de teste (*holdout*) exportado pelo notebook e exige:

| Métrica (classe "insatisfatório") | Mínimo | Por quê |
|---|---|---|
| Recall | 0,55 | Deixar de detectar um projeto em risco é o erro mais caro |
| F1 | 0,40 | Impede que o recall seja obtido sinalizando tudo como risco |
| Acurácia balanceada | 0,58 | Desempenho claramente acima do acaso nas duas classes |

A acurácia simples não é usada como critério, porque as classes são desbalanceadas (~25% de insatisfatórios). Se o modelo for substituído por uma versão que não atinja esses valores, o teste falha e a implantação deve ser bloqueada. Para verificar isso, basta trocar o modelo por um que sempre responda "satisfatório": os quatro testes falham.

> **Importante:** o scikit-learn do back-end deve ter a mesma versão usada no notebook. A versão é impressa na 2ª célula do notebook e gravada em `metadados_modelo.json`; a API emite um aviso se as versões forem diferentes.

## Segurança

A reflexão sobre desenvolvimento de software seguro (minimização de dados, anonimização e pseudonimização, LGPD, validação de entradas e riscos de desserialização de *pickle*) está na seção 13 do notebook.

## Dados

IEG World Bank Project Performance Ratings — Banco Mundial, licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Fonte: https://financesone.worldbank.org/d/DS00053
