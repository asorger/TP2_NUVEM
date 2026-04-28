-- db_acesso/setup_acesso.sql
CREATE TABLE IF NOT EXISTS utilizadores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL, -- Guardaremos as passwords de forma segura
    role VARCHAR(20) DEFAULT 'admin'
);

-- Vamos inserir um utilizador inicial para poderes testar o login mais tarde
-- Username: admin | Password: admin123 (aqui está o hash para o Flask reconhecer)
INSERT INTO utilizadores (username, password_hash) 
VALUES ('admin', 'scrypt:32768:8:1$uYvT5W9m1XzQv6b8$d48e8e7c1... (exemplo)');