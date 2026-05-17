#!/usr/bin/env python
"""
Remove duplicate questions from the database.
Keeps the first occurrence of each question and removes duplicates.
"""

import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app import app, db
from app.models import Question, Category
from sqlalchemy import func

def remove_duplicate_questions():
    """Remove duplicate questions, keeping only the first occurrence."""
    
    with app.app_context():
        print("="*60)
        print("REMOVING DUPLICATE QUESTIONS")
        print("="*60)
        
        # Get all questions grouped by text to find duplicates
        duplicate_groups = db.session.query(
            Question.text,
            Question.category_id,
            func.count(Question.id).label('count')
        ).group_by(Question.text, Question.category_id).having(
            func.count(Question.id) > 1
        ).all()
        
        if not duplicate_groups:
            print("\n✓ No duplicates found!")
            print_summary()
            return
        
        total_duplicates_removed = 0
        
        for question_text, category_id, count in duplicate_groups:
            print(f"\nFound {count} copies of: {question_text[:50]}...")
            
            # Get all duplicates for this question
            duplicates = Question.query.filter_by(
                text=question_text,
                category_id=category_id
            ).order_by(Question.id).all()
            
            # Keep the first one, delete the rest
            for dup in duplicates[1:]:
                db.session.delete(dup)
                total_duplicates_removed += 1
                print(f"  • Deleted duplicate (ID: {dup.id})")
        
        db.session.commit()
        print(f"\n✓ Deleted {total_duplicates_removed} duplicate questions")
        print_summary()


def print_summary():
    """Print summary statistics."""
    with app.app_context():
        print("\n" + "="*60)
        print("DATABASE SUMMARY")
        print("="*60)
        
        total_questions = Question.query.count()
        
        print(f"Total Questions: {total_questions}")
        print("\nBreakdown by Category:")
        
        categories = Category.query.all()
        for cat in categories:
            count = Question.query.filter_by(category_id=cat.id).count()
            print(f"  {cat.name}: {count}")


if __name__ == '__main__':
    try:
        remove_duplicate_questions()
        print("\n✓ Script completed successfully!")
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        sys.exit(1)
