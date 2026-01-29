from django.db import models
from django.contrib.auth.hashers import make_password, check_password



class User(models.Model):
    """
    Stores student and admin accounts.

    Example row:
    | id | username | email           | role    | total_points |
    | 1  | john123  | john@email.com  | student | 433          |
    """

    # ---------- CHOICES ----------
    # These are like dropdown options - user can only pick from these values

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



    # unique=True means no two users can have the same username
    username = models.CharField(max_length=50, unique=True)

    # EmailField automatically validates that it's a proper email format
    email = models.EmailField(unique=True)

    # Password will be stored as encrypted text (hashed), not plain text
    password = models.CharField(max_length=255)

    # User's name - max 50 characters each
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)

    # choices= means user can only pick from AGE_GROUP_CHOICES
    # null=True means this field can be empty (new users haven't selected yet)
    # blank=True allows empty value in forms
    age_group = models.CharField(max_length=10, choices=AGE_GROUP_CHOICES, null=True, blank=True)

    # default='student' means new users are students unless specified otherwise
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    current_difficulty = models.ForeignKey(
        'DifficultyLevel',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )

    # default=0 means new users start with 0 points
    total_points = models.IntegerField(default=0)

    # Profile picture - can be empty (null=True, blank=True)
    # This stores the file path to the image
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    # auto_now_add=True automatically sets the date/time when user is created
    created_at = models.DateTimeField(auto_now_add=True)

    # auto_now=True automatically updates the date/time whenever user is saved
    updated_at = models.DateTimeField(auto_now=True)

    # ---------- METHODS ----------

    def __str__(self):
        """
        This method returns a readable name when you print the object.
        Example: print(user) shows "john123 (john@email.com)"
        """
        return f"{self.username} ({self.email})"

    def set_password(self, raw_password):
        """
        Encrypts the password before saving.
        Why: We never store plain text passwords for security.

        Usage: user.set_password('mypassword123')
        """
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """
        Checks if the provided password matches the stored encrypted password.
        Returns True if correct, False if wrong.

        Usage: if user.check_password('mypassword123'): ...
        """
        return check_password(raw_password, self.password)

    def get_full_name(self):
        """
        Returns the user's full name.

        Usage: user.get_full_name() returns "John Smith"
        """
        return f"{self.first_name} {self.last_name}"

    def get_badge(self):
        """
        Returns the user's current badge based on total points.

        Badge levels:
        - Starter: 100 pts
        - Learner: 300 pts
        - Achiever: 700 pts
        - Advanced: 1,500 pts
        - Expert: 3,000 pts
        - STEM Master: 5,000+ pts
        """
        points = self.total_points

        if points >= 5000:
            return 'STEM Master'
        elif points >= 3000:
            return 'Expert'
        elif points >= 1500:
            return 'Advanced'
        elif points >= 700:
            return 'Achiever'
        elif points >= 300:
            return 'Learner'
        elif points >= 100:
            return 'Starter'
        else:
            return 'No Badge'


# =============================================================================
# TABLE 2: Topic


class Topic(models.Model):
    """
    Stores STEM topics.

    Example rows:
    | id | name        | description                  | icon          | is_active |
    | 1  | Science     | Learn about the natural...   | science.png   | True      |
    | 2  | Mathematics | Numbers, calculations...     | math.png      | True      |
    | 3  | Engineering | Building and designing...    | engineer.png  | True      |
    | 4  | Technology  | Computers and digital...     | tech.png      | True      |
    """

    # Topic name - unique because we don't want duplicate topics
    name = models.CharField(max_length=50, unique=True)

    # Optional description explaining what this topic covers
    description = models.TextField(null=True, blank=True)

    # Optional icon image for the topic
    icon = models.ImageField(upload_to='topic_icons/', null=True, blank=True)

    # is_active allows admin to hide a topic without deleting it
    # default=True means new topics are active by default
    is_active = models.BooleanField(default=True)

    def __str__(self):
        """Returns topic name when printed"""
        return self.name

    def get_question_count(self):
        """
        Returns how many questions exist for this topic.

        Usage: topic.get_question_count() returns 150
        """
        return self.questions.count()


