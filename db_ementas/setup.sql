-- db_ementas/setup.sql
CREATE TABLE IF NOT EXISTS pratos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    descricao TEXT
);

CREATE TABLE IF NOT EXISTS alergenos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS prato_alergenos (
    prato_id INT,
    alergeno_id INT,
    PRIMARY KEY (prato_id, alergeno_id),
    FOREIGN KEY (prato_id) REFERENCES pratos(id),
    FOREIGN KEY (alergeno_id) REFERENCES alergenos(id)
);

CREATE TABLE IF NOT EXISTS ementa_semanal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dia_semana ENUM('Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira', 'Sexta-feira') NOT NULL,
    prato_id INT,
    FOREIGN KEY (prato_id) REFERENCES pratos(id)
);

-- Vamos já inserir alguns dados de teste para a ementa do enunciado
INSERT INTO pratos (nome) VALUES ('Hambúrgueres Austos'), ('Bacalhau com Natas'), ('Perna de Peru Estufada'), ('Strogonoff de Porco'), ('Legumes à Brás');
INSERT INTO ementa_semanal (dia_semana, prato_id) VALUES 
('Segunda-feira', 1), ('Terça-feira', 2), ('Quarta-feira', 3), ('Quinta-feira', 4), ('Sexta-feira', 5);