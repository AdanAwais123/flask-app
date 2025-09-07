from flask import Flask, render_template, request, redirect
import mysql.connector
import os
from dotenv import load_dotenv
from flask_cors import CORS

# Load environment variables from .env
load_dotenv()

# Fetch environment variables safely
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

# Check for missing variables
if not all([DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME]):
    raise Exception("One or more required DB environment variables are missing in .env")

# Convert port to integer
try:
    DB_PORT = int(DB_PORT)
except ValueError:
    raise Exception("DB_PORT must be an integer")

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Connect to MySQL (TiDB or MySQL)
db = mysql.connector.connect(
    host=DB_HOST,
    port=DB_PORT,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME
)
cursor = db.cursor(dictionary=True)

# Upload route
@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        name = request.form.get("name")
        price = float(request.form.get("price", 0))
        oldprice = request.form.get("oldprice", "")
        discount = int(request.form.get("discount", 0))
        image = request.form.get("image_url")
        rating = request.form.get("rating", 0)

        cursor.execute(
            """
            INSERT INTO products (name, price, discount, img_url, oldprice, rating)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (name, price, discount, image, oldprice, rating)
        )
        db.commit()
        return redirect("/upload")

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    return render_template("upload.html", products=products)

# Gallery route
@app.route("/")
def gallery():
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    return render_template("gallery.html", products=products)

# Delete route
@app.route("/delete/<int:id>")
def delete(id):
    cursor.execute("DELETE FROM products WHERE id = %s", (id,))
    db.commit()
    return redirect("/")

# Edit route
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if request.method == "POST":
        name = request.form.get("name")
        price = float(request.form.get("price", 0))
        oldprice = float(request.form.get("oldprice", 0))
        discount = int(request.form.get("discount", 0))
        image = request.form.get("image_url")
        rating = float(request.form.get("rating", 0))

        cursor.execute("""
            UPDATE products
            SET name=%s, price=%s, oldprice=%s, discount=%s, img_url=%s, rating=%s
            WHERE id=%s
        """, (name, price, oldprice, discount, image, rating, id))
        db.commit()
        return redirect("/")

    # Fetch existing product
    cursor.execute("SELECT * FROM products WHERE id = %s", (id,))
    product = cursor.fetchone()
    return render_template("edit.html", product=product)

# Run Flask
if __name__ == "__main__":
    app.run(debug=True)
