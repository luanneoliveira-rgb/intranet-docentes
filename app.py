import os
import sqlite3
from functools import wraps

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

app = Flask(__name__)
# Em produção, defina a variável de ambiente SECRET_KEY. Este valor é só para desenvolvimento.
app.secret_key = os.environ.get("SECRET_KEY", "dev-troque-esta-chave")
DB = "db/intranet.db"
DOMINIO = "@impacta.edu.br"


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


if __name__ == "__main__":
    app.run(debug=True)
