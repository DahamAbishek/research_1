from rest_framework import serializers
from .models import (
    User, Topic, DifficultyLevel, UserTopic, Question, Option,
    UserProgress, Milestone, QuestionAttempt, UserAnsweredQuestion,
    SystemSettings
)


# =============================================================================
# USER SERIALIZERS
# =============================================================================

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'confirm_password',
                  'first_name', 'last_name']

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match"})
        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = User(
            username=validated_data['username'],
            email=validated_data['email'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            role='student'
        )
        user.set_password(validated_data['password'])
        user.save()
        return user


class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class UserProfileSerializer(serializers.ModelSerializer):
    badge = serializers.SerializerMethodField()
    current_difficulty_name = serializers.SerializerMethodField()
    total_time_spent_formatted = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'age_group', 'role', 'total_points', 'badge',
                  'current_difficulty', 'current_difficulty_name',
                  'profile_picture', 'created_at',
                  'total_time_spent', 'total_time_spent_formatted']
        read_only_fields = ['id', 'username', 'email', 'role', 'total_points',
                           'badge', 'created_at', 'total_time_spent',
                           'total_time_spent_formatted']

    def get_badge(self, obj):
        return obj.get_badge()

    def get_current_difficulty_name(self, obj):
        if obj.current_difficulty:
            return obj.current_difficulty.name
        return None

    def get_total_time_spent_formatted(self, obj):
        """Format seconds into hours, minutes, seconds"""
        total_seconds = obj.total_time_spent or 0
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60

        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"

class UserSetupSerializer(serializers.Serializer):
    difficulty_id = serializers.IntegerField()
    age_group = serializers.ChoiceField(choices=User.AGE_GROUP_CHOICES)
    topic_ids = serializers.ListField(child=serializers.IntegerField(), min_length=1)


# =============================================================================
# TOPIC SERIALIZERS
# =============================================================================

class TopicSerializer(serializers.ModelSerializer):
    question_count = serializers.SerializerMethodField()

    class Meta:
        model = Topic
        fields = ['id', 'name', 'description', 'icon', 'is_active', 'question_count']

    def get_question_count(self, obj):
        return obj.get_question_count()


# =============================================================================
# DIFFICULTY LEVEL SERIALIZERS
# =============================================================================

class DifficultyLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = DifficultyLevel
        fields = ['id', 'name', 'level_number', 'points_multiplier', 'description']


# =============================================================================
# QUESTION & OPTION SERIALIZERS
# =============================================================================

class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id', 'option_label', 'option_text', 'is_correct']


class OptionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id', 'option_label', 'option_text']


class QuestionSerializer(serializers.ModelSerializer):
    options = OptionCreateSerializer(many=True, read_only=True)
    topic_name = serializers.SerializerMethodField()
    difficulty_name = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ['id', 'question_text', 'topic', 'topic_name', 'difficulty',
                  'difficulty_name', 'age_group', 'base_points', 'options']

    def get_topic_name(self, obj):
        return obj.topic.name

    def get_difficulty_name(self, obj):
        return obj.difficulty.name


class QuestionAdminSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, read_only=True)
    topic_name = serializers.SerializerMethodField()
    difficulty_name = serializers.SerializerMethodField()

    class Meta:
        model = Question
        fields = ['id', 'question_text', 'topic', 'topic_name', 'difficulty',
                  'difficulty_name', 'age_group', 'base_points', 'is_active',
                  'created_at', 'options']

    def get_topic_name(self, obj):
        return obj.topic.name

    def get_difficulty_name(self, obj):
        return obj.difficulty.name


class QuestionCreateSerializer(serializers.ModelSerializer):
    options = serializers.ListField(child=serializers.DictField(), write_only=True)

    class Meta:
        model = Question
        fields = ['question_text', 'topic', 'difficulty', 'age_group', 'options']

    def create(self, validated_data):
        options_data = validated_data.pop('options')
        question = Question.objects.create(**validated_data)

        for option_data in options_data:
            Option.objects.create(
                question=question,
                option_label=option_data['option_label'],
                option_text=option_data['option_text'],
                is_correct=option_data.get('is_correct', False)
            )

        return question


# =============================================================================
# PROGRESS SERIALIZERS
# =============================================================================

class UserProgressSerializer(serializers.ModelSerializer):
    topic_name = serializers.SerializerMethodField()
    accuracy = serializers.SerializerMethodField()

    class Meta:
        model = UserProgress
        fields = ['id', 'topic', 'topic_name', 'total_questions', 'total_correct',
                  'accuracy', 'total_points', 'best_streak', 'current_streak', 'updated_at']

    def get_topic_name(self, obj):
        return obj.topic.name

    def get_accuracy(self, obj):
        return obj.get_accuracy()


class MilestoneSerializer(serializers.ModelSerializer):
    topic_name = serializers.SerializerMethodField()
    difficulty_name = serializers.SerializerMethodField()

    class Meta:
        model = Milestone
        fields = ['id', 'topic', 'topic_name', 'difficulty', 'difficulty_name',
                  'milestone_number', 'target_questions', 'questions_answered',
                  'questions_correct', 'score_percentage', 'points_earned',
                  'status', 'recommendation', 'user_response', 'started_at', 'completed_at']

    def get_topic_name(self, obj):
        return obj.topic.name

    def get_difficulty_name(self, obj):
        return obj.difficulty.name


# =============================================================================
# QUIZ SERIALIZERS
# =============================================================================

class QuizAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    option_id = serializers.IntegerField()
    time_taken_seconds = serializers.IntegerField(min_value=0)


class QuizResultSerializer(serializers.Serializer):
    is_correct = serializers.BooleanField()
    points_earned = serializers.IntegerField()
    correct_option_id = serializers.IntegerField()
    correct_option_text = serializers.CharField()
    milestone_complete = serializers.BooleanField()
    milestone_score = serializers.FloatField(allow_null=True)
    recommendation = serializers.CharField(allow_null=True)


class DifficultyResponseSerializer(serializers.Serializer):
    milestone_id = serializers.IntegerField()
    accepted = serializers.BooleanField()


# =============================================================================
# LEADERBOARD SERIALIZERS
# =============================================================================

class LeaderboardEntrySerializer(serializers.ModelSerializer):
    badge = serializers.SerializerMethodField()
    rank = serializers.IntegerField(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'total_points', 'badge', 'rank']

    def get_badge(self, obj):
        return obj.get_badge()


# =============================================================================
# ADMIN SERIALIZERS
# =============================================================================

class AdminDashboardSerializer(serializers.Serializer):
    total_users = serializers.IntegerField()
    total_students = serializers.IntegerField()
    total_questions = serializers.IntegerField()
    average_accuracy = serializers.FloatField()
    most_popular_topic = serializers.CharField()
    recent_activity = serializers.ListField()


class StudentListSerializer(serializers.ModelSerializer):
    badge = serializers.SerializerMethodField()
    current_difficulty_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'age_group', 'total_points', 'badge', 'current_difficulty_name', 'created_at']

    def get_badge(self, obj):
        return obj.get_badge()

    def get_current_difficulty_name(self, obj):
        if obj.current_difficulty:
            return obj.current_difficulty.name
        return "Not Set"


class SystemSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSettings
        fields = ['id', 'setting_key', 'setting_value', 'description', 'updated_at']
        read_only_fields = ['id', 'updated_at']