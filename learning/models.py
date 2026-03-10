from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum


class User(models.Model):


    # ---------- CHOICES ----------

    AGE_GROUP_CHOICES = [
        ('7-9', '7-9 years'),
        ('10-12', '10-12 years'),
        ('13-15', '13-15 years'),
        ('16-18', '16-18 years'),
        ('19+', '19+ years'),
    ]

    ROLE_CHOICES = [
        ('student', 'Student'),
        ('admin', 'Admin'),
    ]


    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(unique=True)

    total_time_spent = models.IntegerField(default=0)  # Total seconds spent on quizzes

    password = models.CharField(max_length=255)

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)

    age_group = models.CharField(max_length=10, choices=AGE_GROUP_CHOICES, null=True, blank=True)

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    current_difficulty = models.ForeignKey(
        'DifficultyLevel',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )

    total_points = models.IntegerField(default=0)

    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    # ---------- METHODS ----------

    def __str__(self):

        return f"{self.username} ({self.email})"

    def set_password(self, raw_password):

        self.password = make_password(raw_password)

    def check_password(self, raw_password):

        return check_password(raw_password, self.password)

    def get_full_name(self):

        return f"{self.first_name} {self.last_name}"

    def get_badge(self):
        """Get user's badge based on total points"""
        points = self.total_points or 0

        if points >= 1000:
            return 'Master'
        elif points >= 500:
            return 'Expert'
        elif points >= 250:
            return 'Scholar'
        elif points >= 100:
            return 'Learner'
        elif points >= 50:
            return 'Starter'
        elif points >= 1:
            return 'Beginner'
        else:
            return 'Newbie'  # For 0 points

# TABLE 2: Topic


class Topic(models.Model):


    name = models.CharField(max_length=50, unique=True)

    description = models.TextField(null=True, blank=True)

    icon = models.ImageField(upload_to='topic_icons/', null=True, blank=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        """Returns topic name when printed"""
        return self.name

    def get_question_count(self):
        return self.questions.count()



# TABLE 3: DifficultyLevel
# Purpose: Stores the 3 difficulty levels (Easy, Medium, Hard)


class DifficultyLevel(models.Model):

    name = models.CharField(max_length=20, unique=True)

    level_number = models.IntegerField(unique=True)

    points_multiplier = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)

    description = models.TextField(null=True, blank=True)

    class Meta:

        ordering = ['level_number']

    def __str__(self):

        return self.name

    def get_next_level(self):

        return DifficultyLevel.objects.filter(level_number=self.level_number + 1).first()

    def get_previous_level(self):

        return DifficultyLevel.objects.filter(level_number=self.level_number - 1).first()



# TABLE 4: UserTopic (Junction Table)

# Purpose: Links users to their selected topics (many-to-many relationship)

class UserTopic(models.Model):

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_topics')

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='user_topics')

    selected_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        unique_together = ['user', 'topic']

    def __str__(self):
        return f"{self.user.username} - {self.topic.name}"



# TABLE 5: Question


class Question(models.Model):

    AGE_GROUP_CHOICES = [
        ('7-9', '7-9 years'),
        ('10-12', '10-12 years'),
        ('13-15', '13-15 years'),
        ('16-18', '16-18 years'),
        ('19+', '19+ years'),
    ]

    question_text = models.TextField()

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='questions')

    difficulty = models.ForeignKey(DifficultyLevel, on_delete=models.CASCADE, related_name='questions')

    age_group = models.CharField(max_length=10, choices=AGE_GROUP_CHOICES)

    base_points = models.IntegerField(default=4)

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_questions'
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question_text[:50] + "..." if len(self.question_text) > 50 else self.question_text

    def get_options(self):

        return self.options.all()

    def get_correct_option(self):

        return self.options.filter(is_correct=True).first()

    def calculate_points(self):

        return int(self.base_points * self.difficulty.points_multiplier)


# TABLE 6: Option
# Purpose: Stores the 4 answer options for each question


