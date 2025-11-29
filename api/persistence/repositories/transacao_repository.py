from datetime import datetime
from typing import Dict, Any

from sqlalchemy import text
from api.persistence.db import get_connection

class TransacaoRepository:
    def _get_id_moeda(self, conn, codigo: str) -> int:
        row = conn.execute(
            text("SELECT id_moeda FROM moeda WHERE codigo = :codigo"),
            {"codigo": codigo}
        ).fetchone()
        if not row:
            raise ValueError(f"Moeda {codigo} não encontrada")
        return row[0]

    def registrar_deposito(self, endereco: str, codigo_moeda: str, valor: float) -> Dict[str, Any]:
        now = datetime.utcnow()
        with get_connection() as conn:
            id_moeda = self._get_id_moeda(conn, codigo_moeda)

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
                    "endereco": endereco,
                    "id_moeda": id_moeda
                }
            )

            conn.execute(
                text("""
                    INSERT INTO deposito_saque (
                        endereco_carteira, id_moeda, tipo, valor, taxa_valor, data_hora
                    ) VALUES (
                        :endereco, :id_moeda, 'DEPOSITO', :valor, 0, :data
                    )
                """),
                {
                    "endereco": endereco,
                    "id_moeda": id_moeda,
                    "valor": valor,
                    "data": now
                }
            )
            
            transacao_id = conn.execute(text("SELECT LASTVAL()")).scalar()
            
            saldo_row = conn.execute(
                text("SELECT saldo FROM saldo_carteira WHERE endereco_carteira = :e AND id_moeda = :m"),
                {"e": endereco, "m": id_moeda}
            ).fetchone()
            saldo = saldo_row[0] if saldo_row else 0.0

        return {
            "id": transacao_id,
            "tipo": "DEPOSITO",
            "codigo_moeda": codigo_moeda,
            "valor": valor,
            "taxa": 0.0,
            "data_transacao": now,
            "saldo_atual": float(saldo)
        }

    def registrar_saque(self, endereco: str, codigo_moeda: str, valor: float, taxa: float) -> Dict[str, Any]:
        now = datetime.utcnow()
        with get_connection() as conn:
            id_moeda = self._get_id_moeda(conn, codigo_moeda)
            
            total_debito = valor + taxa

            result = conn.execute(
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
                    "id_moeda": id_moeda
                }
            )
            
            if result.rowcount == 0:
                raise ValueError("Saldo insuficiente")

            conn.execute(
                text("""
                    INSERT INTO deposito_saque (
                        endereco_carteira, id_moeda, tipo, valor, taxa_valor, data_hora
                    ) VALUES (
                        :endereco, :id_moeda, 'SAQUE', :valor, :taxa, :data
                    )
                """),
                {
                    "endereco": endereco,
                    "id_moeda": id_moeda,
                    "valor": valor,
                    "taxa": taxa,
                    "data": now
                }
            )
            
            transacao_id = conn.execute(text("SELECT LASTVAL()")).scalar()
            
            saldo_row = conn.execute(
                text("SELECT saldo FROM saldo_carteira WHERE endereco_carteira = :e AND id_moeda = :m"),
                {"e": endereco, "m": id_moeda}
            ).fetchone()
            saldo = saldo_row[0] if saldo_row else 0.0

        return {
            "id": transacao_id,
            "tipo": "SAQUE",
            "codigo_moeda": codigo_moeda,
            "valor": valor,
            "taxa": taxa,
            "data_transacao": now,
            "saldo_atual": float(saldo)
        }
