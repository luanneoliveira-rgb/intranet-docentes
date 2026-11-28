import sqlite3
from flask import Flask

app = Flask(__name__)
DB = "db/intranet.db"


def conectar():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


@app.route("/")
def inicio():
    # Página de teste: confirma que o app e o banco estão funcionando
    con = conectar()
    disciplinas = [r["nome"] for r in con.execute("SELECT nome FROM disciplinas ORDER BY nome")]
    con.close()
    return "<h1>Intranet Docentes</h1><p>Disciplinas no banco: " + ", ".join(disciplinas) + "</p>"


if __name__ == "__main__":
    app.run(debug=True)
