# 🍴 **Sistema de Gestão de Ementas - AAUALG**

Este projeto implementa a gestão digital das ementas semanais dos bares da AAUALG usando uma arquitetura de micro-serviços com Docker. O objetivo é manter a interface web, os dados de ementas e o controlo de acesso isolados e fáceis de gerir.

## 🏗️ Arquitetura do Sistema

O sistema contém três contentores principais e um serviço de gestão adicional:

- **Web Service**: Aplicação Python/Flask que serve a interface pública, o Back-Office e a autenticação JWT.
- **Menu DB**: Base de dados MySQL dedicada aos pratos, aos alérgenos e aos agendamentos das ementas.
- **Access DB**: Base de dados MySQL separada para utilizadores, autenticação e hashes de segurança.
- **phpMyAdmin**: Interface web para gerir as duas bases de dados.

## 🚀 Como Executar

1. Certifica-te de que tens o **Docker** e o **Docker Compose** instalados.
2. Faz clone deste repositório.
3. Abre um terminal na pasta raiz do projeto.
4. Executa o comando:

```bash
docker-compose up --build
```

5. Aguarda até que os serviços estejam prontos. O container web deverá ligar-se automaticamente às bases de dados.

## 🌐 URLs de Acesso

- **Página pública**: `http://localhost:5000`
- **Back-Office**: `http://localhost:5000/login`
- **phpMyAdmin**: `http://localhost:8080`

## 🔐 Credenciais Padrão

- **Utilizador**: `admin`
- **Palavra-passe**: `admin123`

> Recomenda-se alterar a password no primeiro acesso através do painel de administração.

## ✨ Funcionalidades Implementadas

- Interface pública com listagem dinâmica da ementa organizada por data.
- Autenticação JWT com tokens guardados em cookies HTTP-Only.
- Sistema CRUD para gestão de pratos e associação de alérgenos.
- Modais dinâmicos para criação/edição sem recarregar a página.
- Gestão de utilizadores com criação de administradores e alteração de passwords.
- Seeding automático de exemplo no primeiro arranque.

## 🛠️ Tecnologias Utilizadas

- **Backend**: Python 3.9 + Flask
- **Frontend**: HTML5, CSS3, JavaScript Vanilla
- **Bases de Dados**: MySQL 8.0
- **Segurança**: PyJWT, Werkzeug Security (Scrypt)
- **Orquestração**: Docker Compose
