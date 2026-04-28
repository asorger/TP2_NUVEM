import jwt
import os
import time
import secrets
import string
from datetime import datetime, timedelta, timezone
from functools import wraps
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for, make_response, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'chave-de-emergencia-123')

# --- 1. CONEXÕES ---

def get_conn(db_type="ementas"):
    """Fábrica de conexões para os dois contentores de BD."""
    config = {
        "ementas": {
            "host": "db_ementas",
            "user": os.getenv('DB_EMENTAS_USER'),
            "pass": os.getenv('DB_EMENTAS_PASS'),
            "name": os.getenv('DB_EMENTAS_NAME')
        },
        "acesso": {
            "host": "db_acesso",
            "user": os.getenv('DB_ACESSO_USER'),
            "pass": os.getenv('DB_ACESSO_PASS'),
            "name": os.getenv('DB_ACESSO_NAME')
        }
    }
    db = config[db_type]
    return mysql.connector.connect(
        host=db["host"], user=db["user"],
        password=db["pass"], database=db["name"], charset='utf8mb4'
    )

# --- 2. AUXILIARES E SEGURANÇA ---

def formatar_data_pt(data_obj):
    dias = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
    return f"{dias[data_obj.weekday()]} {data_obj.strftime('%-m/%-d/%Y')}"

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.cookies.get('access_token')
        if not token: return redirect(url_for('login'))
        try:
            data = jwt.decode(token, app.secret_key, algorithms=["HS256"])
            return f(data['user'], *args, **kwargs)
        except:
            return redirect(url_for('login'))
    return decorated

def init_admin():
    """Seed inicial para o Contentor 3 (Acesso)."""
    for i in range(10):
        try:
            conn = get_conn("acesso")
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM utilizadores WHERE username = 'admin'")
            if not cursor.fetchone():
                h = generate_password_hash('admin123')
                cursor.execute("INSERT INTO utilizadores (username, password_hash) VALUES ('admin', %s)", (h,))
                conn.commit()
            cursor.close(); conn.close()
            break
        except:
            time.sleep(3)

# --- 3. ROTAS PÚBLICAS ---

