from typing import List
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.carteira_models import Carteira, CarteiraCriada, Saldo

class CarteiraService:
    def __init__(self, carteira_repo: CarteiraRepository):
        self.carteira_repo = carteira_repo

    def criar_carteira(self) -> CarteiraCriada:
        data = self.carteira_repo.criar()
        return CarteiraCriada(**data)

    def listar(self) -> List[Carteira]:
        rows = self.carteira_repo.listar()
        return [Carteira(**r) for r in rows]

    def buscar_por_endereco(self, endereco: str) -> Carteira:
        data = self.carteira_repo.buscar_por_endereco(endereco)
        return Carteira(**data)

    def listar_saldos(self, endereco_carteira: str) -> List[Saldo]:
        self.buscar_por_endereco(endereco_carteira)
        
        rows = self.carteira_repo.listar_saldos(endereco_carteira)
        return [
            Saldo(
                codigo_moeda=r["codigo"],
                nome_moeda=r["nome"],
                saldo=float(r["saldo"]),
                data_atualizacao=r["data_atualizacao"]
            )
            for r in rows
        ]

    def bloquear(self, endereco: str) -> Carteira:
        self.buscar_por_endereco(endereco)
        data = self.carteira_repo.bloquear(endereco)
        return Carteira(**data)