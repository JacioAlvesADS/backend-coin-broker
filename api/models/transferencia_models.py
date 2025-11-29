from datetime import datetime
from pydantic import BaseModel

class TransferenciaRequest(BaseModel):
    endereco_destino: str
    codigo_moeda: str
    valor: float
    chave_privada: str

class TransferenciaResponse(BaseModel):
    id: int
    endereco_origem: str
    endereco_destino: str
    codigo_moeda: str
    valor: float
    taxa: float
    data_transacao: datetime
