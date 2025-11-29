import os
import hashlib
import httpx
from api.persistence.repositories.conversao_repository import ConversaoRepository
from api.persistence.repositories.carteira_repository import CarteiraRepository
from api.models.conversao_models import ConversaoResponse

class ConversaoService:
    def __init__(self, conversao_repo: ConversaoRepository, carteira_repo: CarteiraRepository):
        self.conversao_repo = conversao_repo
        self.carteira_repo = carteira_repo

    def _get_usd_price(self, currency: str) -> float:
        if currency == "USD":
            return 1.0
        
        url = f"https://api.coinbase.com/v2/prices/{currency}-USD/spot"
        try:
            with httpx.Client() as client:
                resp = client.get(url)
                resp.raise_for_status()
                data = resp.json()
                return float(data["data"]["amount"])
        except Exception as e:
            raise RuntimeError(f"Erro ao obter cotação para {currency}: {e}")

    def converter(
        self,
        endereco: str,
        moeda_origem: str,
        moeda_destino: str,
        valor_origem: float,
        chave_privada: str
    ) -> ConversaoResponse:
        if valor_origem <= 0:
            raise ValueError("Valor deve ser positivo")
        
        if moeda_origem == moeda_destino:
            raise ValueError("Moedas devem ser diferentes")

        carteira = self.carteira_repo.buscar_por_endereco(endereco)
        if not carteira:
            raise ValueError("Carteira não encontrada")

        hash_enviado = hashlib.sha256(chave_privada.encode()).hexdigest()
        if hash_enviado != carteira["hash_chave_privada"]:
            raise ValueError("Chave privada inválida")

        price_origem = self._get_usd_price(moeda_origem)
        price_destino = self._get_usd_price(moeda_destino)

        valor_usd = valor_origem * price_origem
        
        valor_destino_bruto = valor_usd / price_destino
        
        cotacao = price_origem / price_destino

        taxa_percentual = float(os.getenv("TAXA_CONVERSAO_PERCENTUAL", "0.02"))
        taxa_valor_origem = valor_origem * taxa_percentual
        
        total_debito_origem = valor_origem + taxa_valor_origem

        saldos = self.carteira_repo.listar_saldos(endereco)
        saldo_origem = next((s["saldo"] for s in saldos if s["codigo"] == moeda_origem), 0.0)

        if saldo_origem < total_debito_origem:
            raise ValueError(f"Saldo insuficiente em {moeda_origem}")

        res = self.conversao_repo.registrar_conversao(
            endereco,
            moeda_origem,
            moeda_destino,
            valor_origem,
            valor_destino_bruto,
            taxa_valor_origem,
            taxa_percentual,
            cotacao
        )
        return ConversaoResponse(**res)
