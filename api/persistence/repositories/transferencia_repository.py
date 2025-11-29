from datetime import datetime
from typing import Dict, Any

from sqlalchemy import text
from api.persistence.db import get_connection

class TransferenciaRepository:
    def _get_id_moeda(self, conn, codigo: str) -> int:
        row = conn.execute(
            text("SELECT id_moeda FROM moeda WHERE codigo = :codigo"),
            {"codigo": codigo}
        ).fetchone()
        if not row:
            raise ValueError(f"Moeda {codigo} não encontrada")
        return row[0]

    def registrar_transferencia(
        self,
        endereco_origem: str,
        endereco_destino: str,
        codigo_moeda: str,
        valor: float,
        taxa: float
    ) -> Dict[str, Any]:
        now = datetime.utcnow()
        with get_connection() as conn:
            id_moeda = self._get_id_moeda(conn, codigo_moeda)

            total_debito = valor + taxa
            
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
                    "endereco": endereco_origem,
                    "id_moeda": id_moeda
                }
            )
            
            if res_debito.rowcount == 0:
                raise ValueError(f"Saldo insuficiente em {codigo_moeda}")

            conn.execute(
                text("""
                    UPDATE saldo_carteira
                       SET saldo = saldo + :valor,
                           data_atualizacao = :data
                     WHERE endereco_carteira = :endereco
                       AND id_moeda = :id_moeda
                """),
                {
                    "valor": valor,
                    "data": now,
                    "endereco": endereco_destino,
                    "id_moeda": id_moeda
                }
            )

            conn.execute(
                text("""
                    INSERT INTO transferencia (
                        endereco_origem, endereco_destino, id_moeda,
                        valor, taxa_valor, data_hora
                    ) VALUES (
                        :origem, :destino, :id_moeda,
                        :valor, :taxa, :data
                    )
                """),
                {
                    "origem": endereco_origem,
                    "destino": endereco_destino,
                    "id_moeda": id_moeda,
                    "valor": valor,
                    "taxa": taxa,
                    "data": now
                }
            )
            
            transf_id = conn.execute(text("SELECT LASTVAL()")).scalar()

        return {
            "id": transf_id,
            "endereco_origem": endereco_origem,
            "endereco_destino": endereco_destino,
            "codigo_moeda": codigo_moeda,
            "valor": valor,
            "taxa": taxa,
            "data_transacao": now
        }
