import os
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import pymysql
from dotenv import load_dotenv

# Carga variables de entorno
load_dotenv()

app = Flask(__name__)

# Configuración de DB
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_NAME = os.getenv("DB_NAME")

# Carpeta para guardar imágenes
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # asegura que exista

def get_db():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route("/")
def index():
    db = get_db()
    with db.cursor() as c:
        c.execute("SELECT * FROM products")
        products = c.fetchall()
    db.close()
    return render_template("index.html", products=products)

@app.route("/new")
def new():
    return render_template("new.html")

@app.route("/edit/<int:product_id>")
def edit(product_id):
    db = get_db()
    with db.cursor() as c:
        c.execute("SELECT * FROM products WHERE id = %s", (product_id,))
        product = c.fetchone()
    db.close()
    if not product:
        return "Producto no encontrado", 404
    return render_template("edit.html", product=product)

@app.route("/update/<int:product_id>", methods=["POST"])
def update(product_id):
    name = request.form["name"]
    price = request.form["price"]
    img = request.files.get("image")

    img_url = None
    if img and img.filename != "":
        filename = secure_filename(img.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        img.save(filepath)
        img_url = url_for('static', filename=f'uploads/{filename}')

    db = get_db()
    with db.cursor() as c:
        if img_url: 
            c.execute(
                "UPDATE products SET name=%s, price=%s, image_url=%s WHERE id=%s",
                (name, price, img_url, product_id)
            )
        else:  
            c.execute(
                "UPDATE products SET name=%s, price=%s WHERE id=%s",
                (name, price, product_id)
            )
        db.commit()
    db.close()

    return redirect("/")

@app.route("/delete/<int:product_id>", methods=["POST"])
def delete(product_id):
    db = get_db()
    with db.cursor() as c:
        c.execute("DELETE FROM products WHERE id=%s", (product_id,))
        db.commit()
    db.close()
    return redirect("/")




@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"]
    price = request.form["price"]
    img = request.files.get("image")

    # Por defecto no hay imagen
    img_url = None

    # Solo guardamos la imagen si hay un archivo
    if img and img.filename != "":
        filename = secure_filename(img.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        img.save(filepath)
        img_url = url_for('static', filename=f'uploads/{filename}')

    db = get_db()
    with db.cursor() as c:
        c.execute(
            "INSERT INTO products (name, price, image_url) VALUES (%s, %s, %s)",
            (name, price, img_url)  # img_url puede ser None
        )
        db.commit()
    db.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
