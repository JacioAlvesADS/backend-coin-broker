
CREATE TABLE IF NOT EXISTS carteira (
    endereco_carteira VARCHAR(64) NOT NULL PRIMARY KEY,
    hash_chave_privada VARCHAR(255) NOT NULL,
    data_criacao TIMESTAMP NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ATIVA'
);


CREATE TABLE IF NOT EXISTS moeda (
    id_moeda SMALLSERIAL PRIMARY KEY,
    codigo VARCHAR(10) NOT NULL UNIQUE, 
    nome VARCHAR(50) NOT NULL,
    tipo VARCHAR(20) NOT NULL 
);

CREATE TABLE IF NOT EXISTS saldo_carteira (
    endereco_carteira VARCHAR(64) NOT NULL,
    id_moeda SMALLINT NOT NULL,
    saldo DECIMAL(20, 8) NOT NULL DEFAULT 0,
    data_atualizacao TIMESTAMP,
    PRIMARY KEY (endereco_carteira, id_moeda),
    FOREIGN KEY (endereco_carteira) REFERENCES carteira(endereco_carteira),
    FOREIGN KEY (id_moeda) REFERENCES moeda(id_moeda)
);

CREATE TABLE IF NOT EXISTS deposito_saque (
    id_movimento BIGSERIAL PRIMARY KEY,
    endereco_carteira VARCHAR(64) NOT NULL,
    id_moeda SMALLINT NOT NULL,
    tipo VARCHAR(10) NOT NULL, 
    valor DECIMAL(20, 8) NOT NULL,
    taxa_valor DECIMAL(20, 8) NOT NULL DEFAULT 0,
    data_hora TIMESTAMP NOT NULL,
    FOREIGN KEY (endereco_carteira) REFERENCES carteira(endereco_carteira),
    FOREIGN KEY (id_moeda) REFERENCES moeda(id_moeda)
);

CREATE TABLE IF NOT EXISTS conversao (
    id_conversao BIGSERIAL PRIMARY KEY,
    endereco_carteira VARCHAR(64) NOT NULL,
    id_moeda_origem SMALLINT NOT NULL,
    id_moeda_destino SMALLINT NOT NULL,
    valor_origem DECIMAL(20, 8) NOT NULL,
    valor_destino DECIMAL(20, 8) NOT NULL,
    taxa_percentual DECIMAL(10, 4) NOT NULL,
    taxa_valor DECIMAL(20, 8) NOT NULL,
    cotacao_utilizada DECIMAL(20, 8) NOT NULL,
    data_hora TIMESTAMP NOT NULL,
    FOREIGN KEY (endereco_carteira) REFERENCES carteira(endereco_carteira),
    FOREIGN KEY (id_moeda_origem) REFERENCES moeda(id_moeda),
    FOREIGN KEY (id_moeda_destino) REFERENCES moeda(id_moeda)
);

CREATE TABLE IF NOT EXISTS transferencia (
    id_transferencia BIGSERIAL PRIMARY KEY,
    endereco_origem VARCHAR(64) NOT NULL,
    endereco_destino VARCHAR(64) NOT NULL,
    id_moeda SMALLINT NOT NULL,
    valor DECIMAL(20, 8) NOT NULL,
    taxa_valor DECIMAL(20, 8) NOT NULL,
    data_hora TIMESTAMP NOT NULL,
    FOREIGN KEY (endereco_origem) REFERENCES carteira(endereco_carteira),
    FOREIGN KEY (endereco_destino) REFERENCES carteira(endereco_carteira),
    FOREIGN KEY (id_moeda) REFERENCES moeda(id_moeda)
);

-- =========================================================
--  População Inicial
-- =========================================================

INSERT INTO moeda (codigo, nome, tipo) VALUES
('BTC', 'Bitcoin', 'CRYPTO'),
('ETH', 'Ethereum', 'CRYPTO'),
('SOL', 'Solana', 'CRYPTO'),
('USD', 'Dólar Americano', 'FIAT')
ON CONFLICT (codigo) DO NOTHING;
