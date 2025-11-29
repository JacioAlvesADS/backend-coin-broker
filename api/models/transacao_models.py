from datetime import datetime
from typing import Literal
from pydantic import BaseModel

class Deposito(BaseModel):
    codigo_moeda: str = "USD" 
    valor: float

class Saque(BaseModel):
    codigo_moeda: str = "USD"
    valor: float
    chave_privada: str

class TransacaoResponse(BaseModel):
    id: int
    tipo: Literal["DEPOSITO", "SAQUE"]
    codigo_moeda: str
    valor: float
    taxa: float
    data_transacao: datetime
    saldo_atual: float