class Option(models.Model):

    OPTION_LABELS = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
    ]

    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')

    option_text = models.CharField(max_length=255)

    option_label = models.CharField(max_length=1, choices=OPTION_LABELS)

    is_correct = models.BooleanField(default=False)

    class Meta:

        ordering = ['option_label']
        unique_together = ['question', 'option_label']

    def __str__(self):
        """Returns option label and text"""
        return f"{self.option_label}. {self.option_text}"



# TABLE 7: UserProgress
# Purpose: Tracks each user's overall progress per topic


class UserProgress(models.Model):



    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='user_progress')

    total_questions = models.IntegerField(default=0)

    total_correct = models.IntegerField(default=0)

    total_points = models.IntegerField(default=0)

    best_streak = models.IntegerField(default=0)

    current_streak = models.IntegerField(default=0)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'topic']

        verbose_name_plural = 'User Progress'

    def __str__(self):
        return f"{self.user.username} - {self.topic.name}"

    def get_accuracy(self):

        if self.total_questions == 0:
            return 0
        return round((self.total_correct / self.total_questions) * 100, 2)

    def update_streak(self, is_correct):

        if is_correct:
            self.current_streak += 1
            if self.current_streak > self.best_streak:
                self.best_streak = self.current_streak
        else:
            self.current_streak = 0
        self.save()


# TABLE 8: Milestone
# Purpose: Tracks each set of 10 questions (milestone)


class Milestone(models.Model):


    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    RECOMMENDATION_CHOICES = [
        ('lower', 'Lower Difficulty'),
        ('stay', 'Stay at Current Level'),
        ('higher', 'Higher Difficulty'),
    ]

    RESPONSE_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='milestones')


    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='milestones')


    difficulty = models.ForeignKey(DifficultyLevel, on_delete=models.CASCADE, related_name='milestones')


    milestone_number = models.IntegerField(default=1)


    target_questions = models.IntegerField(default=10)


    questions_answered = models.IntegerField(default=0)


    questions_correct = models.IntegerField(default=0)


    score_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    points_earned = models.IntegerField(default=0)


    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='in_progress')


    recommendation = models.CharField(
        max_length=10,
        choices=RECOMMENDATION_CHOICES,
        null=True,
        blank=True
    )


    user_response = models.CharField(
        max_length=10,
        choices=RESPONSE_CHOICES,
        default='pending'
    )


    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Order by most recent first
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.username} - {self.topic.name} - Milestone {self.milestone_number}"

    def is_complete(self):

        return self.questions_answered >= self.target_questions

    def calculate_score(self):

        if self.target_questions == 0:
            return 0
        return round((self.questions_correct / self.target_questions) * 100, 2)

    def get_recommendation(self):

        score = self.calculate_score()

        # Get thresholds from SystemSettings (with defaults if not set)
        upgrade_threshold = SystemSettings.get_upgrade_threshold()  # Default: 90
        downgrade_threshold = SystemSettings.get_downgrade_threshold()  # Default: 60

        if score < downgrade_threshold:
            return 'lower'
        elif score >= upgrade_threshold:
            return 'higher'
        else:
            return 'stay'


    def complete_milestone(self):

        from django.utils import timezone

        self.status = 'completed'
        self.score_percentage = self.calculate_score()
        self.recommendation = self.get_recommendation()
        self.completed_at = timezone.now()
        self.save()



# TABLE 9: QuestionAttempt

# Purpose: Records each individual question answer


