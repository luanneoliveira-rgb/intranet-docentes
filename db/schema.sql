-- Esquema base da Intranet Coordenação Corpo Docente (SQLite)
-- Para criar o banco: sqlite3 db/intranet.db < db/schema.sql
PRAGMA foreign_keys = ON;

CREATE TABLE usuarios (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE,              -- e-mail institucional @impacta.edu.br
    perfil      TEXT NOT NULL CHECK (perfil IN ('professor','coordenacao','secretaria')),
    senha_hash  TEXT NOT NULL                      -- no protótipo de código; depois trocar pelo login institucional
);

CREATE TABLE disciplinas (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome  TEXT NOT NULL UNIQUE
);

-- Cadastro: quais disciplinas cada professor tem (o professor não escolhe no login)
CREATE TABLE professor_disciplina (
    usuario_id    INTEGER NOT NULL REFERENCES usuarios(id),
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id),
    PRIMARY KEY (usuario_id, disciplina_id)
);

-- disciplina_id vazio = aviso geral para todos os professores
CREATE TABLE avisos (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo          TEXT NOT NULL,
    texto           TEXT NOT NULL,
    disciplina_id   INTEGER REFERENCES disciplinas(id),
    data_calendario DATE,                          -- opcional: dia do aviso no calendário
    autor_id        INTEGER NOT NULL REFERENCES usuarios(id),
    criado_em       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Confirmação de leitura: uma linha por professor e aviso
CREATE TABLE leituras (
    aviso_id    INTEGER NOT NULL REFERENCES avisos(id),
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id),
    lido_em     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (aviso_id, usuario_id)
);

CREATE TABLE reunioes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo        TEXT NOT NULL,
    data          DATE NOT NULL,
    hora          TEXT,
    disciplina_id INTEGER REFERENCES disciplinas(id),   -- vazio = todos os professores
    link_meet     TEXT,                                  -- colado pela coordenação
    criador_id    INTEGER NOT NULL REFERENCES usuarios(id)
);

-- Confirmação de presença: ao recusar (vai = 0), o motivo é obrigatório
CREATE TABLE presencas (
    reuniao_id     INTEGER NOT NULL REFERENCES reunioes(id),
    usuario_id     INTEGER NOT NULL REFERENCES usuarios(id),
    vai            INTEGER NOT NULL CHECK (vai IN (0,1)),
    motivo         TEXT,
    respondido_em  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (reuniao_id, usuario_id),
    CHECK (vai = 1 OR (motivo IS NOT NULL AND length(trim(motivo)) > 0))
);

CREATE TABLE atas (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo        TEXT NOT NULL,
    arquivo       TEXT NOT NULL,                   -- caminho do PDF ou Word enviado
    reuniao_id    INTEGER REFERENCES reunioes(id),
    disciplina_id INTEGER REFERENCES disciplinas(id),
    autor_id      INTEGER NOT NULL REFERENCES usuarios(id),
    criado_em     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE documentos (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo     TEXT NOT NULL,
    descricao  TEXT,
    conteudo   TEXT
);

-- ===== Dados de exemplo (apenas para desenvolvimento) =====
INSERT INTO disciplinas (nome) VALUES
 ('Banco de Dados'), ('Programação Orientada a Objetos'),
 ('Engenharia de Software'), ('Redes de Computadores');

INSERT INTO usuarios (nome, email, perfil, senha_hash) VALUES
 ('Coordenação de Exemplo', 'coordenacao@impacta.edu.br', 'coordenacao', 'trocar'),
 ('Secretaria de Exemplo',  'secretaria@impacta.edu.br',  'secretaria',  'trocar'),
 ('Profa. Marina Costa',    'professor@impacta.edu.br',   'professor',   'trocar'),
 ('Prof. Rafael Nunes',     'professor2@impacta.edu.br',  'professor',   'trocar');

INSERT INTO professor_disciplina (usuario_id, disciplina_id) VALUES
 (3,1),(3,2),   -- Marina: Banco de Dados e POO
 (4,3);         -- Rafael: Engenharia de Software

INSERT INTO documentos (titulo, descricao) VALUES
 ('Reembolso','Passo a passo para solicitar o reembolso de despesas.'),
 ('Guia da Prova PAI','Orientações e prazos da prova.'),
 ('Licença sabática','Regras e como solicitar.'),
 ('Bolsa de estudos','Critérios e procedimento.'),
 ('Benefícios (Sesc e Hub Academia)','Como acessar os benefícios.');
