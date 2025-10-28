from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
import pandas as pd
from datetime import datetime
import io

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, unit TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS companies (id INTEGER PRIMARY KEY, name TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS incoming (id INTEGER PRIMARY KEY, product_id INTEGER, qty REAL, price REAL, date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS outgoing (id INTEGER PRIMARY KEY, product_id INTEGER, company_id INTEGER, qty REAL, date TEXT)''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/products', methods=['GET', 'POST'])
def products():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        unit = request.form['unit']
        c.execute("INSERT INTO products (name, unit) VALUES (?, ?)", (name, unit))
        conn.commit()
    c.execute("SELECT * FROM products")
    data = c.fetchall()
    conn.close()
    return render_template('products.html', products=data)

@app.route('/companies', methods=['GET', 'POST'])
def companies():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        c.execute("INSERT INTO companies (name) VALUES (?)", (name,))
        conn.commit()
    c.execute("SELECT * FROM companies")
    data = c.fetchall()
    conn.close()
    return render_template('companies.html', companies=data)

@app.route('/incoming', methods=['GET', 'POST'])
def incoming():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    if request.method == 'POST':
        product_id = request.form['product']
        qty = float(request.form['qty'])
        price = float(request.form['price'])
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute("INSERT INTO incoming (product_id, qty, price, date) VALUES (?, ?, ?, ?)", (product_id, qty, price, date))
        conn.commit()
    c.execute("SELECT id, name FROM products")
    products = c.fetchall()
    conn.close()
    return render_template('incoming.html', products=products)

@app.route('/outgoing', methods=['GET', 'POST'])
def outgoing():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    if request.method == 'POST':
        product_id = request.form['product']
        company_id = request.form['company']
        qty = float(request.form['qty'])
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute("INSERT INTO outgoing (product_id, company_id, qty, date) VALUES (?, ?, ?, ?)", (product_id, company_id, qty, date))
        conn.commit()
    c.execute("SELECT id, name FROM products")
    products = c.fetchall()
    c.execute("SELECT id, name FROM companies")
    companies = c.fetchall()
    conn.close()
    return render_template('outgoing.html', products=products, companies=companies)

@app.route('/report')
def report():
    conn = sqlite3.connect('database.db')
    df_in = pd.read_sql_query("SELECT p.name, i.qty, i.price, i.date FROM incoming i JOIN products p ON i.product_id=p.id", conn)
    df_out = pd.read_sql_query("SELECT p.name, c.name as company, o.qty, o.date FROM outgoing o JOIN products p ON o.product_id=p.id JOIN companies c ON o.company_id=c.id", conn)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df_in.to_excel(writer, index=False, sheet_name='Incoming')
        df_out.to_excel(writer, index=False, sheet_name='Outgoing')
    output.seek(0)
    conn.close()
    return send_file(output, as_attachment=True, download_name='report.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