class QuestionAttempt(models.Model):


    # Which user made this attempt?
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attempts')

    # Which milestone does this attempt belong to?
    # This links the attempt to a set of 10 questions
    milestone = models.ForeignKey(Milestone, on_delete=models.CASCADE, related_name='attempts')

    # Which question was answered?
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='attempts')

    # Which option did the user select?
    selected_option = models.ForeignKey(Option, on_delete=models.CASCADE, related_name='attempts')

    # Was the answer correct?
    # This is stored separately for quick access (instead of checking selected_option.is_correct every time)
    is_correct = models.BooleanField()

    # How long did the user take to answer? (in seconds)
    # Timer counts UP from 0, so this stores the final time
    time_taken_seconds = models.IntegerField(default=0)

    # Points earned for this question
    # 0 if wrong, calculated points if correct
    points_earned = models.IntegerField(default=0)

    # Which question number was this in the milestone? (1-10)
    question_number = models.IntegerField(default=1)

    # When was this question answered?
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Order by question number within a milestone
        ordering = ['milestone', 'question_number']

    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{self.user.username} - Q{self.question_number} {status} ({self.time_taken_seconds}s)"

    def save(self, *args, **kwargs):

        # Check if the selected option is correct
        self.is_correct = self.selected_option.is_correct

        # Calculate points if correct, 0 if wrong
        if self.is_correct:
            self.points_earned = self.question.calculate_points()
        else:
            self.points_earned = 0

        # Call the original save method to actually save to database
        super().save(*args, **kwargs)



# TABLE 10: UserAnsweredQuestion

# Purpose: Tracks which questions a user has already seen


class UserAnsweredQuestion(models.Model):


    # Which user answered this question?
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answered_questions')

    # Which question was answered?
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answered_by_users')

    # When was this question answered?
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Prevent duplicate entries - a user can only answer a question once
        unique_together = ['user', 'question']

        # Order by most recent first
        ordering = ['-answered_at']

    def __str__(self):
        return f"{self.user.username} answered Q{self.question.id}"


# TABLE 11: SystemSettings

# Purpose: Stores admin-configurable settings for the system


class SystemSettings(models.Model):
    """
    Stores system-wide settings that admin can configure.

    Example rows:
    | id | setting_key         | setting_value | description                          |
    | 1  | milestone_size      | 10            | Number of questions per milestone    |
    | 2  | upgrade_threshold   | 90            | Score % to suggest higher difficulty |
    | 3  | downgrade_threshold | 60            | Score % to suggest lower difficulty  |

    This uses a key-value pattern - each setting is a row with key and value.
    """

    setting_key = models.CharField(max_length=50, unique=True)


    setting_value = models.CharField(max_length=100)


    description = models.TextField(null=True, blank=True)


    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_settings'
    )


    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'System Settings'

    def __str__(self):
        return f"{self.setting_key} = {self.setting_value}"

    @classmethod
    def get_setting(cls, key, default=None):
        """
        Get a setting value by its key.

        What is @classmethod?
        - Normal methods use 'self' and work on ONE object
        - Class methods use 'cls' and work on the WHOLE table
        - We can call this without creating an object first

        Usage:
        milestone_size = SystemSettings.get_setting('milestone_size', default='10')

        Parameters:
        - key: The setting name to look for
        - default: Value to return if setting doesn't exist

        Returns: The setting value as a string, or default if not found
        """
        try:
            setting = cls.objects.get(setting_key=key)
            return setting.setting_value
        except cls.DoesNotExist:
            return default

    @classmethod
    def get_setting_as_int(cls, key, default=0):
        """
        Get a setting value as an integer.

        Usage:
        milestone_size = SystemSettings.get_setting_as_int('milestone_size', default=10)

        Returns: The setting value as an integer
        """
        value = cls.get_setting(key, default=str(default))
        try:
            return int(value)
        except (ValueError, TypeError):
            return default

    @classmethod
    def set_setting(cls, key, value, description=None, updated_by=None):
        """
        Create or update a setting.

        Usage:
        SystemSettings.set_setting('milestone_size', '10', 'Questions per milestone', admin_user)

        Parameters:
        - key: The setting name
        - value: The new value
        - description: Optional description
        - updated_by: The admin user making the change
        """
        setting, created = cls.objects.update_or_create(
            setting_key=key,
            defaults={
                'setting_value': str(value),
                'description': description,
                'updated_by': updated_by
            }
        )
        return setting

    @classmethod
    def get_milestone_size(cls):
        """
        Shortcut method to get milestone size.

        Usage: size = SystemSettings.get_milestone_size()  # Returns 10
        """
        return cls.get_setting_as_int('milestone_size', default=10)

    @classmethod
    def get_upgrade_threshold(cls):
        """
        Shortcut method to get upgrade threshold percentage.

        Usage: threshold = SystemSettings.get_upgrade_threshold()  # Returns 90
        """
        return cls.get_setting_as_int('upgrade_threshold', default=90)

    @classmethod
    def get_downgrade_threshold(cls):
        """
        Shortcut method to get downgrade threshold percentage.

        Usage: threshold = SystemSettings.get_downgrade_threshold()  # Returns 60
        """
        return cls.get_setting_as_int('downgrade_threshold', default=60)


