import calendar
import os
import sqlite3
import unicodedata
import uuid
from datetime import date, datetime
from functools import wraps

from flask import (Flask, flash, g, redirect, render_template, request, send_from_directory,
                   session, url_for)
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
# Em produção, defina a variável de ambiente SECRET_KEY. Este valor é só para desenvolvimento.
app.secret_key = os.environ.get("SECRET_KEY", "dev-troque-esta-chave")
DB = "db/intranet.db"
DOMINIO = "@impacta.edu.br"
PASTA_ATAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "atas")
EXTENSOES_ATA = {"pdf", "doc", "docx"}
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # atas de até 10 MB


# ---------- Banco de dados ----------
def conectar():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def fechar_banco(_erro):
    con = g.pop("db", None)
    if con is not None:
        con.close()


# ---------- Usuário logado ----------
def usuario_atual():
    """Retorna o usuário logado (dict com id, nome, email, perfil, disciplinas) ou None."""
    uid = session.get("usuario_id")
    if uid is None:
        return None
    con = conectar()
    u = con.execute("SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (uid,)).fetchone()
    if u is None:
        return None
    # As disciplinas vêm do cadastro; o professor não escolhe nada no login.
    # Coordenação e secretaria enxergam todas as disciplinas.
    if u["perfil"] == "professor":
        linhas = con.execute(
            "SELECT d.id, d.nome FROM disciplinas d "
            "JOIN professor_disciplina pd ON pd.disciplina_id = d.id "
            "WHERE pd.usuario_id = ? ORDER BY d.nome", (u["id"],)).fetchall()
    else:
        linhas = con.execute("SELECT id, nome FROM disciplinas ORDER BY nome").fetchall()
    return {**dict(u), "disciplinas": [dict(l) for l in linhas]}


def login_obrigatorio(f):
    @wraps(f)
    def interno(*args, **kwargs):
        if usuario_atual() is None:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return interno


def perfil_obrigatorio(*perfis):
    """Bloqueia a página para quem não tem um dos perfis informados."""
    def decorador(f):
        @wraps(f)
        def interno(*args, **kwargs):
            u = usuario_atual()
            if u is None:
                return redirect(url_for("login"))
            if u["perfil"] not in perfis:
                return render_template("acesso_negado.html", usuario=u), 403
            return f(*args, **kwargs)
        return interno
    return decorador


@app.context_processor
def injetar_usuario():
    return {"usuario": usuario_atual()}


# ---------- Rotas ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        if not email.endswith(DOMINIO):
            flash("Use o e-mail institucional (" + DOMINIO + ").")
            return render_template("login.html"), 400
        u = conectar().execute("SELECT id, senha_hash FROM usuarios WHERE email = ?", (email,)).fetchone()
        if u is None or not check_password_hash(u["senha_hash"], senha):
            flash("E-mail ou senha incorretos.")
            return render_template("login.html"), 401
        session.clear()
        session["usuario_id"] = u["id"]
        return redirect(url_for("inicio"))
    return render_template("login.html")


@app.route("/sair")
def sair():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_obrigatorio
def inicio():
    return render_template("inicio.html")


# Exemplo de página restrita por perfil. Giovanna e Gabrielly usam o mesmo decorador
# para proteger as telas de publicar aviso, cadastrar reunião e subir ata.
@app.route("/publicar")
@perfil_obrigatorio("coordenacao", "secretaria")
def publicar():
    return render_template("publicar_exemplo.html")


# ---------- Procedimentos e políticas (pasta 06) ----------
def normalizar(texto):
    """Minúsculas e sem acento, para a busca achar 'licenca' em 'Licença'."""
    sem_acento = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn").lower()


@app.route("/documentos")
@login_obrigatorio
def documentos():
    termo = request.args.get("q", "").strip()
    todos = conectar().execute(
        "SELECT id, titulo, categoria, resumo, conteudo, atualizado_em "
        "FROM documentos ORDER BY titulo").fetchall()
    if termo:
        palavras = normalizar(termo).split()
        todos = [d for d in todos
                 if all(p in normalizar(d["titulo"] + " " + d["categoria"] + " " +
                                        d["resumo"] + " " + d["conteudo"]) for p in palavras)]
    return render_template("documentos.html", documentos=todos, termo=termo)


@app.route("/documentos/<int:doc_id>")
@login_obrigatorio
def documento(doc_id):
    d = conectar().execute("SELECT * FROM documentos WHERE id = ?", (doc_id,)).fetchone()
    if d is None:
        return render_template("acesso_negado.html", usuario=usuario_atual()), 404
    return render_template("documento.html", documento=d)


# ---------- Mural, calendário e confirmação de leitura (pastas 04 e 05) ----------
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
         "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def data_br(texto):
    """'2026-12-04' -> '04/12/2026'."""
    try:
        return date.fromisoformat(texto).strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return ""


def buscar_avisos(u, termo="", prefixo_data="", dia=""):
    """Avisos que o usuário pode ver: o professor vê os gerais e os das suas disciplinas;
    coordenação e secretaria veem todos. Mais recentes primeiro."""
    sql = ("SELECT a.id, a.titulo, a.texto, a.disciplina_id, a.data_calendario, a.criado_em, "
           "d.nome AS disciplina, us.nome AS autor "
           "FROM avisos a LEFT JOIN disciplinas d ON d.id = a.disciplina_id "
           "JOIN usuarios us ON us.id = a.autor_id WHERE 1 = 1")
    params = []
    if u["perfil"] == "professor":
        ids = [d["id"] for d in u["disciplinas"]]
        if ids:
            sql += " AND (a.disciplina_id IS NULL OR a.disciplina_id IN (%s))" % ",".join("?" * len(ids))
            params += ids
        else:
            sql += " AND a.disciplina_id IS NULL"
    if prefixo_data:
        sql += " AND a.data_calendario LIKE ?"
        params.append(prefixo_data + "-%")
    if dia:
        sql += " AND a.data_calendario = ?"
        params.append(dia)
    sql += " ORDER BY a.criado_em DESC, a.id DESC"
    linhas = conectar().execute(sql, params).fetchall()
    if termo:
        palavras = normalizar(termo).split()
        linhas = [l for l in linhas
                  if all(p in normalizar(l["titulo"] + " " + l["texto"] + " " + (l["disciplina"] or "geral"))
                         for p in palavras)]
    return linhas


def preparar_avisos(u, linhas):
    """Acrescenta a cada aviso: data formatada, se o professor já leu e, para a coordenação,
    quem leu e quem ainda não leu entre os professores do aviso."""
    con = conectar()
    resultado = []
    lidos = set()
    if u["perfil"] == "professor":
        lidos = {r["aviso_id"] for r in con.execute(
            "SELECT aviso_id FROM leituras WHERE usuario_id = ?", (u["id"],))}
    for l in linhas:
        a = dict(l)
        a["data_br"] = data_br(a["data_calendario"])
        a["lido"] = a["id"] in lidos
        if u["perfil"] == "coordenacao":
            if a["disciplina_id"] is None:
                profs = con.execute("SELECT id, nome FROM usuarios WHERE perfil = 'professor' "
                                    "ORDER BY nome").fetchall()
            else:
                profs = con.execute(
                    "SELECT us.id, us.nome FROM usuarios us "
                    "JOIN professor_disciplina pd ON pd.usuario_id = us.id "
                    "WHERE pd.disciplina_id = ? ORDER BY us.nome", (a["disciplina_id"],)).fetchall()
            leram_ids = {r["usuario_id"] for r in con.execute(
                "SELECT usuario_id FROM leituras WHERE aviso_id = ?", (a["id"],))}
            a["leram"] = [p["nome"] for p in profs if p["id"] in leram_ids]
            a["faltam"] = [p["nome"] for p in profs if p["id"] not in leram_ids]
            a["total"] = len(profs)
        resultado.append(a)
    return resultado


@app.route("/mural")
@login_obrigatorio
def mural():
    u = usuario_atual()
    termo = request.args.get("q", "").strip()
    avisos = preparar_avisos(u, buscar_avisos(u, termo))
    return render_template("mural.html", avisos=avisos, termo=termo)


@app.route("/avisos/novo", methods=["GET", "POST"])
@perfil_obrigatorio("coordenacao", "secretaria")
def aviso_novo():
    u = usuario_atual()
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        texto = request.form.get("texto", "").strip()
        destino = request.form.get("destino", "geral")
        data_cal = request.form.get("data_calendario", "").strip()
        disciplina_id = None
        if destino != "geral":
            valida = conectar().execute("SELECT id FROM disciplinas WHERE id = ?", (destino,)).fetchone()
            if valida is None:
                flash("Escolha uma disciplina válida.")
                return render_template("aviso_novo.html", form=request.form), 400
            disciplina_id = valida["id"]
        if data_cal:
            try:
                date.fromisoformat(data_cal)
            except ValueError:
                flash("Data inválida.")
                return render_template("aviso_novo.html", form=request.form), 400
        if not titulo or not texto:
            flash("Preencha o título e o texto do aviso.")
            return render_template("aviso_novo.html", form=request.form), 400
        con = conectar()
        con.execute(
            "INSERT INTO avisos (titulo, texto, disciplina_id, data_calendario, autor_id, criado_em) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (titulo, texto, disciplina_id, data_cal or None, u["id"],
             datetime.now().strftime("%Y-%m-%d %H:%M")))
        con.commit()
        flash("Aviso publicado.")
        return redirect(url_for("mural"))
    return render_template("aviso_novo.html", form={})


