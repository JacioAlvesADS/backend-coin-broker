from fastapi import APIRouter, HTTPException, Depends
from typing import List

from api.services.carteira_service import CarteiraService
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.carteira_models import Carteira, CarteiraCriada, Saldo


router = APIRouter(prefix="/carteiras", tags=["carteiras"])

def get_carteira_service() -> CarteiraService:
    repo = CarteiraRepository()
    return CarteiraService(repo)

@router.post("", response_model=CarteiraCriada, status_code=201)
def criar_carteira(
    service: CarteiraService = Depends(get_carteira_service),
) -> CarteiraCriada:
    try:
        return service.criar_carteira()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=List[Carteira])
def listar_carteiras(service: CarteiraService = Depends(get_carteira_service)):
    return service.listar()


@router.get("/{endereco_carteira}", response_model=Carteira)
def buscar_carteira(
    endereco_carteira: str,
    service: CarteiraService = Depends(get_carteira_service),
):
    try:
        return service.buscar_por_endereco(endereco_carteira)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{endereco_carteira}/saldos", response_model=List[Saldo])
def listar_saldos(
    endereco_carteira: str,
    service: CarteiraService = Depends(get_carteira_service),
):
    try:
        return service.listar_saldos(endereco_carteira)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{endereco_carteira}", response_model=Carteira)
def bloquear_carteira(
    endereco_carteira: str,
    service: CarteiraService = Depends(get_carteira_service),
):
    try:
        return service.bloquear(endereco_carteira)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


from api.services.transacao_service import TransacaoService
from api.persistence.repositories.transacao_repository import TransacaoRepository
from api.models.transacao_models import Deposito, Saque, TransacaoResponse

def get_transacao_service() -> TransacaoService:
    t_repo = TransacaoRepository()
    c_repo = CarteiraRepository()
    return TransacaoService(t_repo, c_repo)

@router.post("/{endereco_carteira}/depositos", response_model=TransacaoResponse)
def depositar(
    endereco_carteira: str,
    deposito: Deposito,
    service: TransacaoService = Depends(get_transacao_service),
):
    try:
        return service.depositar(endereco_carteira, deposito.codigo_moeda, deposito.valor)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/{endereco_carteira}/saques", response_model=TransacaoResponse)
def sacar(
    endereco_carteira: str,
    saque: Saque,
    service: TransacaoService = Depends(get_transacao_service),
):
    try:
        return service.sacar(endereco_carteira, saque.codigo_moeda, saque.valor, saque.chave_privada)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


from api.services.conversao_service import ConversaoService
from api.persistence.repositories.conversao_repository import ConversaoRepository
from api.models.conversao_models import ConversaoRequest, ConversaoResponse

def get_conversao_service() -> ConversaoService:
    conv_repo = ConversaoRepository()
    cart_repo = CarteiraRepository()
    return ConversaoService(conv_repo, cart_repo)

@router.post("/{endereco_carteira}/conversoes", response_model=ConversaoResponse)
def converter(
    endereco_carteira: str,
    req: ConversaoRequest,
    service: ConversaoService = Depends(get_conversao_service),
):
    try:
        return service.converter(
            endereco_carteira,
            req.moeda_origem,
            req.moeda_destino,
            req.valor_origem,
            req.chave_privada
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


from api.services.transferencia_service import TransferenciaService
from api.persistence.repositories.transferencia_repository import TransferenciaRepository
from api.models.transferencia_models import TransferenciaRequest, TransferenciaResponse

def get_transferencia_service() -> TransferenciaService:
    transf_repo = TransferenciaRepository()
    cart_repo = CarteiraRepository()
    return TransferenciaService(transf_repo, cart_repo)

@router.post("/{endereco_carteira}/transferencias", response_model=TransferenciaResponse)
def transferir(
    endereco_carteira: str,
    req: TransferenciaRequest,
    service: TransferenciaService = Depends(get_transferencia_service),
):
    try:
        return service.transferir(
            endereco_carteira,
            req.endereco_destino,
            req.codigo_moeda,
            req.valor,
            req.chave_privada
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))