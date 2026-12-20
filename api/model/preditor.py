"""Carga do modelo de machine learning e geração de predições.

O modelo é servido de forma embarcada: o arquivo .pkl é carregado uma única vez,
na inicialização da API, e reaproveitado em todas as requisições.
"""
import json
import warnings
from pathlib import Path

import joblib
import pandas as pd
import sklearn

PASTA_MODELO = Path(__file__).resolve().parent
ARQUIVO_MODELO = PASTA_MODELO / "modelo_projetos.pkl"
ARQUIVO_METADADOS = PASTA_MODELO / "metadados_modelo.json"


class EntradaInvalidaError(ValueError):
    """Erro lançado quando os dados enviados não são aceitos pelo modelo."""


class ModeloPreditor:
    """Encapsula o pipeline treinado (pré-processamento + classificador) e seus metadados."""

    def __init__(self, arquivo_modelo: Path = ARQUIVO_MODELO, arquivo_metadados: Path = ARQUIVO_METADADOS):
        with open(arquivo_metadados, encoding="utf-8") as arquivo:
            self.metadados = json.load(arquivo)
        self._avisar_versao_diferente()
        self.pipeline = joblib.load(arquivo_modelo)

    @property
    def atributos(self) -> list[str]:
        return self.metadados["atributos_categoricos"] + self.metadados["atributos_numericos"]

    def _avisar_versao_diferente(self) -> None:
        versao_treino = self.metadados.get("versao_sklearn")
        if versao_treino and versao_treino != sklearn.__version__:
            warnings.warn(
                f"Modelo treinado com scikit-learn {versao_treino}, mas a API usa {sklearn.__version__}. "
                "Ajuste o requirements.txt para a mesma versão do notebook.",
                stacklevel=2,
            )

    def validar(self, dados: dict) -> None:
        """Garante que cada campo categórico tenha um valor conhecido pelo modelo."""
        for atributo, valores_validos in self.metadados["categorias"].items():
            if dados.get(atributo) not in valores_validos:
                raise EntradaInvalidaError(f"Valor inválido para '{atributo}': {dados.get(atributo)!r}")

    def prever(self, dados: dict) -> dict:
        """Recebe um projeto (dicionário com os nomes de atributos do modelo) e devolve a classe prevista."""
        self.validar(dados)
        entrada = pd.DataFrame([dados], columns=self.atributos)
        classe = int(self.pipeline.predict(entrada)[0])
        return {
            "classe": classe,
            "descricao": self.metadados["classes"][str(classe)],
            "algoritmo": self.metadados["algoritmo"],
        }

    def prever_lote(self, entradas: pd.DataFrame):
        """Predição em lote, usada pelo teste de desempenho."""
        return self.pipeline.predict(entradas[self.atributos])