@app.route("/avisos/<int:aviso_id>/ler", methods=["POST"])
@perfil_obrigatorio("professor")
def confirmar_leitura(aviso_id):
    u = usuario_atual()
    visiveis = {a["id"] for a in buscar_avisos(u)}
    if aviso_id not in visiveis:
        return render_template("acesso_negado.html", usuario=u), 403
    con = conectar()
    con.execute("INSERT OR IGNORE INTO leituras (aviso_id, usuario_id, lido_em) VALUES (?, ?, ?)",
                (aviso_id, u["id"], datetime.now().strftime("%Y-%m-%d %H:%M")))
    con.commit()
    return redirect(request.referrer or url_for("mural"))


@app.route("/calendario")
@login_obrigatorio
def calendario():
    u = usuario_atual()
    hoje = date.today()
    try:
        ano, mes = [int(x) for x in request.args.get("mes", "").split("-")]
        date(ano, mes, 1)
    except ValueError:
        ano, mes = hoje.year, hoje.month
    prefixo = "%04d-%02d" % (ano, mes)
    do_mes = buscar_avisos(u, prefixo_data=prefixo)
    contagem = {}
    for a in do_mes:
        contagem[a["data_calendario"]] = contagem.get(a["data_calendario"], 0) + 1
    semanas = [[{"data": d, "iso": d.isoformat(), "do_mes": d.month == mes,
                 "qtd": contagem.get(d.isoformat(), 0)} for d in semana]
               for semana in calendar.Calendar(firstweekday=6).monthdatescalendar(ano, mes)]
    dia = request.args.get("dia", "")
    avisos_dia = []
    if dia:
        avisos_dia = preparar_avisos(u, buscar_avisos(u, dia=dia))
    anterior = date(ano - 1, 12, 1) if mes == 1 else date(ano, mes - 1, 1)
    proximo = date(ano + 1, 1, 1) if mes == 12 else date(ano, mes + 1, 1)
    return render_template("calendario.html", semanas=semanas, titulo_mes="%s de %d" % (MESES[mes - 1].capitalize(), ano),
                           anterior=anterior.strftime("%Y-%m"), proximo=proximo.strftime("%Y-%m"),
                           dia=dia, dia_br=data_br(dia), avisos_dia=avisos_dia, hoje=hoje.isoformat())


