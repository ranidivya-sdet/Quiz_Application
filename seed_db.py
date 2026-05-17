#!/usr/bin/env python
"""
Seed script to populate the Quiz Game database with initial data.
Run this after setting up the application for the first time.
"""

import json
import os
import sys
from pathlib import Path

# Add the project root to the Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app import app, db, create_tables
from app.models import Category, Question, User
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

def seed_database():
    """Populate the database with initial data."""
    
    with app.app_context():
        # Create tables if they don't exist
        print("Creating database tables...")
        create_tables()
        
        # Create default categories if they don't exist
        default_categories = {
            "General Knowledge": "Test your knowledge across various topics",
            "Sports": "Questions about sports, athletes, and competitions",
            "History": "Historical events, dates, and important figures",
            "Riddles": "Brain teasers and tricky riddles",
            "English": "English language, grammar, and vocabulary",
            "Maths": "Mathematics problems and calculations"
        }
        
        print("\nCreating categories...")
        for category_name, description in default_categories.items():
            existing = Category.query.filter_by(name=category_name).first()
            if not existing:
                category = Category(
                    name=category_name,
                    description=description,
                    time_limit=90,
                    is_active=True
                )
                db.session.add(category)
                print(f"  ✓ Created category: {category_name}")
            else:
                print(f"  ℹ Category already exists: {category_name}")
        
        db.session.commit()
        
        # Import questions from JSON file
        quiz_data_dir = project_root / 'quiz_data'
        questions_imported = 0
        
        print("\nImporting questions...")
        for json_file in quiz_data_dir.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    questions_data = json.load(f)
                
                if not questions_data:
                    print(f"  ℹ {json_file.name}: No questions found (file is empty)")
                    continue
                
                for item in questions_data:
                    category_name = item.get('category') or item.get('cat')
                    if not category_name:
                        print(f"  ⚠ Skipped question without category")
                        continue
                    
                    category = Category.query.filter_by(name=category_name).first()
                    if not category:
                        category = Category(
                            name=category_name,
                            description=f'{category_name} quiz category',
                            time_limit=item.get('time_limit', 90),
                            is_active=True
                        )
                        db.session.add(category)
                        db.session.flush()
                    
                    # Check if question already exists
                    existing_q = Question.query.filter_by(
                        text=item.get('txt') or item.get('question', ''),
                        category_id=category.id
                    ).first()
                    
                    if not existing_q:
                        question = Question(
                            category_id=category.id,
                            category_name=category.name,
                            question_type=item.get('type', 'mcq'),
                            text=(item.get('txt') or item.get('question', '')).strip(),
                            option_a=item.get('a', '').strip(),
                            option_b=item.get('b', '').strip(),
                            option_c=item.get('c', '').strip() if item.get('c') else None,
                            option_d=item.get('d', '').strip() if item.get('d') else None,
                            correct_answer=item.get('ans') or item.get('correct_answer', 'a')
                        )
                        db.session.add(question)
                        questions_imported += 1
                
                db.session.commit()
                print(f"  ✓ Imported from {json_file.name}")
            
            except json.JSONDecodeError:
                print(f"  ✗ Error: {json_file.name} is not valid JSON")
            except Exception as e:
                db.session.rollback()
                print(f"  ✗ Error importing {json_file.name}: {str(e)}")
        
        # Create a test admin user if it doesn't exist
        print("\nSetting up test user...")
        test_user = User.query.filter_by(username='testadmin').first()
        if not test_user:
            hashed_password = bcrypt.generate_password_hash('admin123').decode('utf-8')
            admin_user = User(
                username='testadmin',
                email='admin@example.com',
                password_hash=hashed_password,
                is_admin=True
            )
            db.session.add(admin_user)
            db.session.commit()
            print("  ✓ Created admin user: testadmin / admin123")
        else:
            print("  ℹ Admin user already exists")
        
        # Print summary
        category_count = Category.query.count()
        question_count = Question.query.count()
        user_count = User.query.count()
        
        print("\n" + "="*50)
        print("DATABASE SEEDING COMPLETE")
        print("="*50)
        print(f"Categories: {category_count}")
        print(f"Questions: {question_count}")
        print(f"Users: {user_count}")
        print("\nYou can now run the application with: python run.py")


if __name__ == '__main__':
    try:
        seed_database()
    except Exception as e:
        print(f"\n✗ Error during seeding: {str(e)}")
        sys.exit(1)
