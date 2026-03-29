from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS cart(id INTEGER PRIMARY KEY, item TEXT, price INT, qty INT)")
    cur.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, username TEXT, item TEXT, price INT, qty INT)")

    conn.commit()
    conn.close()

init_db()

# ---------- MENU ----------
menu = [
    {"name": "Pizza", "price": 200, "img": "https://images.unsplash.com/photo-1600891964599-f61ba0e24092"},
    {"name": "Burger", "price": 120, "img": "https://images.unsplash.com/photo-1550547660-d9450f859349"},
    {"name": "Pasta", "price": 150, "img": "https://images.unsplash.com/photo-1589302168068-964664d93dc0"},
    {"name": "Sandwich", "price": 80, "img": "https://images.unsplash.com/photo-1554433607-66b5efe9d304"}
]

# ---------- HOME ----------
@app.route('/')
def home():
    return render_template('index.html')

# ---------- REGISTER ----------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username,password) VALUES(?,?)",(u,p))
        conn.commit()
        conn.close()

        return redirect('/login')
    return render_template('register.html')

# ---------- LOGIN ----------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p))
        data = cur.fetchone()
        conn.close()

        if data:
            session['user'] = u
            return redirect('/menu')
        else:
            return "Invalid Login"
    return render_template('login.html')

# ---------- MENU + SEARCH ----------
@app.route('/menu', methods=['GET','POST'])
def menu_page():
    search = ""
    filtered = menu

    if request.method == 'POST':
        search = request.form['search']
        filtered = [i for i in menu if search.lower() in i['name'].lower()]

    return render_template('menu.html', menu=filtered)

# ---------- ADD TO CART ----------
@app.route('/add/<name>/<int:price>')
def add(name, price):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM cart WHERE item=?", (name,))
    item = cur.fetchone()

    if item:
        cur.execute("UPDATE cart SET qty=qty+1 WHERE item=?", (name,))
    else:
        cur.execute("INSERT INTO cart(item,price,qty) VALUES(?,?,1)", (name,price))

    conn.commit()
    conn.close()
    return redirect('/cart')

# ---------- CART ----------
@app.route('/cart')
def cart():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM cart")
    items = cur.fetchall()

    total = sum(i[2]*i[3] for i in items)

    conn.close()
    return render_template('cart.html', items=items, total=total)

# ---------- INCREASE ----------
@app.route('/inc/<int:id>')
def inc(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("UPDATE cart SET qty=qty+1 WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/cart')

# ---------- DECREASE ----------
@app.route('/dec/<int:id>')
def dec(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("UPDATE cart SET qty=qty-1 WHERE id=?", (id,))
    cur.execute("DELETE FROM cart WHERE qty<=0")
    conn.commit()
    conn.close()
    return redirect('/cart')

# ---------- REMOVE ----------
@app.route('/remove/<int:id>')
def remove(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM cart WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/cart')

# ---------- ORDER ----------
@app.route('/order')
def order():
    user = session.get('user')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM cart")
    items = cur.fetchall()

    for i in items:
        cur.execute("INSERT INTO orders(username,item,price,qty) VALUES(?,?,?,?)",
                    (user,i[1],i[2],i[3]))

    cur.execute("DELETE FROM cart")

    conn.commit()
    conn.close()

    return render_template('order.html')

# ---------- HISTORY ----------
@app.route('/history')
def history():
    user = session.get('user')

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE username=?", (user,))
    data = cur.fetchall()
    conn.close()

    return render_template('history.html', orders=data)

# ---------- ADMIN ----------
@app.route('/admin')
def admin():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM users")
    users = cur.fetchall()

    cur.execute("SELECT * FROM orders")
    orders = cur.fetchall()

    conn.close()

    return render_template('admin.html', users=users, orders=orders)

# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True)
