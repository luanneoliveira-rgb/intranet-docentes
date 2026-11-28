-- Pasta 06: base de procedimentos e políticas.
-- Recria a tabela documentos e carrega 5 documentos de exemplo.
-- Os textos são de exemplo: a coordenação deve substituí-los pelos documentos oficiais.
DROP TABLE IF EXISTS documentos;
CREATE TABLE documentos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo        TEXT NOT NULL,
    categoria     TEXT NOT NULL,
    resumo        TEXT NOT NULL,
    conteudo      TEXT NOT NULL,
    atualizado_em TEXT NOT NULL
);

INSERT INTO documentos (titulo, categoria, resumo, conteudo, atualizado_em) VALUES
('Reembolso de despesas',
 'Financeiro',
 'Como pedir reembolso de despesas feitas a serviço da instituição.',
 'Quem pode pedir: professores e coordenadores que tiveram despesas autorizadas previamente.

Passo a passo:
1. Peça autorização à coordenação antes de gastar.
2. Guarde as notas fiscais ou recibos originais, com o nome da instituição.
3. Preencha o formulário de reembolso e anexe os comprovantes.
4. Entregue à secretaria em até 30 dias após a despesa.
5. O pagamento é feito na folha do mês seguinte à aprovação.

Despesas sem autorização prévia ou sem comprovante não são reembolsadas.

(Conteúdo de exemplo.)',
 '2026-11-20'),
('Prova PAI',
 'Avaliação',
 'Regras de elaboração, aplicação e entrega das notas da prova PAI.',
 'A prova PAI é a avaliação integrada aplicada a todas as turmas no fim de cada bimestre.

Prazos:
- Envio das questões à coordenação: 15 dias antes da aplicação.
- Revisão pela coordenação: até 7 dias antes.
- Lançamento das notas: até 5 dias úteis após a aplicação.

Regras:
1. Cada professor envia no mínimo 5 questões da sua disciplina.
2. As questões seguem o modelo de formatação disponível na intranet.
3. A prova de reposição só vale com justificativa aceita pela coordenação.

(Conteúdo de exemplo.)',
 '2026-11-18'),
('Licença sabática',
 'Recursos docentes',
 'Condições e etapas para solicitar licença sabática.',
 'A licença sabática é o afastamento remunerado para qualificação, pesquisa ou estudos.

Requisitos:
- Tempo mínimo de casa definido pela instituição.
- Projeto de estudo ou pesquisa aprovado pela coordenação.
- Plano de cobertura das aulas durante o afastamento.

Como solicitar:
1. Envie o projeto e o plano de cobertura à coordenação com 90 dias de antecedência.
2. A coordenação encaminha o pedido à direção acadêmica.
3. A resposta é dada por escrito em até 30 dias.

(Conteúdo de exemplo.)',
 '2026-11-15'),
('Bolsa de estudos',
 'Benefícios',
 'Quem tem direito à bolsa de estudos para docentes e como solicitar.',
 'Docentes em exercício podem pedir bolsa para cursos de pós-graduação e de formação continuada.

Como funciona:
1. Verifique se o curso está na lista de cursos conveniados.
2. Preencha o formulário de solicitação de bolsa.
3. Anexe a carta de aceite ou a comprovação de matrícula.
4. A secretaria encaminha o pedido para análise.

O percentual da bolsa depende do tempo de casa e da área do curso. A bolsa é renovada a cada semestre mediante comprovação de frequência e notas.

(Conteúdo de exemplo.)',
 '2026-11-12'),
('Benefícios dos docentes',
 'Benefícios',
 'Resumo dos benefícios oferecidos aos professores.',
 'Benefícios previstos para o corpo docente:
- Vale-refeição ou vale-alimentação.
- Plano de saúde, com opção de inclusão de dependentes.
- Auxílio para participação em congressos, mediante aprovação.
- Desconto em cursos da instituição.

Dúvidas sobre valores e carências devem ser enviadas à secretaria da coordenação.

(Conteúdo de exemplo.)',
 '2026-11-10');
