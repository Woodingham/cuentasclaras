import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime

app = Flask(__name__)
DB_NAME = "finanzas.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS movimientos 
                      (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                       descripcion TEXT, monto REAL, fecha TEXT, tipo TEXT)''')
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def index():
    mes_seleccionado = request.args.get("mes", datetime.now().strftime("%Y-%m"))
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if request.method == "POST":
        desc = request.form.get("descripcion")
        monto = float(request.form.get("monto"))
        tipo = request.form.get("tipo")
        fecha = request.form.get("fecha", datetime.now().strftime("%Y-%m-%d"))
        cursor.execute("INSERT INTO movimientos (descripcion, monto, fecha, tipo) VALUES (?,?,?,?)", (desc, monto, fecha, tipo))
        conn.commit()
        return redirect(url_for("index", mes=fecha[:7]))

    cursor.execute("SELECT * FROM movimientos WHERE fecha LIKE ? ORDER BY fecha DESC", (f"{mes_seleccionado}%",))
    movimientos = cursor.fetchall()
    conn.close()
    
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    return render_template("index.html", movimientos=movimientos, mes=mes_seleccionado, now=fecha_hoy)

@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT fecha FROM movimientos WHERE id = ?", (id,))
    row = cursor.fetchone()
    fecha = row[0][:7] if row else datetime.now().strftime("%Y-%m-%d")
    cursor.execute("DELETE FROM movimientos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index", mes=fecha))

if __name__ == "__main__":
    init_db()
    app.run(port=5000)