CREATE DATABASE IF NOT EXISTS condominio
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE condominio;

CREATE TABLE IF NOT EXISTS blocos (
    id            INT         AUTO_INCREMENT PRIMARY KEY,
    identificador VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS unidades (
    id       INT                   AUTO_INCREMENT PRIMARY KEY,
    numero   VARCHAR(20)           NOT NULL,
    status   ENUM('vago','ocupado') NOT NULL DEFAULT 'vago',
    bloco_id INT                   NOT NULL,
    CONSTRAINT fk_unidade_bloco FOREIGN KEY (bloco_id)
        REFERENCES blocos(id),
    CONSTRAINT uq_numero_bloco UNIQUE (numero, bloco_id)
);

CREATE TABLE IF NOT EXISTS proprietarios (
    id       INT          AUTO_INCREMENT PRIMARY KEY,
    nome     VARCHAR(255) NOT NULL,
    cpf_cnpj VARCHAR(18)  NOT NULL UNIQUE,
    email    VARCHAR(255) NOT NULL,
    telefone VARCHAR(20)  NOT NULL
);

CREATE TABLE IF NOT EXISTS proprietario_unidade (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    proprietario_id INT NOT NULL,
    unidade_id      INT NOT NULL,
    CONSTRAINT fk_pu_proprietario FOREIGN KEY (proprietario_id)
        REFERENCES proprietarios(id),
    CONSTRAINT fk_pu_unidade FOREIGN KEY (unidade_id)
        REFERENCES unidades(id),
    CONSTRAINT uq_unidade UNIQUE (unidade_id)
);
