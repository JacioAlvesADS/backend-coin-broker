import os
import hashlib
from api.persistence.repositories.transferencia_repository import TransferenciaRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.transferencia_models import TransferenciaResponse

class TransferenciaService:
    def __init__(self, transf_repo: TransferenciaRepository, carteira_repo: CarteiraRepository):
        self.transf_repo = transf_repo
        self.carteira_repo = carteira_repo

    def transferir(
        self,
        endereco_origem: str,
        endereco_destino: str,
        codigo_moeda: str,
        valor: float,
        chave_privada: str
    ) -> TransferenciaResponse:
        if valor <= 0:
            raise ValueError("Valor deve ser positivo")
        
        if endereco_origem == endereco_destino:
            raise ValueError("Origem e destino devem ser diferentes")

        carteira_origem = self.carteira_repo.buscar_por_endereco(endereco_origem)
        if not carteira_origem:
            raise ValueError("Carteira de origem não encontrada")

        if not self.carteira_repo.buscar_por_endereco(endereco_destino):
            raise ValueError("Carteira de destino não encontrada")

        hash_enviado = hashlib.sha256(chave_privada.encode()).hexdigest()
        if hash_enviado != carteira_origem["hash_chave_privada"]:
            raise ValueError("Chave privada inválida")

        taxa_percentual = float(os.getenv("TAXA_TRANSFERENCIA_PERCENTUAL", "0.01"))
        taxa = valor * taxa_percentual
        total_debito = valor + taxa

        saldos = self.carteira_repo.listar_saldos(endereco_origem)
        saldo_moeda = next((s["saldo"] for s in saldos if s["codigo"] == codigo_moeda), 0.0)

        if saldo_moeda < total_debito:
            raise ValueError(f"Saldo insuficiente em {codigo_moeda}")

        res = self.transf_repo.registrar_transferencia(
            endereco_origem,
            endereco_destino,
            codigo_moeda,
            valor,
            taxa
        )
        return TransferenciaResponse(**res)
