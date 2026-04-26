from flask import Flask, render_template, request, redirect, session
import sqlite3
from flask_bcrypt import Bcrypt
import pickle

app = Flask(__name__)
app.secret_key = "secret123"
bcrypt = Bcrypt(app)

model = pickle.load(open("model.pkl", "rb"))

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


# -------- REGISTER --------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = bcrypt.generate_password_hash(request.form["password"]).decode("utf-8")

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
        except:
            return render_template("register.html", error="User already exists")

        conn.close()
        return redirect("/")

    return render_template("register.html")


# -------- LOGIN --------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()

        if user and bcrypt.check_password_hash(user[2], password):
            session["user"] = username
            return redirect("/home")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


# -------- HOME --------
@app.route("/home")
def home():
    if "user" not in session:
        return redirect("/")
    return render_template("index.html", username=session["user"])


# -------- PREDICT --------
@app.route("/predict", methods=["POST"])
def predict():
    if "user" not in session:
        return redirect("/")

    data = [float(x) for x in request.form.values()]
    prediction = model.predict([data])[0]
    probability = model.predict_proba([data])[0][1] * 100

    result = "The patient does not have diabetes" if prediction == 0 else "The patient has diabetes"

    return render_template("index.html",
                           prediction_text=result,
                           probability=round(probability, 2),
                           username=session["user"])


# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)