@app.route('/')
def index():
    try:
        conn = get_conn("ementas")
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT e.data, p.nome, GROUP_CONCAT(a.nome SEPARATOR ', ') as alergenos
            FROM ementa_semanal e
            LEFT JOIN pratos p ON e.prato_id = p.id
            LEFT JOIN prato_alergenos pa ON p.id = pa.prato_id
            LEFT JOIN alergenos a ON pa.alergeno_id = a.id
            GROUP BY e.data, p.nome ORDER BY e.data ASC
        """)
        ementa = [{**i, 'data_formatada': formatar_data_pt(i['data'])} for i in cursor.fetchall()]
        cursor.close(); conn.close()
        return render_template('index.html', ementa=ementa)
    except Exception as e:
        return f"Erro de sistema: {e}"

# --- 4. AUTENTICAÇÃO ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u, p = request.form.get('username'), request.form.get('password')
        try:
            conn = get_conn("acesso")
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM utilizadores WHERE username = %s", (u,))
            user = cursor.fetchone()
            cursor.close(); conn.close()

            if user and check_password_hash(user['password_hash'], p):
                tk = jwt.encode({
                    'user': u, 
                    'exp': datetime.now(timezone.utc) + timedelta(minutes=30)
                }, app.secret_key, algorithm="HS256")
                resp = make_response(redirect(url_for('admin_dashboard')))
                resp.set_cookie('access_token', tk, httponly=True)
                return resp
            flash('Credenciais incorretas!', 'error')
        except:
            flash('Erro de ligação ao serviço de autenticação.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    resp = make_response(redirect(url_for('index')))
    resp.delete_cookie('access_token')
    return resp

# --- 5. ADMIN DASHBOARD ---

@app.route('/admin')
@token_required
def admin_dashboard(current_user):
    conn = get_conn("ementas")
    cur = conn.cursor(dictionary=True)
    
    # Ementas, Pratos e Alérgenos (Contentor 2)
    cur.execute("SELECT e.id, e.data, p.nome FROM ementa_semanal e JOIN pratos p ON e.prato_id = p.id ORDER BY e.data ASC")
    ementa = [{**i, 'data_formatada': formatar_data_pt(i['data'])} for i in cur.fetchall()]
    
    cur.execute("""
        SELECT p.id, p.nome, GROUP_CONCAT(a.nome SEPARATOR ', ') as alergenos 
        FROM pratos p LEFT JOIN prato_alergenos pa ON p.id = pa.prato_id 
        LEFT JOIN alergenos a ON pa.alergeno_id = a.id 
        GROUP BY p.id, p.nome ORDER BY p.nome ASC
    """)
    pratos = cur.fetchall()
    
    cur.execute("SELECT * FROM alergenos ORDER BY nome")
    alergenos = cur.fetchall()
    cur.close(); conn.close()

    # Utilizadores (Contentor 3)
    conn_a = get_conn("acesso"); cur_a = conn_a.cursor(dictionary=True)
    cur_a.execute("SELECT username FROM utilizadores")
    users = cur_a.fetchall()
    cur_a.close(); conn_a.close()

    return render_template('admin.html', user=current_user, ementa=ementa, todos_pratos=pratos, alergenos=alergenos, users=users)

# --- 6. OPERAÇÕES CRUD ---

@app.route('/add_prato_completo', methods=['POST'])
@token_required
def add_prato_completo(user):
    nome, a_ids = request.form.get('nome'), request.form.getlist('alergenos_ids')
    if nome:
        conn = get_conn("ementas"); cur = conn.cursor()
        cur.execute("INSERT INTO pratos (nome) VALUES (%s)", (nome,))
        p_id = cur.lastrowid
        for a_id in a_ids:
            cur.execute("INSERT INTO prato_alergenos (prato_id, alergeno_id) VALUES (%s, %s)", (p_id, a_id))
        conn.commit(); conn.close()
        flash(f"Prato '{nome}' criado!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/edit_prato', methods=['POST'])
@token_required
def edit_prato(user):
    p_id, nome, a_ids = request.form.get('prato_id'), request.form.get('nome'), request.form.getlist('alergenos_ids')
    if p_id and nome:
        conn = get_conn("ementas"); cur = conn.cursor()
        cur.execute("UPDATE pratos SET nome = %s WHERE id = %s", (nome, p_id))
        cur.execute("DELETE FROM prato_alergenos WHERE prato_id = %s", (p_id,))
        for a_id in a_ids:
            cur.execute("INSERT INTO prato_alergenos (prato_id, alergeno_id) VALUES (%s, %s)", (p_id, a_id))
        conn.commit(); conn.close()
        flash("Prato atualizado!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/delete_prato/<int:id>')
@token_required
def delete_prato(user, id):
    conn = get_conn("ementas"); cur = conn.cursor()
    cur.execute("DELETE FROM pratos WHERE id = %s", (id,))
    conn.commit(); conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/add_alergeno', methods=['POST'])
@token_required
def add_alergeno(user):
    nome = request.form.get('nome_alergeno')
    if nome:
        conn = get_conn("ementas"); cur = conn.cursor()
        cur.execute("INSERT IGNORE INTO alergenos (nome) VALUES (%s)", (nome,))
        conn.commit(); conn.close()
        flash("Alérgeno adicionado!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add_ementa', methods=['POST'])
@token_required
def add_ementa(user):
    d, p = request.form.get('data'), request.form.get('prato_id')
    if d and p:
        conn = get_conn("ementas"); cur = conn.cursor()
        cur.execute("INSERT INTO ementa_semanal (data, prato_id) VALUES (%s, %s)", (d, p))
        conn.commit(); conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/del_ementa/<int:id>')
@token_required
def del_ementa(user, id):
    conn = get_conn("ementas"); cur = conn.cursor()
    cur.execute("DELETE FROM ementa_semanal WHERE id = %s", (id,))
    conn.commit(); conn.close()
    return redirect(url_for('admin_dashboard'))

# --- 7. USERS E PASSWORDS ---

@app.route('/admin/change_password', methods=['POST'])
@token_required
def change_password(user):
    pw = request.form.get('new_password')
    if pw:
        h = generate_password_hash(pw)
        conn = get_conn("acesso"); cur = conn.cursor()
        cur.execute("UPDATE utilizadores SET password_hash = %s WHERE username = %s", (h, user))
        conn.commit(); conn.close()
        flash("Password atualizada!", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/create_user', methods=['POST'])
@token_required
def create_user(user):
    u = request.form.get('new_username')
    if u:
        pw = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))
        h = generate_password_hash(pw)
        try:
            conn = get_conn("acesso"); cur = conn.cursor()
            cur.execute("INSERT INTO utilizadores (username, password_hash) VALUES (%s, %s)", (u, h))
            conn.commit(); conn.close()
            flash(f"User '{u}' criado! Password: {pw}", "success")
        except: flash("Erro: User já existe.", "error")
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    init_admin()
    app.run(debug=True, host='0.0.0.0')