SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS db_ementas;
USE db_ementas;

-- 1. Estrutura das Tabelas (Sem alterações, apenas garantindo a criação)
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
    FOREIGN KEY (prato_id) REFERENCES pratos(id) ON DELETE CASCADE,
    FOREIGN KEY (alergeno_id) REFERENCES alergenos(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ementa_semanal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    data DATE NOT NULL,
    prato_id INT,
    FOREIGN KEY (prato_id) REFERENCES pratos(id) ON DELETE SET NULL
);

-- 2. Inserção de Alérgenos (Lista Expandida)
INSERT IGNORE INTO alergenos (id, nome) VALUES 
(1, 'Glúten'), 
(2, 'Lactose'), 
(3, 'Ovos'), 
(4, 'Peixe'), 
(5, 'Marisco'), 
(6, 'Soja'), 
(7, 'Frutos de Casca Rija');

-- 3. Inserção de Pratos Variados
INSERT IGNORE INTO pratos (id, nome) VALUES 
(1, 'Hambúrguer Gourmet em Bolo do Caco'),
(2, 'Bacalhau Gratinado com Natas'),
(3, 'Caril de Frango com Arroz Basmati'),
(4, 'Esparguete à Bolonhesa'),
(5, 'Arroz de Marisco Malandrinho'),
(6, 'Lasanha de Vegetais e Tofu'),
(7, 'Feijoada à Transmontana');

-- 4. Associação de Pratos aos Alérgenos (Relação Muitos-para-Muitos)
INSERT IGNORE INTO prato_alergenos (prato_id, alergeno_id) VALUES 
(1, 1), (1, 3), -- Hambúrguer: Glúten (pão) e Ovos (molho)
(2, 2), (2, 4), -- Bacalhau: Lactose (natas) e Peixe
(3, 6),         -- Caril: Soja
(4, 1),         -- Esparguete: Glúten
(5, 5),         -- Arroz Marisco: Marisco
(6, 1), (6, 2), -- Lasanha Veg: Glúten e Lactose
(7, 6);         -- Feijoada: Soja (chouriços processados)

-- 5. Agendamento da Semana Inteira (Abril/Maio 2026)
INSERT IGNORE INTO ementa_semanal (data, prato_id) VALUES 
('2026-04-27', 1), -- Segunda-feira
('2026-04-28', 2), -- Terça-feira
('2026-04-29', 3), -- Quarta-feira
('2026-04-30', 4), -- Quinta-feira
('2026-05-01', 5), -- Sexta-feira
('2026-05-02', 6), -- Sábado
('2026-05-03', 7); -- Domingo