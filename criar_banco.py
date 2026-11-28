"""Cria o banco SQLite a partir de db/schema.sql (apaga o banco anterior).

Os usuários de exemplo recebem a senha de desenvolvimento abaixo.
Em produção, o acesso será pelo login institucional.
"""
import os
import sqlite3

from werkzeug.security import generate_password_hash

CAMINHO = "db/intranet.db"
SENHA_DEV = "senha123"

if os.path.exists(CAMINHO):
    os.remove(CAMINHO)

con = sqlite3.connect(CAMINHO)
with open("db/schema.sql", encoding="utf-8") as f:
    con.executescript(f.read())
# Documentos de exemplo da base de procedimentos e políticas (pasta 06).
with open("db/documentos.sql", encoding="utf-8") as f:
    con.executescript(f.read())
# Avisos, calendário e confirmação de leitura (pastas 04 e 05).
with open("db/mural.sql", encoding="utf-8") as f:
    con.executescript(f.read())
# Reuniões, presenças e atas (pasta 03).
with open("db/reunioes.sql", encoding="utf-8") as f:
    con.executescript(f.read())
con.execute("UPDATE usuarios SET senha_hash = ?", (generate_password_hash(SENHA_DEV),))
con.commit()
con.close()
print("Banco criado em", CAMINHO)
print("Senha de desenvolvimento dos usuários de exemplo:", SENHA_DEV)
