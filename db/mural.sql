-- Pastas 04 e 05: mural de avisos, calendário e confirmação de leitura.
-- Recria as tabelas avisos e leituras e carrega avisos de exemplo.
DROP TABLE IF EXISTS leituras;
DROP TABLE IF EXISTS avisos;

CREATE TABLE avisos (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo          TEXT NOT NULL,
    texto           TEXT NOT NULL,
    disciplina_id   INTEGER REFERENCES disciplinas(id),   -- NULL = aviso geral
    data_calendario TEXT,                                  -- AAAA-MM-DD, opcional
    autor_id        INTEGER NOT NULL REFERENCES usuarios(id),
    criado_em       TEXT NOT NULL
);

CREATE TABLE leituras (
    aviso_id   INTEGER NOT NULL REFERENCES avisos(id),
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    lido_em    TEXT NOT NULL,
    PRIMARY KEY (aviso_id, usuario_id)
);

INSERT INTO avisos (titulo, texto, disciplina_id, data_calendario, autor_id, criado_em) VALUES
('Entrega das notas do bimestre',
 'Lembrando que o lançamento das notas deve ser feito até o dia 4 de dezembro.',
 NULL, '2026-12-04',
 (SELECT id FROM usuarios WHERE email = 'coordenacao@impacta.edu.br'), '2026-11-24 09:00'),
('Recesso de fim de ano',
 'A secretaria funcionará em horário reduzido entre 21 e 31 de dezembro.',
 NULL, NULL,
 (SELECT id FROM usuarios WHERE email = 'secretaria@impacta.edu.br'), '2026-11-25 10:30'),
('Prova de Banco de Dados',
 'A prova será aplicada no laboratório 3. Enviem as questões à coordenação até sexta.',
 (SELECT id FROM disciplinas WHERE nome = 'Banco de Dados'), '2026-12-01',
 (SELECT id FROM usuarios WHERE email = 'coordenacao@impacta.edu.br'), '2026-11-26 14:00'),
('Projeto final de POO',
 'As apresentações dos projetos finais serão no dia 2 de dezembro, no auditório.',
 (SELECT id FROM disciplinas WHERE nome = 'Programação Orientada a Objetos'), '2026-12-02',
 (SELECT id FROM usuarios WHERE email = 'secretaria@impacta.edu.br'), '2026-11-26 16:20'),
('Revisão do plano de ensino',
 'Atualizem o plano de ensino de Engenharia de Software no portal até o dia 30.',
 (SELECT id FROM disciplinas WHERE nome = 'Engenharia de Software'), '2026-11-30',
 (SELECT id FROM usuarios WHERE email = 'coordenacao@impacta.edu.br'), '2026-11-27 08:15'),
('Manutenção da rede do laboratório',
 'O laboratório de Redes ficará fechado para manutenção na quarta-feira.',
 (SELECT id FROM disciplinas WHERE nome = 'Redes de Computadores'), '2026-12-02',
 (SELECT id FROM usuarios WHERE email = 'secretaria@impacta.edu.br'), '2026-11-27 11:00');

-- Uma leitura de exemplo, para o painel da coordenação não começar vazio.
INSERT INTO leituras (aviso_id, usuario_id, lido_em)
SELECT 1, id, '2026-11-24 15:40' FROM usuarios WHERE email = 'professor@impacta.edu.br';