class LearningStreak(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='learning_streak')
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    last_activity_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def update_streak(self):
        """Update streak based on today's activity"""
        today = timezone.now().date()

        if self.last_activity_date is None:
            # First activity ever
            self.current_streak = 1
            self.longest_streak = 1
        elif self.last_activity_date == today:
            # Already recorded today, no change
            return
        elif self.last_activity_date == today - timedelta(days=1):
            # Consecutive day - increase streak
            self.current_streak += 1
            if self.current_streak > self.longest_streak:
                self.longest_streak = self.current_streak
        else:
            # Streak broken - reset to 1
            self.current_streak = 1

        self.last_activity_date = today
        self.save()

    def __str__(self):
        return f"{self.user.username}'s streak: {self.current_streak} days"

    class Meta:
        verbose_name = "Learning Streak"
        verbose_name_plural = "Learning Streaks"


class StudyGoal(models.Model):
    GOAL_TYPES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_goals')
    goal_type = models.CharField(max_length=10, choices=GOAL_TYPES, default='daily')
    target_questions = models.IntegerField(default=10)
    target_minutes = models.IntegerField(default=30)
    target_accuracy = models.IntegerField(default=70)  # Percentage
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def get_progress(self):
        """Calculate progress towards goal"""
        now = timezone.now()

        if self.goal_type == 'daily':
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
        else:  # weekly
            # Start from Monday of current week
            days_since_monday = now.weekday()
            start_date = now - timedelta(days=days_since_monday)
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)

        attempts = QuestionAttempt.objects.filter(
            user=self.user,
            answered_at__gte=start_date
        )

        total_questions = attempts.count()
        correct_answers = attempts.filter(is_correct=True).count()
        total_time = attempts.aggregate(Sum('time_taken_seconds'))['time_taken_seconds__sum'] or 0
        accuracy = (correct_answers / total_questions * 100) if total_questions > 0 else 0

        # Calculate progress percentages
        questions_progress = min(100,
                                 (total_questions / self.target_questions * 100)) if self.target_questions > 0 else 0
        minutes_progress = min(100, (total_time / 60 / self.target_minutes * 100)) if self.target_minutes > 0 else 0

        # Check if goals are met
        questions_met = total_questions >= self.target_questions
        minutes_met = (total_time / 60) >= self.target_minutes
        accuracy_met = accuracy >= self.target_accuracy

        return {
            'questions_completed': total_questions,
            'questions_target': self.target_questions,
            'questions_progress': round(questions_progress, 1),
            'questions_met': questions_met,
            'minutes_completed': round(total_time / 60, 1),
            'minutes_target': self.target_minutes,
            'minutes_progress': round(minutes_progress, 1),
            'minutes_met': minutes_met,
            'current_accuracy': round(accuracy, 1),
            'target_accuracy': self.target_accuracy,
            'accuracy_met': accuracy_met,
            'all_goals_met': questions_met and minutes_met and accuracy_met
        }

    def __str__(self):
        return f"{self.user.username}'s {self.goal_type} goal"

    class Meta:
        verbose_name = "Study Goal"
        verbose_name_plural = "Study Goals"