from typing import Literal
from datetime import datetime
from pydantic import BaseModel

class Carteira(BaseModel):
    endereco_carteira: str
    data_criacao: datetime
    status: Literal["ATIVA","BLOQUEADA"]

class CarteiraCriada(Carteira):
    chave_privada: str

class Moeda(BaseModel):
    id_moeda: int
    codigo: str
    nome: str
    tipo: str

class Saldo(BaseModel):
    codigo_moeda: str
    nome_moeda: str
    saldo: float
    data_atualizacao: datetime | None = None