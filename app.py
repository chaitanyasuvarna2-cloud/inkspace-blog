import os
from datetime import datetime, timezone

from flask import Flask, render_template, redirect, url_for, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user,
    login_required, logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

from forms import RegisterForm, LoginForm, PostForm, DeleteForm
from flask_wtf.csrf import CSRFProtect

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

database_url = os.environ.get("DATABASE_URL", "")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url or (
    "sqlite:///" + os.path.join(app.instance_path, "inkspace.db")
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

os.makedirs(app.instance_path, exist_ok=True)

db = SQLAlchemy(app)
csrf = CSRFProtect(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."


# USER DATABASE MODEL
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    posts = db.relationship("BlogPost", back_populates="author")


# BLOG POST DATABASE MODEL
class BlogPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    subtitle = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    author_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    author = db.relationship("User", back_populates="posts")


# LOAD LOGGED-IN USER
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# HOME PAGE
@app.route("/")
def home():
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    return render_template("index.html", posts=posts)


# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    form = RegisterForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("An account with this email already exists.", "error")
            return render_template("register.html", form=form)

        user = User(
            name=form.name.data.strip(),
            email=email,
            password_hash=generate_password_hash(form.password.data)
        )

        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash("Your account has been created successfully!", "success")

        return redirect(url_for("home"))

    return render_template("register.html", form=form)


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home"))

    form = LoginForm()

    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(
            user.password_hash, form.password.data
        ):
            login_user(user)
            flash("Welcome back!", "success")
            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")

    return render_template("login.html", form=form)


# LOGOUT
@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("home"))


# CREATE POST
@app.route("/create-post", methods=["GET", "POST"])
@login_required
def create_post():
    form = PostForm()

    if form.validate_on_submit():
        post = BlogPost(
            title=form.title.data.strip(),
            subtitle=form.subtitle.data.strip(),
            body=form.body.data.strip(),
            author=current_user
        )

        db.session.add(post)
        db.session.commit()

        flash("Your article has been published!", "success")
        return redirect(url_for("home"))

    return render_template("create_post.html", form=form)


# VIEW ONE POST
@app.route("/post/<int:post_id>")
def show_post(post_id):
    post = db.get_or_404(BlogPost, post_id)
    return render_template("post.html", post=post, delete_form=DeleteForm())


# EDIT POST — ONLY THE AUTHOR
@app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
@login_required
def edit_post(post_id):
    post = db.get_or_404(BlogPost, post_id)

    if post.author_id != current_user.id:
        abort(403)

    form = PostForm(obj=post)

    if form.validate_on_submit():
        post.title = form.title.data.strip()
        post.subtitle = form.subtitle.data.strip()
        post.body = form.body.data.strip()

        db.session.commit()

        flash("Your article has been updated.", "success")
        return redirect(url_for("show_post", post_id=post.id))

    return render_template("create_post.html", form=form, editing=True)


# DELETE POST — ONLY THE AUTHOR
@app.route("/delete-post/<int:post_id>", methods=["POST"])
@login_required
def delete_post(post_id):
    post = db.get_or_404(BlogPost, post_id)
    form = DeleteForm()

    if not form.validate_on_submit():
        abort(400)

    if post.author_id != current_user.id:
        abort(403)

    db.session.delete(post)
    db.session.commit()

    flash("Your article has been deleted.", "success")
    return redirect(url_for("home"))


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)