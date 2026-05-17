# app/models.py

from datetime import datetime
from app import db, login_manager
from flask_login import UserMixin

# Flask-Login requires a user_loader function to load users by ID
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(60), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    scores = db.relationship('Score', backref='player', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"User('{self.username}', '{self.email}', admin={self.is_admin})"

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(500), nullable=True)
    time_limit = db.Column(db.Integer, nullable=False, default=90)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    questions = db.relationship('Question', backref='category', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"Category('{self.name}', active={self.is_active}, time_limit={self.time_limit})"

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    category_name = db.Column(db.String(100), nullable=False)
    question_type = db.Column(db.String(20), nullable=False, default='mcq')
    text = db.Column(db.String(500), nullable=False)
    option_a = db.Column(db.String(200), nullable=False)
    option_b = db.Column(db.String(200), nullable=False)
    option_c = db.Column(db.String(200), nullable=True)
    option_d = db.Column(db.String(200), nullable=True)
    correct_answer = db.Column(db.String(1), nullable=False) # Stores 'a', 'b', 'c', or 'd'

    def __repr__(self):
        return f"Question('{self.category_name}', type={self.question_type}, '{self.text[:30]}...')"

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category_name = db.Column(db.String(100), nullable=False)
    total_questions = db.Column(db.Integer, nullable=False, default=5)

    def __repr__(self):
        return f"Score({self.player.username}, {self.category_name}, {self.score}/{self.total_questions})"

    def percentage(self):
        return (self.score / self.total_questions * 100) if self.total_questions > 0 else 0