# ---------- Reuniões, presença e atas (pasta 03) ----------
def filtro_disciplinas(u, coluna):
    """Trecho de SQL (e parâmetros) para o professor ver só o geral e as suas disciplinas."""
    if u["perfil"] != "professor":
        return "", []
    ids = [d["id"] for d in u["disciplinas"]]
    if ids:
        return " AND (%s IS NULL OR %s IN (%s))" % (coluna, coluna, ",".join("?" * len(ids))), ids
    return " AND %s IS NULL" % coluna, []


def professores_da_reuniao(disciplina_id):
    con = conectar()
    if disciplina_id is None:
        return con.execute("SELECT id, nome FROM usuarios WHERE perfil = 'professor' ORDER BY nome").fetchall()
    return con.execute(
        "SELECT us.id, us.nome FROM usuarios us "
        "JOIN professor_disciplina pd ON pd.usuario_id = us.id "
        "WHERE pd.disciplina_id = ? ORDER BY us.nome", (disciplina_id,)).fetchall()


def buscar_reunioes(u, reuniao_id=None):
    filtro, params = filtro_disciplinas(u, "r.disciplina_id")
    sql = ("SELECT r.id, r.titulo, r.data, r.hora, r.disciplina_id, r.link_meet, d.nome AS disciplina "
           "FROM reunioes r LEFT JOIN disciplinas d ON d.id = r.disciplina_id WHERE 1 = 1" + filtro)
    if reuniao_id is not None:
        sql += " AND r.id = ?"
        params = params + [reuniao_id]
    sql += " ORDER BY r.data, r.hora"
    return conectar().execute(sql, params).fetchall()