# =============================================================================
# TABLE 3: DifficultyLevel
# =============================================================================
# Purpose: Stores the 3 difficulty levels (Easy, Medium, Hard)


class DifficultyLevel(models.Model):
    """
    Stores difficulty levels with their point multipliers.

    Example rows:
    | id | name   | level_number | points_multiplier | description        |
    | 1  | Easy   | 1            | 1.0               | Beginner questions |
    | 2  | Medium | 2            | 1.5               | Intermediate...    |
    | 3  | Hard   | 3            | 2.5               | Advanced questions |
    """

    # Difficulty name
    name = models.CharField(max_length=20, unique=True)

    # Level number for ordering (1=Easy, 2=Medium, 3=Hard)

    level_number = models.IntegerField(unique=True)

    # Points multiplier - how much to multiply base points
    # Example: base_points=4, multiplier=2.5 → 4 × 2.5 = 10 points
    points_multiplier = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)

    # Optional description
    description = models.TextField(null=True, blank=True)

    class Meta:

        ordering = ['level_number']

    def __str__(self):
        """Returns difficulty name when printed"""
        return self.name

    def get_next_level(self):
        """
        Returns the next higher difficulty level, or None if already at max.

        """
        return DifficultyLevel.objects.filter(level_number=self.level_number + 1).first()

    def get_previous_level(self):
        """
        Returns the previous lower difficulty level, or None if already at min.


        """
        return DifficultyLevel.objects.filter(level_number=self.level_number - 1).first()


# =============================================================================
# TABLE 4: UserTopic (Junction Table)
# =============================================================================
# Purpose: Links users to their selected topics (many-to-many relationship)

class UserTopic(models.Model):
    """
    Links users to their selected topics.

    Example rows:
    | id | user_id | topic_id | selected_at         |
    | 1  | 1       | 1        | 2024-01-27 10:30:00 | (User 1 selected Science)
    | 2  | 1       | 2        | 2024-01-27 10:30:00 | (User 1 selected Math)
    | 3  | 2       | 1        | 2024-01-27 11:00:00 | (User 2 selected Science)
    """

    # ForeignKey creates a relationship to another table
    # on_delete=models.CASCADE means: if user is deleted, delete their topic selections too
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_topics')

    # related_name='user_topics' allows us to do: user.user_topics.all() to get all topics for a user
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='user_topics')

    # When the user selected this topic
    selected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # unique_together prevents duplicate entries
        # A user cannot select the same topic twice
        unique_together = ['user', 'topic']

    def __str__(self):
        return f"{self.user.username} - {self.topic.name}"


# =============================================================================
# TABLE 5: Question
# =============================================================================
# Purpose: Stores all quiz questions
#
# Why we need this:
# - Questions are the core of the quiz system
# - Each question belongs to a topic, difficulty level, and age group
# - Admin creates questions through the Question Bank
# =============================================================================

