from flask import Flask, render_template, request, redirect, flash, session

from werkzeug.security import generate_password_hash, check_password_hash

from models import db, Task, User

app = Flask(__name__)

app.secret_key = "secret123"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tasks.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
def home():

    if "user" in session:

        return redirect("/dashboard")

    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]

        email = request.form["email"]

        password = generate_password_hash(
            request.form["password"]
        )

        new_user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(new_user)

        db.session.commit()

        flash("Registration Successful!")

        return redirect("/login")

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(
            user.password,
            password
        ):

            session["user"] = user.username

            flash("Login Successful!")

            return redirect("/dashboard")

        else:

            flash("Invalid Email or Password")

    return render_template("login.html")

@app.route("/logout")
def logout():

    session.pop("user", None)

    flash("Logged Out Successfully!")

    return redirect("/login")

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if "user" not in session:

        return redirect("/login")

    user = User.query.filter_by(
        username=session["user"]
    ).first()

    if request.method == "POST":

        title = request.form["title"]

        description = request.form["description"]

        new_task = Task(
            title=title,
            description=description,
            user_id=user.id
        )

        db.session.add(new_task)

        db.session.commit()

        flash("Task Added Successfully!")

        return redirect("/dashboard")

    tasks = Task.query.filter_by(
        user_id=user.id
    ).all()

    return render_template(
        "dashboard.html",
        tasks=tasks,
        username=session["user"]
    )

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "user" not in session:

        return redirect("/login")

    task = Task.query.get(id)

    if request.method == "POST":

        task.title = request.form["title"]

        task.description = request.form["description"]

        db.session.commit()

        flash("Task Updated Successfully!")

        return redirect("/dashboard")

    return render_template("edit.html", task=task)

@app.route("/delete/<int:id>")
def delete(id):

    if "user" not in session:

        return redirect("/login")

    task = Task.query.get(id)

    db.session.delete(task)

    db.session.commit()

    flash("Task Deleted Successfully!")

    return redirect("/dashboard")

if __name__ == "__main__":
    app.run(debug=True)