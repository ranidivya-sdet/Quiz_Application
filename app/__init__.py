# app/__init__.py

import os
import sqlite3
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from sqlalchemy import event, text
from sqlalchemy.engine import Engine
from config import get_config

# Load environment variables from .env file (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Note: python-dotenv not installed. Install with: pip install python-dotenv")

app = Flask(__name__)

# Load configuration from config.py
config = get_config()
app.config.from_object(config)

# Ensure instance folder exists
basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
instance_path = os.path.join(basedir, 'instance')
if not os.path.exists(instance_path):
    os.makedirs(instance_path)

# Initialize Extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)

# Configure Flask-Login
login_manager.login_view = 'login' # Route function name for the login page
login_manager.login_message_category = 'info' # Bootstrap category for flash messages

# Ensure SQLite enforces foreign key constraints on every connection
@event.listens_for(Engine, 'connect')
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

# Import routes and models after app initialization to avoid circular imports
# Need to import models first so routes can use them
from app import models # Although models.py is empty now, import it here
from app import routes

def ensure_user_is_admin_column():
    """Add the is_admin column if it is missing from the user table."""
    if db.engine.dialect.name == 'sqlite':
        with db.engine.connect() as connection:
            result = connection.execute(text("PRAGMA table_info(user);"))
            columns = [row[1] for row in result]
            if 'is_admin' not in columns:
                connection.execute(text("ALTER TABLE user ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0;"))
                connection.commit()

def ensure_question_columns():
    """Add missing question columns if the schema is outdated."""
    if db.engine.dialect.name == 'sqlite':
        with db.engine.connect() as connection:
            result = connection.execute(text("PRAGMA table_info(question);"))
            columns = [row[1] for row in result]

            has_category_id = 'category_id' in columns
            has_question_type = 'question_type' in columns

            if not has_category_id:
                connection.execute(text("ALTER TABLE question ADD COLUMN category_id INTEGER;"))

            if not has_question_type:
                connection.execute(text("ALTER TABLE question ADD COLUMN question_type VARCHAR(20) NOT NULL DEFAULT 'mcq';"))

            connection.commit()

            if not has_category_id:
                # Map existing questions to categories based on category_name
                questions = connection.execute(text("SELECT id, category_name FROM question WHERE category_id IS NULL;"))
                rows = questions.fetchall()
                for q_id, category_name in rows:
                    category_row = connection.execute(
                        text("SELECT id FROM category WHERE name = :name LIMIT 1"),
                        {"name": category_name}
                    ).fetchone()
                    category_id = category_row[0] if category_row else None
                    if category_id is None:
                        fallback = connection.execute(text("SELECT id FROM category LIMIT 1")).fetchone()
                        category_id = fallback[0] if fallback else None
                    if category_id is not None:
                        connection.execute(
                            text("UPDATE question SET category_id = :category_id WHERE id = :id"),
                            {"category_id": category_id, "id": q_id}
                        )
                connection.commit()

# Function to create database tables if they don't exist
def create_tables():
    with app.app_context():
        print("Creating database tables...")
        db.create_all()
        ensure_user_is_admin_column()
        ensure_question_columns()
        print("Database tables created or updated.")

_db_initialized = False

# Optional: Add a command to initialize the DB
@app.cli.command('init-db')
def init_db_command():
    """Creates the database tables."""
    create_tables()
    print('Initialized the database.')

# Initialize database on app startup (not on each request to avoid hanging)
try:
    create_tables()
except Exception as e:
    print(f"Warning: Could not initialize database: {e}")