@app.route("/reunioes")
@login_obrigatorio
def reunioes():
    u = usuario_atual()
    con = conectar()
    hoje = date.today().isoformat()
    lista = []
    for r in buscar_reunioes(u):
        item = dict(r)
        item["data_br"] = data_br(item["data"])
        item["encerrada"] = item["data"] < hoje
        if u["perfil"] == "professor":
            p = con.execute("SELECT vai, motivo FROM presencas WHERE reuniao_id = ? AND usuario_id = ?",
                            (r["id"], u["id"])).fetchone()
            item["minha"] = dict(p) if p else None
        elif u["perfil"] == "coordenacao":
            respostas = {p["usuario_id"]: p for p in con.execute(
                "SELECT usuario_id, vai, motivo FROM presencas WHERE reuniao_id = ?", (r["id"],))}
            vao, nao_vao, sem = [], [], []
            for prof in professores_da_reuniao(r["disciplina_id"]):
                p = respostas.get(prof["id"])
                if p is None:
                    sem.append(prof["nome"])
                elif p["vai"]:
                    vao.append(prof["nome"])
                else:
                    nao_vao.append({"nome": prof["nome"], "motivo": p["motivo"]})
            item["vao"], item["nao_vao"], item["sem_resposta"] = vao, nao_vao, sem
        lista.append(item)
    return render_template("reunioes.html", reunioes=lista)


@app.route("/reunioes/nova", methods=["GET", "POST"])
@perfil_obrigatorio("coordenacao")
def reuniao_nova():
    u = usuario_atual()
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        data = request.form.get("data", "").strip()
        hora = request.form.get("hora", "").strip()
        destino = request.form.get("destino", "geral")
        link = request.form.get("link_meet", "").strip()
        erro = None
        disciplina_id = None
        if destino != "geral":
            d = conectar().execute("SELECT id FROM disciplinas WHERE id = ?", (destino,)).fetchone()
            if d is None:
                erro = "Escolha uma disciplina válida."
            else:
                disciplina_id = d["id"]
        try:
            date.fromisoformat(data)
            datetime.strptime(hora, "%H:%M")
        except ValueError:
            erro = "Informe uma data e um horário válidos."
        if not link.startswith("https://meet.google.com/"):
            erro = "Cole o link do Google Meet (começa com https://meet.google.com/)."
        if not titulo:
            erro = "Informe o título da reunião."
        if erro:
            flash(erro)
            return render_template("reuniao_nova.html", form=request.form), 400
        con = conectar()
        con.execute("INSERT INTO reunioes (titulo, data, hora, disciplina_id, link_meet, criado_por, criado_em) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (titulo, data, hora, disciplina_id, link, u["id"],
                     datetime.now().strftime("%Y-%m-%d %H:%M")))
        con.commit()
        flash("Reunião cadastrada.")
        return redirect(url_for("reunioes"))
    return render_template("reuniao_nova.html", form={})


@app.route("/reunioes/<int:reuniao_id>/presenca", methods=["POST"])
@perfil_obrigatorio("professor")
def confirmar_presenca(reuniao_id):
    u = usuario_atual()
    if not buscar_reunioes(u, reuniao_id):
        return render_template("acesso_negado.html", usuario=u), 403
    resposta = request.form.get("resposta")
    motivo = request.form.get("motivo", "").strip()
    if resposta not in ("sim", "nao"):
        flash("Escolha se vai participar ou não.")
        return redirect(url_for("reunioes"))
    if resposta == "nao" and not motivo:
        flash("Informe o motivo da ausência.")
        return redirect(url_for("reunioes"))
    con = conectar()
    con.execute("INSERT OR REPLACE INTO presencas (reuniao_id, usuario_id, vai, motivo, respondido_em) "
                "VALUES (?, ?, ?, ?, ?)",
                (reuniao_id, u["id"], 1 if resposta == "sim" else 0,
                 motivo if resposta == "nao" else None, datetime.now().strftime("%Y-%m-%d %H:%M")))
    con.commit()
    flash("Resposta registrada.")
    return redirect(url_for("reunioes"))


