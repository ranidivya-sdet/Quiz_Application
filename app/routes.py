# app/routes.py

import json
import os
import random
from functools import wraps
from flask import render_template, url_for, flash, redirect, request, session
from app import app, db, bcrypt
from app.forms import RegistrationForm, LoginForm, CategoryForm, QuestionForm, ResetPasswordForm, UserResetPasswordForm
from app.models import User, Question, Score, Category
from flask_login import login_user, current_user, logout_user, login_required
from sqlalchemy import desc
from sqlalchemy.sql.expression import func # For random selection

DEFAULT_CATEGORIES = [
    "General Knowledge",
    "Sports",
    "History",
    "Riddles",
    "English",
    "Maths"
]

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not getattr(current_user, 'is_admin', False):
            flash('Administrator access required.', 'danger')
            return redirect(url_for('home'))
        return view_func(*args, **kwargs)
    return wrapper

# --- Route Definitions ---

@app.route("/")
@app.route("/home")
def home():
    return render_template('index.html', title='Home')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password_hash=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash(f'Account created for {form.username.data}! You can now log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if not user or not bcrypt.check_password_hash(user.password_hash, form.password.data):
            flash('Login Unsuccessful. Please check your email and password.', 'danger')
        else:
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            flash('Login Successful!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
    return render_template('login.html', title='Login', form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/reset-password', methods=['GET', 'POST'])
def user_reset_password():
    """User password reset - email, new password, and confirm password."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = UserResetPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if not user:
            flash('No account found with that email address.', 'danger')
        else:
            hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
            user.password_hash = hashed_password
            db.session.commit()
            flash('Your password has been reset successfully. You can now log in with your new password.', 'success')
            return redirect(url_for('login'))
    
    return render_template('user_reset_password.html', title='Reset Password', form=form)

@app.route("/dashboard")
@login_required
def dashboard():
    available_categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()

    if not available_categories:
        if Category.query.count() == 0:
            for name in DEFAULT_CATEGORIES:
                category = Category(name=name, description=f'Default {name} quiz category.', time_limit=90, is_active=True)
                db.session.add(category)
            db.session.commit()
            available_categories = Category.query.filter_by(is_active=True).order_by(Category.name).all()

    user_scores = Score.query.filter_by(user_id=current_user.id).order_by(Score.timestamp.desc()).all()
    total_quizzes = len(user_scores)
    average_pct = round(sum((score.score / score.total_questions * 100) for score in user_scores) / total_quizzes, 2) if total_quizzes else 0
    best_score = max((score.score for score in user_scores), default=0)
    recent_scores = user_scores[:5]

    category_stats = db.session.query(
        Score.category_name,
        func.count(Score.id).label('attempts'),
        func.avg(Score.score * 100.0 / Score.total_questions).label('avg_pct'),
        func.max(Score.score).label('best_score')
    ).filter(Score.user_id == current_user.id).group_by(Score.category_name).all()

    return render_template(
        'dashboard.html',
        title='Dashboard',
        categories=available_categories,
        total_quizzes=total_quizzes,
        average_pct=average_pct,
        best_score=best_score,
        recent_scores=recent_scores,
        category_stats=category_stats
    )

@app.route('/admin')
@login_required
@admin_required
def admin_panel():
    category_count = Category.query.count()
    question_count = Question.query.count()
    user_count = User.query.count()
    recent_scores = Score.query.order_by(Score.timestamp.desc()).limit(10).all()
    return render_template('admin_dashboard.html',
                           title='Admin',
                           category_count=category_count,
                           question_count=question_count,
                           user_count=user_count,
                           recent_scores=recent_scores)

@app.route('/admin/categories')
@login_required
@admin_required
def admin_categories():
    categories = Category.query.order_by(Category.name).all()
    return render_template('admin_categories.html', title='Manage Categories', categories=categories)

@app.route('/admin/categories/new', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_new_category():
    form = CategoryForm()
    if form.validate_on_submit():
        category = Category(
            name=form.name.data.strip(),
            description=form.description.data.strip() if form.description.data else None,
            time_limit=form.time_limit.data,
            is_active=form.is_active.data
        )
        db.session.add(category)
        db.session.commit()
        flash('Category created successfully.', 'success')
        return redirect(url_for('admin_categories'))
    return render_template('admin_category_form.html', title='New Category', form=form)

@app.route('/admin/categories/<int:category_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        category.name = form.name.data.strip()
        category.description = form.description.data.strip() if form.description.data else None
        category.time_limit = form.time_limit.data
        category.is_active = form.is_active.data
        db.session.commit()
        flash('Category updated successfully.', 'success')
        return redirect(url_for('admin_categories'))
    return render_template('admin_category_form.html', title='Edit Category', form=form, category=category)

@app.route('/admin/categories/<int:category_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    db.session.delete(category)
    db.session.commit()
    flash('Category deleted successfully.', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/questions')
@login_required
@admin_required
def admin_questions():
    questions = Question.query.order_by(Question.id.desc()).all()
    return render_template('admin_questions.html', title='Manage Questions', questions=questions)

@app.route('/admin/questions/new', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_new_question():
    form = QuestionForm()
    form.category.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    if form.validate_on_submit():
        category = Category.query.get(form.category.data)
        if not category:
            flash('Selected category not found.', 'danger')
            return redirect(url_for('admin_new_question'))
        question = Question(
            category_id=category.id,
            category_name=category.name,
            question_type=form.question_type.data,
            text=form.text.data.strip(),
            option_a=form.option_a.data.strip(),
            option_b=form.option_b.data.strip(),
            option_c=form.option_c.data.strip() if form.option_c.data else None,
            option_d=form.option_d.data.strip() if form.option_d.data else None,
            correct_answer=form.correct_answer.data
        )
        db.session.add(question)
        db.session.commit()
        flash('Question created successfully.', 'success')
        return redirect(url_for('admin_questions'))
    return render_template('admin_question_form.html', title='New Question', form=form)

@app.route('/admin/questions/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    form = QuestionForm(obj=question)
    form.category.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]
    form.category.data = question.category_id
    if form.validate_on_submit():
        category = Category.query.get(form.category.data)
        if not category:
            flash('Selected category not found.', 'danger')
            return redirect(url_for('admin_edit_question', question_id=question.id))
        question.category_id = category.id
        question.category_name = category.name
        question.question_type = form.question_type.data
        question.text = form.text.data.strip()
        question.option_a = form.option_a.data.strip()
        question.option_b = form.option_b.data.strip()
        question.option_c = form.option_c.data.strip() if form.option_c.data else None
        question.option_d = form.option_d.data.strip() if form.option_d.data else None
        question.correct_answer = form.correct_answer.data
        db.session.commit()
        flash('Question updated successfully.', 'success')
        return redirect(url_for('admin_questions'))
    return render_template('admin_question_form.html', title='Edit Question', form=form, question=question)

@app.route('/admin/questions/<int:question_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully.', 'success')
    return redirect(url_for('admin_questions'))

@app.route('/admin/import_questions')
@login_required
@admin_required
def admin_import_questions():
    quiz_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'quiz_data')
    imported = 0
    missing = 0
    error_files = []
    for filename in os.listdir(quiz_dir):
        if not filename.lower().endswith('.json'):
            continue
        path = os.path.join(quiz_dir, filename)
        try:
            with open(path, 'r', encoding='utf-8') as handle:
                payload = json.load(handle)
            for item in payload:
                category_name = item.get('cat') or item.get('category')
                if not category_name:
                    missing += 1
                    continue
                category = Category.query.filter_by(name=category_name).first()
                if not category:
                    category = Category(name=category_name, description='Imported quiz category', time_limit=item.get('time_limit', 90))
                    db.session.add(category)
                    db.session.flush()
                question_type = item.get('type', 'mcq')
                question = Question(
                    category_id=category.id,
                    category_name=category.name,
                    question_type=question_type,
                    text=item.get('txt', item.get('question', '')).strip(),
                    option_a=item.get('a', '').strip(),
                    option_b=item.get('b', '').strip(),
                    option_c=item.get('c', '').strip() if item.get('c') else None,
                    option_d=item.get('d', '').strip() if item.get('d') else None,
                    correct_answer=item.get('ans', item.get('correct_answer', 'a'))
                )
                db.session.add(question)
                imported += 1
            db.session.commit()
        except Exception as exc:
            db.session.rollback()
            error_files.append(filename)
    flash(f'Imported {imported} questions. Skipped {missing} invalid entries.', 'info')
    if error_files:
        flash(f'Failed to import from: {", ".join(error_files)}', 'danger')
    return redirect(url_for('admin_panel'))

@app.route('/profile')
@app.route('/profile/<int:user_id>')
@login_required
def profile(user_id=None):
    # If no user_id provided, show current user's profile
    if user_id is None:
        user_id = current_user.id
    
    # Check if user exists
    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('dashboard'))
    
    scores = Score.query.filter_by(user_id=user_id).order_by(Score.timestamp.desc()).all()
    total_quizzes = len(scores)
    average_pct = round(sum((score.score / score.total_questions * 100) for score in scores) / total_quizzes, 2) if total_quizzes else 0
    category_stats = db.session.query(
        Score.category_name,
        func.count(Score.id).label('attempts'),
        func.avg(Score.score * 100.0 / Score.total_questions).label('avg_pct'),
        func.max(Score.score).label('best_score')
    ).filter(Score.user_id == user_id).group_by(Score.category_name).all()
    return render_template('profile.html', title='Profile', user=user, total_quizzes=total_quizzes, average_pct=average_pct, category_stats=category_stats)

@app.route('/leaderboard')
@login_required
def leaderboard():
    leaderboard_data = db.session.query(
        User.username,
        func.count(Score.id).label('attempts'),
        func.sum(Score.score).label('total_score'),
        func.avg(Score.score * 100.0 / Score.total_questions).label('avg_pct')
    ).join(Score).filter(User.is_admin == False).group_by(User.id).order_by(desc(func.sum(Score.score))).limit(10).all()
    return render_template('leaderboard.html', title='Leaderboard', leaderboard=leaderboard_data)

@app.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    per_page = 10

    pagination = Score.query.filter_by(user_id=current_user.id)\
        .order_by(Score.timestamp.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)

    scores = pagination.items
    total_quizzes = pagination.total
    score_records = Score.query.filter_by(user_id=current_user.id).all()
    average_pct = round(sum((score.score / score.total_questions * 100) for score in score_records) / total_quizzes, 2) if total_quizzes else 0
    best_score = max((score.score for score in score_records), default=0)

    category_stats = db.session.query(
        Score.category_name,
        func.count(Score.id).label('attempts'),
        func.avg(Score.score * 100.0 / Score.total_questions).label('avg_pct'),
        func.max(Score.score).label('best_score')
    ).filter(Score.user_id == current_user.id).group_by(Score.category_name).all()

    return render_template(
        'history.html',
        title='History',
        scores=scores,
        total_quizzes=total_quizzes,
        average_pct=average_pct,
        best_score=best_score,
        category_stats=category_stats,
        pagination=pagination
    )

@app.route("/quiz/<string:category_name>", methods=['GET'])
@login_required
def start_quiz(category_name):
    actual_category = category_name.replace('_', ' ')
    category = Category.query.filter_by(name=actual_category, is_active=True).first()

    if not category:
        flash(f'Invalid or inactive category: {actual_category}', 'danger')
        return redirect(url_for('dashboard'))

    questions = Question.query.filter_by(category_id=category.id).order_by(func.random()).limit(5).all()

    if not questions or len(questions) < 5:
        flash(f'Not enough questions available for the {actual_category} category. Please try another category or check back later.', 'warning')
        return redirect(url_for('dashboard'))

    question_ids = [q.id for q in questions]
    session['current_quiz_question_ids'] = question_ids
    session['current_quiz_category_id'] = category.id

    return render_template('quiz.html', title=f'{actual_category} Quiz',
                           category_name=category_name, questions=questions,
                           question_ids=question_ids, time_limit=category.time_limit)

@app.route("/submit_quiz/<string:category_name>", methods=['POST'])
@login_required
def submit_quiz(category_name):
    actual_category = category_name.replace('_', ' ')
    category_id = session.get('current_quiz_category_id')
    category = Category.query.get(category_id) if category_id else None

    if not category or category.name != actual_category:
        flash('Quiz category mismatch. Please start a new quiz.', 'danger')
        return redirect(url_for('dashboard'))

    score = 0
    results_data = []

    question_ids_str = request.form.get('question_ids')
    if not question_ids_str:
        flash('Could not retrieve quiz questions. Please try again.', 'danger')
        return redirect(url_for('dashboard'))

    try:
        question_ids = [int(id) for id in question_ids_str.split(',')]
    except ValueError:
        flash('Invalid quiz data submitted.', 'danger')
        return redirect(url_for('dashboard'))

    if len(question_ids) != 5:
        flash('Invalid number of questions in quiz.', 'danger')
        return redirect(url_for('dashboard'))

    questions_in_quiz = Question.query.filter(Question.id.in_(question_ids)).all()
    if len(questions_in_quiz) != len(question_ids):
        flash('Some quiz questions could not be found. Please try again.', 'danger')
        return redirect(url_for('dashboard'))

    questions_dict = {q.id: q for q in questions_in_quiz}
    VALID_ANSWERS = {'a', 'b', 'c', 'd'}

    for q_id in question_ids:
        question = questions_dict.get(q_id)
        if not question:
            continue

        user_answer = request.form.get(f'q_{q_id}', '').lower()
        if user_answer not in VALID_ANSWERS:
            user_answer = None

        is_correct = (user_answer == question.correct_answer)
        if is_correct:
            score += 1

        results_data.append({
            'question': question,
            'user_answer': user_answer,
            'is_correct': is_correct
        })

    try:
        new_score = Score(
            score=score,
            user_id=current_user.id,
            category_name=category.name,
            total_questions=len(question_ids)
        )
        db.session.add(new_score)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error saving score: {e}")

    session.pop('current_quiz_question_ids', None)
    session.pop('current_quiz_category_id', None)

    flash(f'Quiz submitted! You scored {score}/{len(question_ids)}.', 'info')
    return render_template('results.html', title='Quiz Results',
                           category_name=category_name, score=score,
                           total_questions=len(question_ids),
                           results_data=results_data)


# --- Utility Route (Optional: Add sample data) ---
@app.route("/add_sample_data")
def add_sample_data():
    # --- WARNING: Run this only once or add checks to prevent duplicates ---
    print("Attempting to add sample data...")
    try:
        # Add sample user (optional, for testing without registration)
        # if not User.query.filter_by(email='test@example.com').first():
        #    hashed_pw = bcrypt.generate_password_hash('password').decode('utf-8')
        #    sample_user = User(username='tester', email='test@example.com', password_hash=hashed_pw)
        #    db.session.add(sample_user)

        # Add Sample GK Questions
        gk_questions_data = [
            {'cat': 'General Knowledge', 'txt': 'What is the capital of France?', 'a': 'Berlin', 'b': 'Madrid', 'c': 'Paris', 'd': 'Rome', 'ans': 'c'},
            {'cat': 'General Knowledge', 'txt': 'Which planet is known as the Red Planet?', 'a': 'Earth', 'b': 'Mars', 'c': 'Jupiter', 'd': 'Venus', 'ans': 'b'},
            {'cat': 'General Knowledge', 'txt': 'Who painted the Mona Lisa?', 'a': 'Michelangelo', 'b': 'Raphael', 'c': 'Leonardo da Vinci', 'd': 'Donatello', 'ans': 'c'},
            {'cat': 'General Knowledge', 'txt': 'What is the largest ocean on Earth?', 'a': 'Atlantic', 'b': 'Indian', 'c': 'Arctic', 'd': 'Pacific', 'ans': 'd'},
            {'cat': 'General Knowledge', 'txt': 'What is the currency of Japan?', 'a': 'Won', 'b': 'Yen', 'c': 'Dollar', 'd': 'Euro', 'ans': 'b'}
        ]
        # Add Sample Sports Questions

        riddles_questions_data = [
            {'cat': 'Riddles', 'txt': 'What has an eye but cannot see?', 'a': 'A needle', 'b': 'A potato', 'c': 'A button', 'd': 'A mirror', 'ans': 'a'},
            {'cat': 'Riddles', 'txt': 'What has to be broken before you can use it?', 'a': 'A promise', 'b': 'An egg', 'c': 'A secret', 'd': 'A rule', 'ans': 'b'},
            {'cat': 'Riddles', 'txt': 'What is full of holes but still holds water?', 'a': 'A sponge', 'b': 'A net', 'c': 'A sieve', 'd': 'A showerhead', 'ans': 'a'},
            {'cat': 'Riddles', 'txt': 'What question can you never answer yes to?', 'a': 'Are you happy?', 'b': 'Are you sleepy?', 'c': 'Are you there yet?', 'd': 'Are you dead?', 'ans': 'd'},
            {'cat': 'Riddles', 'txt': 'What has no voice but can still tell you stories?', 'a': 'A painting', 'b': 'A photograph', 'c': 'A book', 'd': 'A map', 'ans': 'c'}
        ]

        sports_questions_data = [
             {'cat': 'Sports', 'txt': 'Which country won the FIFA World Cup in 2022?', 'a': 'Brazil', 'b': 'France', 'c': 'Argentina', 'd': 'Germany', 'ans': 'c'},
             {'cat': 'Sports', 'txt': 'How many players are there in a standard basketball team on the court?', 'a': '5', 'b': '6', 'c': '7', 'd': '11', 'ans': 'a'},
             {'cat': 'Sports', 'txt': 'In which sport is the term "Grand Slam" commonly used?', 'a': 'Golf', 'b': 'Tennis', 'c': 'Cricket', 'd': 'Football', 'ans': 'b'},
             {'cat': 'Sports', 'txt': 'Which country hosted the 2016 Summer Olympics?', 'a': 'China', 'b': 'UK', 'c': 'Brazil', 'd': 'Japan', 'ans': 'c'},
             {'cat': 'Sports', 'txt': 'What is the national sport of Canada (Summer)?', 'a': 'Ice Hockey', 'b': 'Soccer', 'c': 'Lacrosse', 'd': 'Baseball', 'ans': 'c'}
        ]
        # Add more categories and questions here...
        # Example: History
        history_questions_data = [
            {'cat': 'History', 'txt': 'In what year did World War II end?', 'a': '1942', 'b': '1945', 'c': '1950', 'd': '1939', 'ans': 'b'},
            {'cat': 'History', 'txt': 'Who was the first President of the United States?', 'a': 'Abraham Lincoln', 'b': 'Thomas Jefferson', 'c': 'George Washington', 'd': 'John Adams', 'ans': 'c'},
            {'cat': 'History', 'txt': 'The ancient city of Rome was built on how many hills?', 'a': '5', 'b': '7', 'c': '9', 'd': '3', 'ans': 'b'},
            {'cat': 'History', 'txt': 'Which empire was ruled by Genghis Khan?', 'a': 'Ottoman Empire', 'b': 'Roman Empire', 'c': 'Mongol Empire', 'd': 'British Empire', 'ans': 'c'},
            {'cat': 'History', 'txt': 'Where did the Renaissance period primarily begin?', 'a': 'France', 'b': 'England', 'c': 'Spain', 'd': 'Italy', 'ans': 'd'}
        ]

        maths_questions_data = [
            {'cat': 'Maths', 'txt': 'What is the value of π (pi) rounded to two decimal places?', 'a': '3.15', 'b': '3.14', 'c': '3.16', 'd': '3.13', 'ans': 'b'},
            {'cat': 'Maths', 'txt': 'What is the area of a rectangle with a length of 10 cm and a width of 5 cm?', 'a': '15 sq cm', 'b': '30 sq cm', 'c': '50 sq cm', 'd': '100 sq cm', 'ans': 'c'},
            {'cat': 'Maths', 'txt': 'Solve for x: 2x + 5 = 11', 'a': '3', 'b': '4', 'c': '6', 'd': '8', 'ans': 'a'},
            {'cat': 'Maths', 'txt': 'What is 25% of 80?', 'a': '10', 'b': '15', 'c': '20', 'd': '25', 'ans': 'c'},
            {'cat': 'Maths', 'txt': 'What is the next number in the sequence: 2, 4, 8, 16, ... ?', 'a': '24', 'b': '30', 'c': '32', 'd': '64', 'ans': 'c'}
        ]

        english_questions_data = [
            {'cat': 'English', 'txt': 'What is the plural form of the word "child"?', 'a': 'childs', 'b': 'children', 'c': 'childes', 'd': 'childzen', 'ans': 'b'},
            {'cat': 'English', 'txt': 'Which of the following is a synonym for "happy"?', 'a': 'Sad', 'b': 'Angry', 'c': 'Joyful', 'd': 'Tired', 'ans': 'c'},
            {'cat': 'English', 'txt': 'Which tense is used in the sentence: "She is reading a book"?', 'a': 'Simple Present', 'b': 'Simple Past', 'c': 'Present Continuous', 'd': 'Past Continuous', 'ans': 'c'},
            {'cat': 'English', 'txt': 'Who wrote the play "Romeo and Juliet"?', 'a': 'Charles Dickens', 'b': 'Jane Austen', 'c': 'William Shakespeare', 'd': 'Mark Twain', 'ans': 'c'},
            {'cat': 'English', 'txt': 'Which of the following is the correct spelling?', 'a': 'Tomorrow', 'b': 'Tommorow', 'c': 'Tomorow', 'd': 'Tomarrow', 'ans': 'a'}
        ]

        # india_questions_data = [
        #     {'cat': 'India', 'txt': 'What is the capital of India?', 'a': 'Mumbai', 'b': 'Kolkata', 'c': 'New Delhi', 'd': 'Chennai', 'ans': 'c'},
        #     {'cat': 'India', 'txt': 'Which river is known as the "Ganges of the South"?', 'a': 'Godavari', 'b': 'Krishna', 'c': 'Kaveri', 'd': 'Narmada', 'ans': 'a'},
        #     {'cat': 'India', 'txt': 'Who was the first Prime Minister of India?', 'a': 'Mahatma Gandhi','b': 'Jawaharlal Nehru', 'c': 'Sardar Vallabhbhai Patel', 'd': 'Indira Gandhi', 'ans': 'b'},
        #     {'cat': 'India', 'txt': 'What is the national animal of India?', 'a': 'Lion', 'b': 'Elephant', 'c': 'Bengal Tiger', 'd': 'Peacock', 'ans': 'c'},
        #     {'cat': 'India', 'txt': 'Which Indian festival is known as the "Festival of Lights"?', 'a': 'Holi', 'b': 'Diwali', 'c': 'Dussehra', 'd': 'Pongal', 'ans': 'b'}
        # ]

        all_questions = gk_questions_data + sports_questions_data + history_questions_data + riddles_questions_data + maths_questions_data + english_questions_data # Combine lists

        existing_texts = {q.text for q in Question.query.all()} # Avoid adding duplicates

        count = 0
        for q_data in all_questions:
             if q_data['txt'] not in existing_texts:
                question = Question(
                    category_name=q_data['cat'],
                    text=q_data['txt'],
                    option_a=q_data['a'],
                    option_b=q_data['b'],
                    option_c=q_data['c'],
                    option_d=q_data['d'],
                    correct_answer=q_data['ans']
                )
                db.session.add(question)
                existing_texts.add(q_data['txt']) # Add newly added text to check set
                count += 1

        db.session.commit()
        message = f"Sample data check complete. Added {count} new questions."
        print(message)
        flash(message, 'info')
    except Exception as e:
        db.session.rollback() # Rollback in case of error
        error_msg = f"Error adding sample data: {e}"
        print(error_msg)
        flash(error_msg, 'danger')

    return redirect(url_for('home'))

@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    """Display list of all users with their details."""
    page = request.args.get('page', 1, type=int)
    users = User.query.paginate(page=page, per_page=10)
    return render_template('admin_users.html', title='Manage Users', users=users)

@app.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def admin_delete_user(user_id):
    """Delete a user account."""
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('admin_users'))
    
    user = User.query.get_or_404(user_id)
    username = user.username
    
    # Delete user's scores first (due to foreign key constraint)
    Score.query.filter_by(user_id=user_id).delete()
    
    # Delete the user
    db.session.delete(user)
    db.session.commit()
    
    flash(f'User "{username}" has been deleted successfully.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/users/<int:user_id>/reset-password', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_reset_password(user_id):
    """Reset a user's password."""
    user = User.query.get_or_404(user_id)
    
    # Prevent admin from resetting their own password through this route
    if user_id == current_user.id:
        flash('Use your profile settings to change your own password.', 'warning')
        return redirect(url_for('admin_users'))
    
    form = ResetPasswordForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user.password_hash = hashed_password
        db.session.commit()
        flash(f'Password for user "{user.username}" has been reset successfully.', 'success')
        return redirect(url_for('admin_users'))
    
    return render_template('admin_reset_password.html', title='Reset Password', user=user, form=form)