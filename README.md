
# InkSpace — Multi-User Publishing Platform

InkSpace is a Flask-based blogging platform where users can create accounts, publish articles, and manage their own content.

## Features

- User registration and login
- Secure password hashing
- Flask-Login session management
- Create and publish blog posts
- Edit and delete posts
- Author-based access control
- SQLite database integration
- Responsive editorial-style interface
- CSRF-protected forms

## Technology Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- SQLite
- HTML5
- CSS3

## Project Structure

```text
Day69_InkSpace/
├── app.py
├── forms.py
├── requirements.txt
├── templates/
└── static/
    └── style.css
```

## Installation

1. Clone the repository.

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate into the project folder.

```bash
cd Day69_InkSpace
```

3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Set a secure Flask secret key.

Windows PowerShell:

```powershell
$env:SECRET_KEY="replace-with-a-private-random-secret"
```

5. Run the application.

```bash
python app.py
```

6. Open:

http://127.0.0.1:5000/

The SQLite database is created automatically in the instance folder.

## Security

- Passwords are stored as hashes, not plain-text values.
- Forms use CSRF protection.
- Authenticated routes protect content creation.
- Author ownership is checked before editing and deleting posts.

## Learning Objectives

This project demonstrates Flask authentication, relational database design, ORM relationships, session management, form validation, and authorization.

## Status

Educational portfolio project.
