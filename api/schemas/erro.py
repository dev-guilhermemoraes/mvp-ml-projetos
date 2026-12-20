from pydantic import BaseModel


class ErroSchema(BaseModel):
    """Formato padrão das mensagens de erro da API."""

    mensagem: str
