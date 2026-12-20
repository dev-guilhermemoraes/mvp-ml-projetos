"""Teste automatizado de desempenho do modelo.

Garante que o modelo embarcado na API atenda aos requisitos mínimos de desempenho.
Se o arquivo do modelo for substituído por uma versão pior, este teste falha e a
implantação deve ser bloqueada.

Por que estas métricas?
- O dataset é desbalanceado (~25% de projetos insatisfatórios). Um modelo que dissesse
  sempre "satisfatório" teria ~75% de acurácia e não detectaria nenhum projeto em risco.
  Por isso a acurácia simples NÃO é usada como critério.
- Recall da classe insatisfatório: o objetivo do sistema é sinalizar projetos em risco,
  então deixar de detectá-los é o erro mais caro.
- F1 da classe insatisfatório: impede que o recall seja "comprado" sinalizando tudo como risco.
- Acurácia balanceada: garante desempenho claramente acima do acaso (0,50) nas duas classes.

Os limiares ficam um pouco abaixo do desempenho do modelo atual (recall ≈ 0,60,
F1 ≈ 0,44, acurácia balanceada ≈ 0,62), deixando uma margem para pequenas variações
entre versões, sem aceitar modelos visivelmente piores.
"""
from pathlib import Path

import pandas as pd
import pytest
from sklearn.metrics import balanced_accuracy_score, f1_score, recall_score

from model import ModeloPreditor

ARQUIVO_TESTE = Path(__file__).resolve().parents[1] / "model" / "dataset_teste.csv"

LIMIAR_RECALL = 0.55
LIMIAR_F1 = 0.40
LIMIAR_ACURACIA_BALANCEADA = 0.58


@pytest.fixture(scope="module")
def preditor():
    return ModeloPreditor()


@pytest.fixture(scope="module")
def dados_teste():
    return pd.read_csv(ARQUIVO_TESTE)


@pytest.fixture(scope="module")
def previsoes(preditor, dados_teste):
    alvo = preditor.metadados["alvo"]
    return dados_teste[alvo], preditor.prever_lote(dados_teste)


def test_recall_classe_insatisfatorio(previsoes):
    y_real, y_previsto = previsoes
    recall = recall_score(y_real, y_previsto)
    assert recall >= LIMIAR_RECALL, f"Recall {recall:.3f} abaixo do mínimo de {LIMIAR_RECALL}"


def test_f1_classe_insatisfatorio(previsoes):
    y_real, y_previsto = previsoes
    f1 = f1_score(y_real, y_previsto)
    assert f1 >= LIMIAR_F1, f"F1 {f1:.3f} abaixo do mínimo de {LIMIAR_F1}"


def test_acuracia_balanceada(previsoes):
    y_real, y_previsto = previsoes
    acuracia = balanced_accuracy_score(y_real, y_previsto)
    assert acuracia >= LIMIAR_ACURACIA_BALANCEADA, (
        f"Acurácia balanceada {acuracia:.3f} abaixo do mínimo de {LIMIAR_ACURACIA_BALANCEADA}"
    )


def test_modelo_nao_preve_uma_unica_classe(previsoes):
    """Um modelo degenerado (que só responde uma classe) deve ser rejeitado."""
    _, y_previsto = previsoes
    assert len(set(y_previsto)) == 2
