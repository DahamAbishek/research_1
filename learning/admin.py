from django.contrib import admin
from .models import (
    User,
    Topic,
    DifficultyLevel,
    UserTopic,
    Question,
    Option,
    UserProgress,
    Milestone,
    QuestionAttempt,
    UserAnsweredQuestion,
    SystemSettings,
)


# =============================================================================
# USER ADMIN
# =============================================================================

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """
    Customizes how Users appear in the admin panel.
    """

    # Columns to display in the list view
    list_display = ['id', 'username', 'email', 'role', 'age_group', 'total_points', 'get_badge', 'created_at']

    # Add filters on the right side
    list_filter = ['role', 'age_group', 'current_difficulty']

    # Add search box
    search_fields = ['username', 'email', 'first_name', 'last_name']

    # Fields that are read-only (can't be edited)
    readonly_fields = ['created_at', 'updated_at']

    # Order by most recent first
    ordering = ['-created_at']


# =============================================================================
# TOPIC ADMIN
# =============================================================================

@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    """
    Customizes how Topics appear in the admin panel.
    """

    list_display = ['id', 'name', 'is_active', 'get_question_count']
    list_filter = ['is_active']
    search_fields = ['name', 'description']


# =============================================================================
# DIFFICULTY LEVEL ADMIN
# =============================================================================

@admin.register(DifficultyLevel)
class DifficultyLevelAdmin(admin.ModelAdmin):
    """
    Customizes how Difficulty Levels appear in the admin panel.
    """

    list_display = ['id', 'name', 'level_number', 'points_multiplier']
    ordering = ['level_number']


# =============================================================================
# USER TOPIC ADMIN
# =============================================================================

@admin.register(UserTopic)
class UserTopicAdmin(admin.ModelAdmin):
    """
    Customizes how User-Topic relationships appear in the admin panel.
    """

    list_display = ['id', 'user', 'topic', 'selected_at']
    list_filter = ['topic']
    search_fields = ['user__username', 'topic__name']


# =============================================================================
# QUESTION ADMIN (with inline options)
# =============================================================================

class OptionInline(admin.TabularInline):
    """
    Shows Options inline when editing a Question.
    This means you can add/edit options directly on the question page.
    """

    model = Option
    extra = 4  # Show 4 empty option forms (A, B, C, D)
    max_num = 4  # Maximum 4 options per question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """
    Customizes how Questions appear in the admin panel.
    """

    list_display = ['id', 'short_question', 'topic', 'difficulty', 'age_group', 'is_active', 'created_at']
    list_filter = ['topic', 'difficulty', 'age_group', 'is_active']
    search_fields = ['question_text']
    readonly_fields = ['created_at']
    ordering = ['-created_at']

    # Include the inline options
    inlines = [OptionInline]

    def short_question(self, obj):
        """Shows first 50 characters of question in list view"""
        return obj.question_text[:50] + "..." if len(obj.question_text) > 50 else obj.question_text

    short_question.short_description = 'Question'


# =============================================================================
# OPTION ADMIN
# =============================================================================

@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    """
    Customizes how Options appear in the admin panel.
    """

    list_display = ['id', 'question', 'option_label', 'option_text', 'is_correct']
    list_filter = ['is_correct', 'option_label']
    search_fields = ['option_text', 'question__question_text']


# =============================================================================
# USER PROGRESS ADMIN
# =============================================================================

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    """
    Customizes how User Progress appears in the admin panel.
    """

    list_display = ['id', 'user', 'topic', 'total_questions', 'total_correct', 'get_accuracy', 'total_points',
                    'current_streak', 'best_streak']
    list_filter = ['topic']
    search_fields = ['user__username']
    readonly_fields = ['updated_at']


# =============================================================================
# MILESTONE ADMIN
# =============================================================================

@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    """
    Customizes how Milestones appear in the admin panel.
    """

    list_display = ['id', 'user', 'topic', 'difficulty', 'milestone_number', 'questions_answered', 'questions_correct',
                    'score_percentage', 'status', 'recommendation', 'user_response']
    list_filter = ['status', 'recommendation', 'user_response', 'topic', 'difficulty']
    search_fields = ['user__username']
    readonly_fields = ['started_at', 'completed_at']
    ordering = ['-started_at']


# =============================================================================
# QUESTION ATTEMPT ADMIN
# =============================================================================

@admin.register(QuestionAttempt)
class QuestionAttemptAdmin(admin.ModelAdmin):
    """
    Customizes how Question Attempts appear in the admin panel.
    """

    list_display = ['id', 'user', 'milestone', 'question_number', 'is_correct', 'time_taken_seconds', 'points_earned',
                    'answered_at']
    list_filter = ['is_correct', 'milestone__topic']
    search_fields = ['user__username']
    readonly_fields = ['answered_at']
    ordering = ['-answered_at']


# =============================================================================
# USER ANSWERED QUESTION ADMIN
# =============================================================================

@admin.register(UserAnsweredQuestion)
class UserAnsweredQuestionAdmin(admin.ModelAdmin):
    """
    Customizes how User Answered Questions appear in the admin panel.
    """

    list_display = ['id', 'user', 'question', 'answered_at']
    list_filter = ['user']
    search_fields = ['user__username', 'question__question_text']
    readonly_fields = ['answered_at']
    ordering = ['-answered_at']


# =============================================================================
# SYSTEM SETTINGS ADMIN
# =============================================================================

@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    """
    Customizes how System Settings appear in the admin panel.
    """

    list_display = ['id', 'setting_key', 'setting_value', 'description', 'updated_by', 'updated_at']
    search_fields = ['setting_key', 'description']
    readonly_fields = ['updated_at']