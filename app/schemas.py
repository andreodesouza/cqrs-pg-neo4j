from pydantic import BaseModel, EmailStr, Field


class UsuarioRegistro(BaseModel):
    nome: str = Field(min_length=2)
    email: EmailStr
    senha: str = Field(min_length=6)


class LoginInput(BaseModel):
    email: EmailStr
    senha: str


class ClienteInput(BaseModel):
    nome: str = Field(min_length=2)
    email: EmailStr
    cep: str = Field(min_length=8, max_length=9)
    cidade: str = Field(min_length=2)
    estado: str = Field(min_length=2, max_length=2)


class LivroInput(BaseModel):
    titulo: str = Field(min_length=1)
    autor: str = Field(min_length=2)
    preco_atual: float = Field(gt=0)
    editora: str = Field(min_length=2)
    pais_editora: str = Field(min_length=2)


class ItemPedidoInput(BaseModel):
    livro_id: int = Field(gt=0)
    quantidade: int = Field(gt=0)


class PedidoInput(BaseModel):
    cliente_id: int = Field(gt=0)
    status: str = "CONFIRMADO"
    itens: list[ItemPedidoInput] = Field(min_length=1)


class StatusUpdateInput(BaseModel):
    status: str = Field(min_length=2)