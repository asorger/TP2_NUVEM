-- Garante que usamos o charset correto para suportar caracteres especiais se necessário
SET NAMES utf8mb4;

-- Criar a base de dados se ela não for criada automaticamente pelo Docker
CREATE DATABASE IF NOT EXISTS db_acesso;
USE db_acesso;

-- Criar a tabela de utilizadores
CREATE TABLE IF NOT EXISTS utilizadores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Inserir o utilizador admin com o hash fornecido
-- Usamos INSERT IGNORE para que, se reiniciares o contentor, ele não dê erro por o admin já existir
INSERT IGNORE INTO utilizadores (username, password_hash) 
VALUES (
    'admin', 
    'scrypt:32768:8:1$iNVzySqpzw7E5tKl$8d278422f9adb4f3c77a93c0b46a56913f23757a75111aaf33487ad5e96d66e8e7f0b30801e4e21be21cec621b982b3c2f9eb1e00680fc33a7d869086079bd2b'
);