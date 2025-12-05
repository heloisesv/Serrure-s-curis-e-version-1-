print(">>> app.py démarré")

from flask import Flask, render_template, request, redirect, url_for, session
import os, json, random, string

app = Flask(__name__)
app.secret_key = "secret"

DATA_DIR = "data"

# ------------------- UTILS ------------------- #

def load(path):
    with open(os.path.join(DATA_DIR, path)) as f:
        return json.load(f)

def save(path, data):
    with open(os.path.join(DATA_DIR, path), "w") as f:
        json.dump(data, f, indent=4)

def gen_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


# ------------------- ROUTE ACCUEIL ------------------- #

@app.route("/")
def home():
    return render_template("home.html")


# ------------------- SIGNUP ------------------- #

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        users = load("users.json")
        username = request.form["username"]
        password = request.form["password"]

        for u in users:
            if u["username"] == username:
                return "Nom d'utilisateur déjà pris ❌"

        users.append({"username": username, "password": password, "codes": []})
        save("users.json", users)
        return redirect(url_for("login"))

    return render_template("signup.html")


# ------------------- LOGIN ------------------- #

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        users = load("users.json")
        username = request.form["username"]
        password = request.form["password"]

        for u in users:
            if u["username"] == username and u["password"] == password:
                session["user"] = username
                return redirect(url_for("dashboard"))
        return "Identifiants incorrects ❌"

    return render_template("login.html")


# ------------------- DASHBOARD ------------------- #

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    users = load("users.json")
    me = next(u for u in users if u["username"] == session["user"])
    codes = load("codes.json")
    my_codes = [c for c in codes if c["owner"] == session["user"]]

    return render_template("dashboard.html", user=me, codes=my_codes)


# ------------------- GENERATE CODE ------------------- #

@app.route("/generate", methods=["POST"])
def generate():
    if "user" not in session:
        return redirect(url_for("login"))

    users = load("users.json")
    codes = load("codes.json")

    new_code = gen_code()
    codes.append({"code": new_code, "owner": session["user"], "shared_to": []})
    save("codes.json", codes)

    for u in users:
        if u["username"] == session["user"]:
            u["codes"].append(new_code)
    save("users.json", users)

    return redirect(url_for("dashboard"))


# ------------------- SHARE CODE ------------------- #

@app.route("/share/<code>", methods=["POST"])
def share(code):
    target_user = request.form["username"]

    codes = load("codes.json")
    for c in codes:
        if c["code"] == code and session["user"] == c["owner"]:
            c["shared_to"].append(target_user)

    save("codes.json", codes)
    return redirect(url_for("dashboard"))


# ------------------- LOGOUT ------------------- #

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# ------------------- RUN SERVER ------------------- #

print(">>> __name__ vaut :", __name__)

if __name__ == "__main__":
    app.run(debug=True)