def buscar_atas(u, ata_id=None):
    filtro, params = filtro_disciplinas(u, "a.disciplina_id")
    sql = ("SELECT a.id, a.titulo, a.arquivo_nome, a.arquivo_salvo, a.enviado_em, a.reuniao_id, "
           "d.nome AS disciplina, r.titulo AS reuniao, us.nome AS enviado_por "
           "FROM atas a LEFT JOIN disciplinas d ON d.id = a.disciplina_id "
           "LEFT JOIN reunioes r ON r.id = a.reuniao_id "
           "JOIN usuarios us ON us.id = a.enviado_por WHERE 1 = 1" + filtro)
    if ata_id is not None:
        sql += " AND a.id = ?"
        params = params + [ata_id]
    sql += " ORDER BY a.enviado_em DESC, a.id DESC"
    return conectar().execute(sql, params).fetchall()


@app.route("/atas")
@login_obrigatorio
def atas():
    u = usuario_atual()
    termo = request.args.get("q", "").strip()
    lista = buscar_atas(u)
    if termo:
        palavras = normalizar(termo).split()
        lista = [a for a in lista
                 if all(p in normalizar(" ".join([a["titulo"], a["arquivo_nome"], a["disciplina"] or "geral",
                                                  a["reuniao"] or ""])) for p in palavras)]
    return render_template("atas.html", atas=lista, termo=termo)


@app.route("/atas/nova", methods=["GET", "POST"])
@perfil_obrigatorio("coordenacao", "secretaria")
def ata_nova():
    u = usuario_atual()
    con = conectar()
    reunioes_lista = con.execute("SELECT id, titulo, data FROM reunioes ORDER BY data DESC").fetchall()
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        destino = request.form.get("destino", "geral")
        reuniao = request.form.get("reuniao", "")
        arquivo = request.files.get("arquivo")
        erro = None
        disciplina_id = None
        if destino != "geral":
            d = con.execute("SELECT id FROM disciplinas WHERE id = ?", (destino,)).fetchone()
            if d is None:
                erro = "Escolha uma disciplina válida."
            else:
                disciplina_id = d["id"]
        reuniao_id = None
        if reuniao:
            r = con.execute("SELECT id FROM reunioes WHERE id = ?", (reuniao,)).fetchone()
            if r is None:
                erro = "Escolha uma reunião válida."
            else:
                reuniao_id = r["id"]
        nome = secure_filename(arquivo.filename) if arquivo and arquivo.filename else ""
        if not nome or nome.rsplit(".", 1)[-1].lower() not in EXTENSOES_ATA:
            erro = "Envie o arquivo da ata em PDF ou Word (.pdf, .doc, .docx)."
        if not titulo:
            erro = "Informe o título da ata."
        if erro:
            flash(erro)
            return render_template("ata_nova.html", form=request.form, reunioes=reunioes_lista), 400
        os.makedirs(PASTA_ATAS, exist_ok=True)
        salvo = uuid.uuid4().hex + "_" + nome
        arquivo.save(os.path.join(PASTA_ATAS, salvo))
        con.execute("INSERT INTO atas (titulo, reuniao_id, disciplina_id, arquivo_nome, arquivo_salvo, "
                    "enviado_por, enviado_em) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (titulo, reuniao_id, disciplina_id, nome, salvo, u["id"],
                     datetime.now().strftime("%Y-%m-%d %H:%M")))
        con.commit()
        flash("Ata registrada.")
        return redirect(url_for("atas"))
    return render_template("ata_nova.html", form={}, reunioes=reunioes_lista)


@app.route("/atas/<int:ata_id>/arquivo")
@login_obrigatorio
def ata_arquivo(ata_id):
    u = usuario_atual()
    encontradas = buscar_atas(u, ata_id)
    if not encontradas:
        return render_template("acesso_negado.html", usuario=u), 404
    a = encontradas[0]
    return send_from_directory(PASTA_ATAS, a["arquivo_salvo"], as_attachment=True,
                               download_name=a["arquivo_nome"])


if __name__ == "__main__":
    app.run(debug=True)
