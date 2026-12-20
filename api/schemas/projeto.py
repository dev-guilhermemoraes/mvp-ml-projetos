from pydantic import BaseModel, Field


class ProjetoSchema(BaseModel):
    """Dados de um novo projeto enviados pelo front-end para predição."""

    regiao: str = Field(..., description="Região do Banco Mundial", examples=["Latin America and Caribbean"])
    pratica_global: str = Field(..., description="Área técnica (Global Practice)", examples=["Transport and Logistics"])
    instrumento: str = Field(..., description="Instrumento de financiamento (IPF ou DPF)", examples=["IPF"])
    tipo_acordo: str = Field(..., description="Tipo de acordo (IBRD, IDA, GEF...)", examples=["IBRD"])
    grupo_credito: str = Field(..., description="Grupo de crédito do país", examples=["IBRD"])
    status_fcs: str = Field(..., description="País em situação de fragilidade/conflito", examples=["non-FCS"])
    ano_aprovacao: int = Field(..., ge=1980, le=2035, description="Ano fiscal de aprovação", examples=[2024])
    duracao_anos: int = Field(..., ge=0, le=25, description="Duração prevista do projeto, em anos", examples=[6])

    def para_atributos_do_modelo(self) -> dict:
        """Converte os nomes em português para os nomes de colunas usados no treinamento."""
        return {
            "wb_region": self.regiao,
            "global_practice": self.pratica_global,
            "lending_instrument_type": self.instrumento,
            "agreement_type": self.tipo_acordo,
            "country_lending_group": self.grupo_credito,
            "country_fcs_status": self.status_fcs,
            "approval_fy": self.ano_aprovacao,
            "duracao_anos": self.duracao_anos,
        }


class PredicaoViewSchema(BaseModel):
    """Resultado da predição devolvido ao front-end."""

    classe: int = Field(..., description="0 = satisfatório, 1 = insatisfatório")
    descricao: str
    algoritmo: str


class OpcoesViewSchema(BaseModel):
    """Valores aceitos em cada campo do formulário."""

    categorias: dict[str, list[str]]
    faixas_numericas: dict[str, dict[str, float]]
    metricas_teste: dict[str, float]
    algoritmo: str
