-- Pasta 03: reuniões, confirmação de presença e atas.
-- Recria as tabelas e carrega reuniões de exemplo (os links do Meet são fictícios).
DROP TABLE IF EXISTS presencas;
DROP TABLE IF EXISTS atas;
DROP TABLE IF EXISTS reunioes;

CREATE TABLE reunioes (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo        TEXT NOT NULL,
    data          TEXT NOT NULL,                              -- AAAA-MM-DD
    hora          TEXT NOT NULL,                              -- HH:MM
    disciplina_id INTEGER REFERENCES disciplinas(id),         -- NULL = reunião geral
    link_meet     TEXT NOT NULL,
    criado_por    INTEGER NOT NULL REFERENCES usuarios(id),
    criado_em     TEXT NOT NULL
);

CREATE TABLE presencas (
    reuniao_id    INTEGER NOT NULL REFERENCES reunioes(id),
    usuario_id    INTEGER NOT NULL REFERENCES usuarios(id),
    vai           INTEGER NOT NULL CHECK (vai IN (0, 1)),
    motivo        TEXT,
    respondido_em TEXT NOT NULL,
    PRIMARY KEY (reuniao_id, usuario_id),
    CHECK (vai = 1 OR (motivo IS NOT NULL AND length(trim(motivo)) > 0))  -- recusa exige motivo
);

CREATE TABLE atas (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo        TEXT NOT NULL,
    reuniao_id    INTEGER REFERENCES reunioes(id),
    disciplina_id INTEGER REFERENCES disciplinas(id),         -- NULL = ata geral
    arquivo_nome  TEXT NOT NULL,                              -- nome original, para mostrar
    arquivo_salvo TEXT NOT NULL,                              -- nome gravado na pasta uploads/atas
    enviado_por   INTEGER NOT NULL REFERENCES usuarios(id),
    enviado_em    TEXT NOT NULL
);

INSERT INTO reunioes (titulo, data, hora, disciplina_id, link_meet, criado_por, criado_em) VALUES
('Reunião geral de fim de semestre', '2026-12-03', '19:00', NULL,
 'https://meet.google.com/abc-defg-hij',
 (SELECT id FROM usuarios WHERE email = 'coordenacao@impacta.edu.br'), '2026-11-26 10:00'),
('Alinhamento de Banco de Dados', '2026-12-01', '18:30',
 (SELECT id FROM disciplinas WHERE nome = 'Banco de Dados'),
 'https://meet.google.com/klm-nopq-rst',
 (SELECT id FROM usuarios WHERE email = 'coordenacao@impacta.edu.br'), '2026-11-26 10:10'),
('Planejamento de Engenharia de Software', '2026-12-02', '20:00',
 (SELECT id FROM disciplinas WHERE nome = 'Engenharia de Software'),
 'https://meet.google.com/uvw-xyza-bcd',
 (SELECT id FROM usuarios WHERE email = 'coordenacao@impacta.edu.br'), '2026-11-27 09:00');

-- Uma resposta de exemplo, para o painel da coordenação não começar vazio.
INSERT INTO presencas (reuniao_id, usuario_id, vai, motivo, respondido_em)
SELECT 1, id, 0, 'Estarei em banca de TCC no mesmo horário.', '2026-11-27 12:00'
FROM usuarios WHERE email = 'professor2@impacta.edu.br';
