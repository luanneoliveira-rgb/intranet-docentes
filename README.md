# Intranet Coordenação Corpo Docente

**Equipe do Projeto de Extensão — Centro Universitário Impacta**

## Descrição

Plataforma intranet responsiva que centraliza e automatiza a comunicação entre coordenação, professores e secretaria, reduzindo o tempo gasto com agendamentos manuais e melhorando o acompanhamento das atividades docentes. A plataforma também consolida as entregas exigidas pelo MEC, como atas de reuniões e registros de procedimentos.

- **Projeto:** Intranet Coordenação Corpo Docente (Equipe Intranet — Bloco Luanne)
- **Carga horária:** 120 h
- **Período de execução:** 16/10/2026 a 04/12/2026

## Integrantes da equipe

- Gabrielly Campos Buganca - RA: 2500214
- Giovanna Rodrigues Pereira - RA: 2500628
- Luanne Teles de Oliveira - RA: 2301320

## Perfis de usuário

| Perfil | O que faz |
|---|---|
| Professor | Vê os avisos gerais e os das suas disciplinas, confirma a leitura e confirma ou recusa presença nas reuniões (informando o motivo). Não publica avisos |
| Coordenação | Visão geral: publica avisos gerais e por disciplina, coloca avisos no calendário, cadastra reuniões com o link do Meet, registra atas e vê quem leu cada aviso e quem vai às reuniões |
| Secretaria | Registra atas e publica avisos no mural e no calendário (gerais e por disciplina) |

As disciplinas de cada professor vêm do cadastro: o professor não escolhe nada no login.

## Funcionalidades previstas

- **Autenticação:** login institucional e controle de acesso por perfil
- **Mural e calendário diário:** avisos gerais e por disciplina, com histórico, busca e avisos vinculados a datas do calendário
- **Confirmação de leitura:** o professor confirma e a coordenação acompanha quem leu
- **Reuniões e atas:** reuniões com link do Google Meet, confirmação de presença com motivo e repositório de atas com busca
- **Base de procedimentos e políticas:** tutoriais e documentos institucionais, com busca por palavras-chave

## Requisitos técnicos

- Interface responsiva (smartphones, tablets e desktops), priorizando a experiência mobile
- Autenticação com login institucional e controle de acesso por perfil (professor, coordenação, secretaria)
- Criptografia de dados sensíveis
- Exportação de relatórios

## Fora do escopo

- Aplicativo nativo (a solução é uma aplicação web responsiva)
- Gestão financeira ou de recursos humanos
- Integração com sistemas de terceiros além do Google Calendar e do Google Meet (Outlook fica fora da versão inicial)

## Fases do projeto

1. Levantamento de requisitos
2. Prototipação e design
3. Desenvolvimento iterativo
4. Testes e validação
5. Treinamento e implantação
6. Avaliação e monitoramento

## Tecnologias

- Linguagem e framework: Python e Flask
- Banco de dados: SQLite
- Controle de versão: Git e GitHub

## Estrutura de diretórios

- `app.py` — aplicação Flask (ponto de entrada)
- `criar_banco.py` — cria o banco de dados a partir do esquema
- `templates/` — páginas HTML (login, início e páginas restritas)
- `static/` — estilos (CSS)
- `db/schema.sql` — esquema do banco e dados de exemplo
- `requirements.txt` — dependências do Python
- `docs/` — documentação do projeto (visão e escopo, protótipos, relatórios)

## Como executar

1. Clone o repositório:

   ```bash
   git clone https://github.com/luanneoliveira-rgb/intranet-docentes.git
   cd intranet-docentes
   ```

2. Crie e ative o ambiente virtual:

   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Linux ou macOS
   ```

3. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

4. Crie o banco de dados:

   ```bash
   python criar_banco.py
   ```

5. Execute a aplicação e abra http://127.0.0.1:5000 no navegador (entre com `professor@impacta.edu.br` e a senha `senha123`; também há `professor2@`, `coordenacao@` e `secretaria@`):

   ```bash
   flask --app app run --debug
   ```

## Como contribuir

1. Atualize a `main`: `git checkout main` e `git pull`.
2. Crie uma branch para a sua tarefa: `git checkout -b feat/nome-da-tarefa`.
3. Faça commits curtos: `git commit -m "Adiciona tela de login"`.
4. Envie a branch: `git push -u origin feat/nome-da-tarefa`.
5. Abra um Pull Request no GitHub para a `main`. Ninguém commita direto na `main`.
