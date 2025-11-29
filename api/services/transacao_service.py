import os
import hashlib
from api.persistence.repositories.transacao_repository import TransacaoRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.transacao_models import TransacaoResponse

class TransacaoService:
    def __init__(self, transacao_repo: TransacaoRepository, carteira_repo: CarteiraRepository):
        self.transacao_repo = transacao_repo
        self.carteira_repo = carteira_repo

    def depositar(self, endereco: str, codigo_moeda: str, valor: float) -> TransacaoResponse:
        if valor <= 0:
            raise ValueError("Valor do depósito deve ser positivo")
        
        if not self.carteira_repo.buscar_por_endereco(endereco):
            raise ValueError("Carteira não encontrada")

        res = self.transacao_repo.registrar_deposito(endereco, codigo_moeda, valor)
        return TransacaoResponse(**res)

    def sacar(self, endereco: str, codigo_moeda: str, valor: float, chave_privada: str) -> TransacaoResponse:
        if valor <= 0:
            raise ValueError("Valor do saque deve ser positivo")

        carteira = self.carteira_repo.buscar_por_endereco(endereco)
        if not carteira:
            raise ValueError("Carteira não encontrada")
        
        hash_enviado = hashlib.sha256(chave_privada.encode()).hexdigest()
        if hash_enviado != carteira["hash_chave_privada"]:
            raise ValueError("Chave privada inválida")

        taxa_percentual = float(os.getenv("TAXA_SAQUE_PERCENTUAL", "0.01"))
        taxa = valor * taxa_percentual

        saldos = self.carteira_repo.listar_saldos(endereco)
        saldo_moeda = next((s["saldo"] for s in saldos if s["codigo"] == codigo_moeda), 0.0)
        
        if saldo_moeda < (valor + taxa):
             raise ValueError(f"Saldo insuficiente em {codigo_moeda}")

        res = self.transacao_repo.registrar_saque(endereco, codigo_moeda, valor, taxa)
        return TransacaoResponse(**res)