class Question(models.Model):
    """
    Stores quiz questions.

    Example row:
    | id | question_text                          | topic_id | difficulty_id | age_group | base_points |
    | 1  | What is the chemical symbol for water? | 1        | 1             | 7-9       | 4           |
    """

    # Same age group choices as User model
    AGE_GROUP_CHOICES = [
        ('7-9', '7-9 years'),
        ('10-12', '10-12 years'),
        ('13-15', '13-15 years'),
        ('16-18', '16-18 years'),
        ('19+', '19+ years'),
    ]

    # The actual question text
    # TextField is used for longer text (no character limit)
    question_text = models.TextField()

    # Which topic does this question belong to?
    # ForeignKey links this question to a Topic
    # related_name='questions' allows: topic.questions.all() to get all questions for a topic
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='questions')

    # What difficulty level is this question?
    difficulty = models.ForeignKey(DifficultyLevel, on_delete=models.CASCADE, related_name='questions')

    # Which age group is this question for?
    age_group = models.CharField(max_length=10, choices=AGE_GROUP_CHOICES)

    # Base points for answering correctly
    # This gets multiplied by difficulty multiplier
    # Example: base_points=4, difficulty multiplier=2.5 → 4 × 2.5 = 10 points
    base_points = models.IntegerField(default=4)

    # Which admin created this question?
    # null=True because question might exist without knowing who created it
    # SET_NULL means: if admin is deleted, keep the question but set created_by to NULL
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_questions'
    )

    # Is this question active? Admin can deactivate instead of deleting
    is_active = models.BooleanField(default=True)

    # When was this question created?
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Returns first 50 characters of question text"""
        return self.question_text[:50] + "..." if len(self.question_text) > 50 else self.question_text

    def get_options(self):
        """
        Returns all 4 options for this question.

        Usage: question.get_options() returns list of Option objects
        """
        return self.options.all()

    def get_correct_option(self):
        """
        Returns the correct option for this question.

        Usage: question.get_correct_option() returns the Option where is_correct=True
        """
        return self.options.filter(is_correct=True).first()

    def calculate_points(self):
        """
        Calculates total points for answering this question correctly.

        Formula: base_points × difficulty_multiplier

        Example:
        - base_points = 4
        - difficulty = Hard (multiplier = 2.5)
        - total = 4 × 2.5 = 10 points
        """
        return int(self.base_points * self.difficulty.points_multiplier)


# =============================================================================
# TABLE 6: Option
# =============================================================================
# Purpose: Stores the 4 answer options for each question
#
# Why we need this:
# - Each question has exactly 4 options (A, B, C, D)
# - One option is marked as correct (is_correct=True)
# - User selects one option when answering
# =============================================================================

class Option(models.Model):
    """
    Stores answer options for questions.

    Example rows (for question "What is 2+2?"):
    | id | question_id | option_text | option_label | is_correct |
    | 1  | 1           | 3           | A            | False      |
    | 2  | 1           | 4           | B            | True       |  ← Correct answer
    | 3  | 1           | 5           | C            | False      |
    | 4  | 1           | 6           | D            | False      |
    """

    OPTION_LABELS = [
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C'),
        ('D', 'D'),
    ]

    # Which question does this option belong to?
    # related_name='options' allows: question.options.all()
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')

    # The text of this option (the answer text)
    option_text = models.CharField(max_length=255)

    # Label: A, B, C, or D
    option_label = models.CharField(max_length=1, choices=OPTION_LABELS)

    # Is this the correct answer?
    # Only ONE option per question should have is_correct=True
    is_correct = models.BooleanField(default=False)

    class Meta:
        # Order options by label (A, B, C, D)
        ordering = ['option_label']

        # Prevent duplicate labels for the same question
        # (can't have two "A" options for one question)
        unique_together = ['question', 'option_label']

    def __str__(self):
        """Returns option label and text"""
        return f"{self.option_label}. {self.option_text}"


# =============================================================================
# TABLE 7: UserProgress
# =============================================================================
# Purpose: Tracks each user's overall progress per topic
#
# Why we need this:
# - Store user's current difficulty level for each topic
# - Track total questions answered, correct answers, points per topic
# - This is the "big picture" progress (not individual quiz attempts)
# =============================================================================

class UserProgress(models.Model):
    """
    Tracks user's overall progress for each topic.

    Example rows:
    | id | user_id | topic_id | current_difficulty_id | total_questions | total_correct | total_points |
    | 1  | 1       | 1        | 2 (Medium)            | 50              | 35            | 180          |
    | 2  | 1       | 2        | 1 (Easy)              | 20              | 12            | 48           |

    User 1 has progress in Science (topic 1) and Math (topic 2)
    """

    # Which user does this progress belong to?
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progress')

    # Which topic is this progress for?
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='user_progress')


    # Total questions answered in this topic (lifetime)
    total_questions = models.IntegerField(default=0)

    # Total questions answered correctly (lifetime)
    total_correct = models.IntegerField(default=0)

    # Total points earned in this topic (lifetime)
    total_points = models.IntegerField(default=0)

    # Best streak - most consecutive correct answers ever
    best_streak = models.IntegerField(default=0)

    # Current streak - current consecutive correct answers
    current_streak = models.IntegerField(default=0)

    # When was this progress last updated?
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # One user can only have ONE progress record per topic
        unique_together = ['user', 'topic']

        # Plural name for admin panel
        verbose_name_plural = 'User Progress'

    def __str__(self):
        return f"{self.user.username} - {self.topic.name}"

    def get_accuracy(self):
        """
        Calculates user's accuracy percentage for this topic.

        Formula: (total_correct / total_questions) × 100

        Returns 0 if no questions answered yet (to avoid division by zero)
        """
        if self.total_questions == 0:
            return 0
        return round((self.total_correct / self.total_questions) * 100, 2)

    def update_streak(self, is_correct):
        """
        Updates the streak based on whether answer was correct.

        If correct: increase current streak, update best if needed
        If wrong: reset current streak to 0

        Usage: user_progress.update_streak(True)  # correct answer
               user_progress.update_streak(False) # wrong answer
        """
        if is_correct:
            self.current_streak += 1
            if self.current_streak > self.best_streak:
                self.best_streak = self.current_streak
        else:
            self.current_streak = 0
        self.save()


# =============================================================================
# TABLE 8: Milestone
# =============================================================================
# Purpose: Tracks each set of 10 questions (milestone)
#
# Why we need this:
# - Every 10 questions = 1 milestone
# - At end of milestone, we check accuracy and suggest difficulty change
# - Stores the score, recommendation, and user's response
# =============================================================================

class Milestone(models.Model):
    """
    Tracks each 10-question milestone.

    Example row:
    | id | user_id | topic_id | difficulty_id | milestone_number | questions_answered | questions_correct | score_percentage | recommendation | user_response |
    | 1  | 1       | 1        | 1             | 1                | 10                 | 5                 | 50.00            | lower          | accepted      |

    User 1 completed milestone 1 in Science, got 50%, was recommended to lower difficulty, and accepted.
    """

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

    # Which user does this milestone belong to?
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='milestones')

    # Which topic is this milestone for?
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='milestones')

    # What difficulty level was this milestone at?
    difficulty = models.ForeignKey(DifficultyLevel, on_delete=models.CASCADE, related_name='milestones')

    # Which milestone number is this? (1st, 2nd, 3rd, etc.)
    milestone_number = models.IntegerField(default=1)

    # Target questions for this milestone (default: 10)
    target_questions = models.IntegerField(default=10)

    # How many questions answered so far in this milestone?
    questions_answered = models.IntegerField(default=0)

    # How many questions correct in this milestone?
    questions_correct = models.IntegerField(default=0)

    # Score percentage (calculated when milestone completes)
    # DecimalField for precise percentage (like 85.50%)
    score_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    # Total points earned in this milestone
    points_earned = models.IntegerField(default=0)

    # Status: in_progress or completed
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='in_progress')

    # System's recommendation based on score
    # null=True because we don't know recommendation until milestone completes
    recommendation = models.CharField(
        max_length=10,
        choices=RECOMMENDATION_CHOICES,
        null=True,
        blank=True
    )

    # User's response to the recommendation
    user_response = models.CharField(
        max_length=10,
        choices=RESPONSE_CHOICES,
        default='pending'
    )

    # When did this milestone start?
    started_at = models.DateTimeField(auto_now_add=True)

    # When did this milestone complete?
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Order by most recent first
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.username} - {self.topic.name} - Milestone {self.milestone_number}"

    def is_complete(self):
        """
        Checks if milestone is complete (10 questions answered).

        Returns True if questions_answered >= target_questions
        """
        return self.questions_answered >= self.target_questions

    def calculate_score(self):
        """
        Calculates score percentage.

        Formula: (questions_correct / target_questions) × 100
        """
        if self.target_questions == 0:
            return 0
        return round((self.questions_correct / self.target_questions) * 100, 2)

    def get_recommendation(self):
        """
        Determines recommendation based on score percentage.

        Rules (from SystemSettings - admin configurable):
        - Score < downgrade_threshold (60%)  → Recommend LOWER difficulty
        - Score >= upgrade_threshold (90%)   → Recommend HIGHER difficulty
        - Otherwise                          → STAY at current level

        Returns: 'lower', 'stay', or 'higher'
        """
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
        """
        Marks milestone as complete and sets recommendation.

        This method should be called when user answers the 10th question.

        Usage: milestone.complete_milestone()
        """
        from django.utils import timezone

        self.status = 'completed'
        self.score_percentage = self.calculate_score()
        self.recommendation = self.get_recommendation()
        self.completed_at = timezone.now()
        self.save()


# =============================================================================
# TABLE 9: QuestionAttempt
# =============================================================================
# Purpose: Records each individual question answer
#
# Why we need this:
# - Track every answer the user gives
# - Store response time (timer counts up from 0)
# - Store points earned for each question
# - Link to milestone to know which set of 10 questions this belongs to
# =============================================================================

class QuestionAttempt(models.Model):
    """
    Records each question attempt (answer).

    Example row:
    | id | user_id | milestone_id | question_id | selected_option_id | is_correct | time_taken | points_earned |
    | 1  | 1       | 1            | 5           | 12                 | True       | 15         | 6             |

    User 1, in milestone 1, answered question 5, selected option 12,
    was correct, took 15 seconds, earned 6 points.
    """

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
        """
        Override save method to automatically set is_correct and points_earned.

        This runs every time we save a QuestionAttempt.

        What is *args and **kwargs?
        - They allow the method to accept any extra arguments
        - We pass them to super().save() to keep default Django behavior
        """
        # Check if the selected option is correct
        self.is_correct = self.selected_option.is_correct

        # Calculate points if correct, 0 if wrong
        if self.is_correct:
            self.points_earned = self.question.calculate_points()
        else:
            self.points_earned = 0

        # Call the original save method to actually save to database
        super().save(*args, **kwargs)


# =============================================================================
# TABLE 10: UserAnsweredQuestion
# =============================================================================
# Purpose: Tracks which questions a user has already seen
#
# Why we need this:
# - A question should NEVER appear twice for the same user (lifetime)
# - When fetching new questions, we exclude ones in this table
# - This ensures users always get fresh questions
# =============================================================================

class UserAnsweredQuestion(models.Model):
    """
    Tracks questions a user has already answered (to prevent repeats).

    Example rows:
    | id | user_id | question_id | answered_at         |
    | 1  | 1       | 5           | 2024-01-27 10:30:00 |
    | 2  | 1       | 12          | 2024-01-27 10:31:00 |
    | 3  | 1       | 8           | 2024-01-27 10:32:00 |

    User 1 has answered questions 5, 12, and 8.
    These will NEVER appear again for this user.
    """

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


# =============================================================================
# TABLE 11: SystemSettings
# =============================================================================
# Purpose: Stores admin-configurable settings for the system
#
# Why we need this:
# - Admin can change milestone size (default: 10 questions)
# - Admin can change adaptive thresholds (upgrade: 90%, downgrade: 60%)
# - Settings are stored in database, not hardcoded in code
# - Easy to change without modifying code
# =============================================================================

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

    # The setting name (unique identifier)
    # Examples: 'milestone_size', 'upgrade_threshold', 'downgrade_threshold'
    setting_key = models.CharField(max_length=50, unique=True)

    # The setting value (stored as string, converted when needed)
    # Examples: '10', '90', '60'
    setting_value = models.CharField(max_length=100)

    # Human-readable description of what this setting does
    description = models.TextField(null=True, blank=True)

    # Which admin last updated this setting?
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_settings'
    )

    # When was this setting last updated?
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