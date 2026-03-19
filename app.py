from flask import Flask, request, render_template, redirect, url_for
import re
import mysql.connector
import bcrypt

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "123456",
    "database": "usopessoal"
}

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    if conn.is_connected():
        print("Conectado ao MySQL com sucesso!")
except mysql.connector.Error as e:
    print(f"Erro ao conectar: {e}")

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

def validar_cpf_simples(cpf: str) -> bool:
    numbers = re.sub(r"\D", "", cpf)
    return len(numbers) == 11

def senha_forte(s: str) -> bool:
    if len(s) < 8:
        return False
    if not re.search(r"[a-zA-Z]", s):
        return False
    if not re.search(r"\d", s):
        return False
    return True

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/register")
def register():
    nome = request.form.get("nome", "").strip()
    email = request.form.get("email", "").strip()
    senha = request.form.get("password", "").strip()
    cpf = request.form.get("CPF", "").strip()
    endereco = request.form.get("Endereço", "").strip()
    estado = request.form.get("estado", "").strip()
    cidade = request.form.get("Cidade", "").strip()

    if len(nome) < 3:
        return "Nome deve ter pelo menos 3 caracteres.", 400
    if not EMAIL_RE.match(email):
        return "Email inválido.", 400
    if not validar_cpf_simples(cpf):
        return "CPF inválido.", 400
    if not senha_forte(senha):
        return "Senha fraca.", 400
    if not estado or len(cidade) < 2:
        return "Estado e Cidade são obrigatórios.", 400

    senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    conn = None
    cur = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor()

        cur.execute("SELECT id FROM usuarios WHERE email=%s OR cpf=%s", (email, cpf))
        if cur.fetchone():
            return "Email ou CPF já cadastrados.", 400
        
        sql = """
            INSERT INTO usuarios (nome, email, senha, cpf, endereco, estado, cidade) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cur.execute(sql, (nome, email, senha_hash, cpf, endereco, estado, cidade))
        conn.commit()

        return redirect(url_for("home"))
    
    except mysql.connector.Error as e:
        return f"Erro no banco de dados: {e}", 500
    finally:
        if cur: cur.close()
        if conn: conn.close()

if __name__ == '__main__':
    app.run(debug=True)