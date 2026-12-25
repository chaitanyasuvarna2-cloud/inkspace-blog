
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField
from wtforms.validators import (
    DataRequired, Length, EqualTo, Email
)


class RegisterForm(FlaskForm):
    name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=2, max=80)]
    )

    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email(), Length(max=120)]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8)]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match.")
        ]
    )

    submit = SubmitField("Create Account")


class LoginForm(FlaskForm):
    email = StringField(
        "Email Address",
        validators=[DataRequired(), Email()]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )

    submit = SubmitField("Login")


class PostForm(FlaskForm):
    title = StringField(
        "Post Title",
        validators=[DataRequired(), Length(min=3, max=150)]
    )

    subtitle = StringField(
        "Subtitle",
        validators=[DataRequired(), Length(max=200)]
    )

    body = TextAreaField(
        "Your Story",
        validators=[DataRequired(), Length(min=20)]
    )

    submit = SubmitField("Publish Post")


class DeleteForm(FlaskForm):
    submit = SubmitField("Delete Post")
