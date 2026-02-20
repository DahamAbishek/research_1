"""
Django Management Command: load_questions_from_docx

This script parses the STEM Question Bank DOCX file and loads all questions
into the Django database.

Usage:
1. Copy this file to: learning/management/commands/load_questions_from_docx.py
2. Run: python manage.py load_questions_from_docx /path/to/STEM_Question_Bank_1200.docx
"""

from django.core.management.base import BaseCommand
from learning.models import Question, Option, Topic, DifficultyLevel
import re


class Command(BaseCommand):
    help = 'Load questions from STEM Question Bank DOCX file'

    def add_arguments(self, parser):
        parser.add_argument('docx_file', type=str, help='Path to the DOCX file')

    def handle(self, *args, **options):
        try:
            from docx import Document
        except ImportError:
            self.stdout.write(self.style.ERROR(
                'python-docx is not installed. Run: pip install python-docx'
            ))
            return

        docx_path = options['docx_file']

        self.stdout.write(f'Loading questions from: {docx_path}')

        # Load the document
        try:
            doc = Document(docx_path)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error loading file: {e}'))
            return

        # Get all topics and difficulties from database
        topics = {t.name: t for t in Topic.objects.all()}
        difficulties = {d.name: d for d in DifficultyLevel.objects.all()}

        self.stdout.write(f'Topics in DB: {list(topics.keys())}')
        self.stdout.write(f'Difficulties in DB: {list(difficulties.keys())}')

        # Parse the document
        current_topic = None
        current_age = None
        current_difficulty = None

        current_question = None
        current_options = []

        questions_created = 0
        questions_skipped = 0

        for para in doc.paragraphs:
            text = para.text.strip()

            if not text:
                continue

            # Check for section header: "Topic: Science | Age: 7-9 | Difficulty: Easy"
            if text.startswith('Topic:'):
                # Save previous question if exists
                if current_question and len(current_options) == 4:
                    saved = self.save_question(
                        current_question, current_options,
                        current_topic, current_age, current_difficulty,
                        topics, difficulties
                    )
                    if saved:
                        questions_created += 1
                    else:
                        questions_skipped += 1
                    current_question = None
                    current_options = []

                # Parse header
                match = re.match(
                    r'Topic:\s*(\w+)\s*\|\s*Age:\s*([\d\-\+]+)\s*\|\s*Difficulty:\s*(\w+)',
                    text
                )
                if match:
                    current_topic = match.group(1)
                    current_age = match.group(2)
                    current_difficulty = match.group(3)
                    self.stdout.write(f'Processing: {current_topic} | {current_age} | {current_difficulty}')
                continue

            # Check for question: "Q1. What is...?"
            if re.match(r'^Q\d+\.', text):
                # Save previous question if exists
                if current_question and len(current_options) == 4:
                    saved = self.save_question(
                        current_question, current_options,
                        current_topic, current_age, current_difficulty,
                        topics, difficulties
                    )
                    if saved:
                        questions_created += 1
                    else:
                        questions_skipped += 1

                # Start new question
                current_question = re.sub(r'^Q\d+\.\s*', '', text)
                current_options = []
                continue

            # Check for option: "A) Answer text" or "A) Answer text ✓"
            option_match = re.match(r'^([A-D])\)\s*(.+)', text)
            if option_match and current_question:
                label = option_match.group(1)
                option_text = option_match.group(2)
                is_correct = '✓' in option_text or '✔' in option_text
                option_text = option_text.replace('✓', '').replace('✔', '').strip()

                current_options.append({
                    'label': label,
                    'text': option_text,
                    'is_correct': is_correct
                })

        # Save last question
        if current_question and len(current_options) == 4:
            saved = self.save_question(
                current_question, current_options,
                current_topic, current_age, current_difficulty,
                topics, difficulties
            )
            if saved:
                questions_created += 1
            else:
                questions_skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Successfully created {questions_created} questions!'
        ))
        self.stdout.write(f'⏭️  Skipped {questions_skipped} questions (duplicates or errors)')

        # Print summary
        self.stdout.write('\n--- Question Summary by Topic ---')
        for topic_name, topic in topics.items():
            count = Question.objects.filter(topic=topic).count()
            self.stdout.write(f'{topic_name}: {count} questions')

    def save_question(self, question_text, options, topic_name, age_group, difficulty_name, topics, difficulties):
        """Save a question and its options to the database."""

        # Validate
        if topic_name not in topics:
            return False
        if difficulty_name not in difficulties:
            return False

        topic = topics[topic_name]
        difficulty = difficulties[difficulty_name]

        # Check for duplicate
        if Question.objects.filter(question_text=question_text, topic=topic).exists():
            return False

        # Validate options - must have exactly one correct answer
        correct_count = sum(1 for o in options if o['is_correct'])
        if correct_count != 1:
            self.stdout.write(self.style.WARNING(
                f'Skipping question with {correct_count} correct answers: {question_text[:50]}...'
            ))
            return False

        try:
            # Create question
            question = Question.objects.create(
                question_text=question_text,
                topic=topic,
                difficulty=difficulty,
                age_group=age_group,
                base_points=4,
                is_active=True
            )

            # Create options
            for opt in options:
                Option.objects.create(
                    question=question,
                    option_label=opt['label'],
                    option_text=opt['text'],
                    is_correct=opt['is_correct']
                )

            return True

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error saving question: {e}'))
            return False