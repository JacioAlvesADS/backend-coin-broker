import secrets
import hashlib
from datetime import datetime
from typing import Dict, Any, List

from sqlalchemy import text
from api.persistence.db import get_connection

class CarteiraRepository:
    def criar(self) -> Dict[str, Any]:
        private_key = secrets.token_hex(32)
        public_key = secrets.token_hex(16)
        endereco = hashlib.sha256(public_key.encode()).hexdigest()[:32]
        
        private_key_hash = hashlib.sha256(private_key.encode()).hexdigest()
        
        now = datetime.utcnow()

        with get_connection() as conn:
            conn.execute(
                text("""
                    INSERT INTO carteira (endereco_carteira, hash_chave_privada, data_criacao, status)
                    VALUES (:endereco, :hash_key, :data, 'ATIVA')
                """),
                {
                    "endereco": endereco,
                    "hash_key": private_key_hash,
                    "data": now
                }
            )

            moedas = conn.execute(text("SELECT id_moeda FROM moeda")).fetchall()
            
            for (id_moeda,) in moedas:
                conn.execute(
                    text("""
                        INSERT INTO saldo_carteira (endereco_carteira, id_moeda, saldo, data_atualizacao)
                        VALUES (:endereco, :id_moeda, 0, :data)
                    """),
                    {
                        "endereco": endereco,
                        "id_moeda": id_moeda,
                        "data": now
                    },
                )

        return {
            "endereco_carteira": endereco,
            "chave_privada": private_key,
            "data_criacao": now,
            "status": "ATIVA"
        }

    def listar(self) -> List[Dict[str, Any]]:
        with get_connection() as conn:
            rows = conn.execute(text("SELECT * FROM carteira")).mappings().all()
        return [dict(r) for r in rows]

    def buscar_por_endereco(self, endereco: str) -> Dict[str, Any]:
        with get_connection() as conn:
            row = conn.execute(
                text("SELECT * FROM carteira WHERE endereco_carteira = :endereco"),
                {"endereco": endereco}
            ).mappings().first()
            
        if not row:
            raise ValueError("Carteira não encontrada")
        return dict(row)

    def listar_saldos(self, endereco_carteira: str) -> List[Dict[str, Any]]:
        with get_connection() as conn:
            rows = conn.execute(
                text("""
                    SELECT m.codigo, m.nome, s.saldo, s.data_atualizacao
                      FROM saldo_carteira s
                      JOIN moeda m ON s.id_moeda = m.id_moeda
                     WHERE s.endereco_carteira = :endereco
                """),
                {"endereco": endereco_carteira},
            ).mappings().all()

        return [dict(r) for r in rows]

    def bloquear(self, endereco: str) -> Dict[str, Any]:
        with get_connection() as conn:
            conn.execute(
                text("UPDATE carteira SET status = 'BLOQUEADA' WHERE endereco_carteira = :endereco"),
                {"endereco": endereco}
            )
            return self.buscar_por_endereco(endereco)