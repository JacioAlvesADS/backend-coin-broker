from datetime import datetime
from typing import Dict, Any

from sqlalchemy import text
from api.persistence.db import get_connection

class ConversaoRepository:
    def _get_id_moeda(self, conn, codigo: str) -> int:
        row = conn.execute(
            text("SELECT id_moeda FROM moeda WHERE codigo = :codigo"),
            {"codigo": codigo}
        ).fetchone()
        if not row:
            raise ValueError(f"Moeda {codigo} não encontrada")
        return row[0]

    def registrar_conversao(
        self,
        endereco: str,
        moeda_origem: str,
        moeda_destino: str,
        valor_origem: float,
        valor_destino: float,
        taxa_valor: float,
        taxa_percentual: float,
        cotacao: float
    ) -> Dict[str, Any]:
        now = datetime.utcnow()
        with get_connection() as conn:
            id_origem = self._get_id_moeda(conn, moeda_origem)
            id_destino = self._get_id_moeda(conn, moeda_destino)

            total_debito = valor_origem + taxa_valor
            
            res_debito = conn.execute(
                text("""
                    UPDATE saldo_carteira
                       SET saldo = saldo - :total,
                           data_atualizacao = :data
                     WHERE endereco_carteira = :endereco
                       AND id_moeda = :id_moeda
                       AND saldo >= :total
                """),
                {
                    "total": total_debito,
                    "data": now,
                    "endereco": endereco,
                    "id_moeda": id_origem
                }
            )
            
            if res_debito.rowcount == 0:
                raise ValueError(f"Saldo insuficiente em {moeda_origem}")

            conn.execute(
                text("""
                    UPDATE saldo_carteira
                       SET saldo = saldo + :valor,
                           data_atualizacao = :data
                     WHERE endereco_carteira = :endereco
                       AND id_moeda = :id_moeda
                """),
                {
                    "valor": valor_destino,
                    "data": now,
                    "endereco": endereco,
                    "id_moeda": id_destino
                }
            )

            conn.execute(
                text("""
                    INSERT INTO conversao (
                        endereco_carteira, id_moeda_origem, id_moeda_destino,
                        valor_origem, valor_destino, taxa_percentual, taxa_valor,
                        cotacao_utilizada, data_hora
                    ) VALUES (
                        :endereco, :id_origem, :id_destino,
                        :val_origem, :val_destino, :taxa_perc, :taxa_val,
                        :cotacao, :data
                    )
                """),
                {
                    "endereco": endereco,
                    "id_origem": id_origem,
                    "id_destino": id_destino,
                    "val_origem": valor_origem,
                    "val_destino": valor_destino,
                    "taxa_perc": taxa_percentual,
                    "taxa_val": taxa_valor,
                    "cotacao": cotacao,
                    "data": now
                }
            )
            
            conversao_id = conn.execute(text("SELECT LASTVAL()")).scalar()

        return {
            "id": conversao_id,
            "moeda_origem": moeda_origem,
            "moeda_destino": moeda_destino,
            "valor_origem": valor_origem,
            "valor_destino": valor_destino,
            "taxa": taxa_valor,
            "data_transacao": now
        }
