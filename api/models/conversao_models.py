from datetime import datetime
from pydantic import BaseModel

class ConversaoRequest(BaseModel):
    moeda_origem: str
    moeda_destino: str
    valor_origem: float
    chave_privada: str

class ConversaoResponse(BaseModel):
    id: int
    moeda_origem: str
    moeda_destino: str
    valor_origem: float
    valor_destino: float
    taxa: float
    data_transacao: datetime
