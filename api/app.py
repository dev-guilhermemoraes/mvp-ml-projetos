from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from model import EntradaInvalidaError, ModeloPreditor
from schemas import ErroSchema, OpcoesViewSchema, PredicaoViewSchema, ProjetoSchema

info = Info(
    title="API – Preditor de Resultado de Projetos",
    version="1.0.0",
    description="Prevê se um projeto de investimento em infraestrutura tende a ter resultado satisfatório "
                "ou insatisfatório, com base em um modelo treinado com dados do Banco Mundial (IEG).",
)
app = OpenAPI(__name__, info=info)
CORS(app)

documentacao_tag = Tag(name="Documentação", description="Documentação da API (Swagger)")
modelo_tag = Tag(name="Modelo", description="Opções aceitas e predição de resultado de projetos")

# Modelo embarcado: carregado uma única vez, quando a API sobe.
preditor = ModeloPreditor()


@app.get("/", tags=[documentacao_tag])
def home():
    """Redireciona para a documentação da API."""
    return redirect("/openapi/swagger")


@app.get("/opcoes", tags=[modelo_tag], responses={"200": OpcoesViewSchema})
def listar_opcoes():
    """Lista os valores aceitos em cada campo, usados para montar o formulário do front-end."""
    meta = preditor.metadados
    return {
        "categorias": meta["categorias"],
        "faixas_numericas": meta["faixas_numericas"],
        "metricas_teste": meta["metricas_teste"],
        "algoritmo": meta["algoritmo"],
    }, 200


@app.post("/predicao", tags=[modelo_tag], responses={"200": PredicaoViewSchema, "400": ErroSchema})
def prever(body: ProjetoSchema):
    """Recebe os dados de um novo projeto e devolve a classe prevista pelo modelo."""
    try:
        resultado = preditor.prever(body.para_atributos_do_modelo())
    except EntradaInvalidaError as erro:
        return {"mensagem": str(erro)}, 400
    return resultado, 200


if __name__ == "__main__":
    app.run(debug=True)
