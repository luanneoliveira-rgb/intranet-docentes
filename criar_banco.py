"""Cria o banco SQLite a partir de db/schema.sql (apaga o banco anterior)."""
import os
import sqlite3

CAMINHO = "db/intranet.db"

if os.path.exists(CAMINHO):
    os.remove(CAMINHO)

con = sqlite3.connect(CAMINHO)
with open("db/schema.sql", encoding="utf-8") as f:
    con.executescript(f.read())
con.close()
print("Banco criado em", CAMINHO)
