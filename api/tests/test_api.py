"""Testes da integração do modelo com as rotas da API."""
import pytest

from app import app

PROJETO_VALIDO = {
    "regiao": "Latin America and Caribbean",
    "pratica_global": "Transport and Logistics",
    "instrumento": "IPF",
    "tipo_acordo": "IBRD",
    "grupo_credito": "IBRD",
    "status_fcs": "non-FCS",
    "ano_aprovacao": 2024,
    "duracao_anos": 6,
}


@pytest.fixture
def cliente():
    app.config["TESTING"] = True
    with app.test_client() as cliente:
        yield cliente


def test_opcoes_retorna_categorias(cliente):
    resposta = cliente.get("/opcoes")
    assert resposta.status_code == 200
    assert "IPF" in resposta.get_json()["categorias"]["lending_instrument_type"]


def test_predicao_com_dados_validos(cliente):
    resposta = cliente.post("/predicao", json=PROJETO_VALIDO)
    assert resposta.status_code == 200
    assert resposta.get_json()["classe"] in (0, 1)


def test_predicao_rejeita_categoria_desconhecida(cliente):
    resposta = cliente.post("/predicao", json={**PROJETO_VALIDO, "regiao": "Marte"})
    assert resposta.status_code == 400


def test_predicao_rejeita_valor_fora_da_faixa(cliente):
    resposta = cliente.post("/predicao", json={**PROJETO_VALIDO, "duracao_anos": -3})
    assert resposta.status_code == 422
