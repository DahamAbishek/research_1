from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.db.models import Avg, Count
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
import random
import hashlib
import secrets
from datetime import timedelta
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate, TruncMonth
from django.db.models import Sum



@api_view(['GET'])
@permission_classes([AllowAny])
def get_progress_history(request):
    """Get user's progress history for chart"""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    # Get time filter from query params (default 30 days)
    days = int(request.query_params.get('days', 30))

    # Get ALL question attempts for this user ordered by ID
    attempts = QuestionAttempt.objects.filter(user=user).order_by('id')
    total_attempts = attempts.count()

    # Generate month labels based on selected time range
    months = get_month_labels(days)

    if total_attempts == 0:
        return Response({
            'progress_data': [],
            'max_value': 40,
            'months': months,
            'total_correct': 0,
            'total_wrong': 0,
            'days': days
        })

    # Build progress data with proper indexing
    progress_data = []
    cumulative_correct = 0
    cumulative_wrong = 0

    # We want ~10 data points spread across the months
    num_data_points = min(total_attempts, len(months))
    chunk_size = max(1, total_attempts // num_data_points)

    data_point_index = 0

    for i, attempt in enumerate(attempts):
        if attempt.is_correct:
            cumulative_correct += 1
        else:
            cumulative_wrong += 1

        # Add data point at each chunk boundary
        if (i + 1) % chunk_size == 0 or i == total_attempts - 1:
            # Calculate index position in the chart (spread across months)
            chart_index = min(data_point_index, len(months) - 1)

            progress_data.append({
                'index': chart_index,
                'correct': cumulative_correct,
                'wrong': cumulative_wrong,
                'cumulative': cumulative_correct,
                'has_data': True
            })

            data_point_index += 1

    # Get max value for Y-axis scaling
    max_value = max([p['cumulative'] for p in progress_data]) if progress_data else 10
    max_value = max(10, ((max_value // 10) + 1) * 10)

    print(f"DEBUG: Progress data: {progress_data}")
    print(f"DEBUG: Months: {months}")

    return Response({
        'progress_data': progress_data,
        'max_value': int(max_value),
        'months': months,
        'total_correct': cumulative_correct,
        'total_wrong': cumulative_wrong,
        'days': days
    })


def get_month_labels(days):
    """Generate month labels for the chart based on time range"""
    from datetime import datetime, timedelta as td

    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    now = datetime.now()
    months = []

    if days <= 30:
        # For 30 days, show current month only or last 2 months
        months = [month_names[(now.month - 2) % 12], month_names[(now.month - 1) % 12], month_names[now.month - 1]]
    elif days <= 90:
        # For 90 days, show last 3 months
        for i in range(3, 0, -1):
            months.append(month_names[(now.month - i) % 12])
        months.append(month_names[now.month - 1])
    elif days <= 180:
        # For 6 months
        for i in range(6, 0, -1):
            months.append(month_names[(now.month - i) % 12])
        months.append(month_names[now.month - 1])
    else:
        # For 9 months
        for i in range(9, 0, -1):
            months.append(month_names[(now.month - i) % 12])
        months.append(month_names[now.month - 1])

    # Remove duplicates while preserving order
    seen = set()
    unique_months = []
    for m in months:
        if m not in seen:
            seen.add(m)
            unique_months.append(m)

    return unique_months

from .models import (
    User, Topic, DifficultyLevel, UserTopic, Question, Option,
    UserProgress, Milestone, QuestionAttempt, UserAnsweredQuestion,
    SystemSettings
)
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer,
    UserSetupSerializer, TopicSerializer, DifficultyLevelSerializer,
    QuestionSerializer, QuestionAdminSerializer, QuestionCreateSerializer,
    UserProgressSerializer, MilestoneSerializer, QuizAnswerSerializer,
    QuizResultSerializer, DifficultyResponseSerializer, LeaderboardEntrySerializer,
    AdminDashboardSerializer, StudentListSerializer, SystemSettingsSerializer,
    OptionSerializer
)

# =============================================================================
# SIMPLE TOKEN STORAGE (In production, use proper token model)
# =============================================================================
# Store tokens in memory (for development only)
active_tokens = {}


def generate_token():
    """Generate a random token"""
    return secrets.token_hex(32)


def get_user_from_token(request):
    """Extract user from Authorization header"""
    auth_header = request.headers.get('Authorization', '')
    print(f"DEBUG: Auth header received: '{auth_header}'")  # Debug line
    print(f"DEBUG: Active tokens: {list(active_tokens.keys())}")  # Debug line

    if auth_header.startswith('Token '):
        token = auth_header[6:]  # Remove 'Token ' prefix
        print(f"DEBUG: Token extracted: '{token}'")  # Debug line
        user_id = active_tokens.get(token)
        print(f"DEBUG: User ID from token: {user_id}")  # Debug line
        if user_id:
            try:
                return User.objects.get(id=user_id)
            except User.DoesNotExist:
                pass
    return None

# =============================================================================
# AUTHENTICATION VIEWS
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Register a new student account."""
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        # Generate token
        token = generate_token()
        active_tokens[token] = user.id

        return Response({
            'message': 'Registration successful',
            'token': token,
            'user': UserProfileSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login with email and password."""
    serializer = UserLoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']

        try:
            user = User.objects.get(email=email)
            if user.check_password(password):
                # Generate token
                token = generate_token()
                active_tokens[token] = user.id

                # Check if user needs setup
                needs_setup = (
                        user.current_difficulty is None or
                        user.age_group is None or
                        not user.user_topics.exists()
                )

                return Response({
                    'message': 'Login successful',
                    'token': token,
                    'user': UserProfileSerializer(user).data,
                    'needs_setup': needs_setup
                })
            else:
                return Response({'error': 'Invalid password'}, status=status.HTTP_401_UNAUTHORIZED)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def logout(request):
    """Logout current user."""
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Token '):
        token = auth_header[6:]
        if token in active_tokens:
            del active_tokens[token]
    return Response({'message': 'Logout successful'})


@api_view(['GET'])
@permission_classes([AllowAny])
def get_current_user(request):
    """Get currently logged in user."""
    user = get_user_from_token(request)
    if user:
        needs_setup = (
                user.current_difficulty is None or
                user.age_group is None or
                not user.user_topics.exists()
        )
        return Response({
            'user': UserProfileSerializer(user).data,
            'needs_setup': needs_setup
        })
    return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)


# =============================================================================
# USER SETUP VIEWS
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def user_setup(request):
    """Initial user setup - set difficulty, age group, and topics"""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    difficulty_id = request.data.get('difficulty_id')
    age_group = request.data.get('age_group')
    topic_ids = request.data.get('topic_ids', [])

    # Validate
    if not difficulty_id:
        return Response({'error': 'Please select a difficulty level'}, status=status.HTTP_400_BAD_REQUEST)

    if not age_group:
        return Response({'error': 'Please select your age group'}, status=status.HTTP_400_BAD_REQUEST)

    if not topic_ids or len(topic_ids) == 0:
        return Response({'error': 'Please select at least one topic'}, status=status.HTTP_400_BAD_REQUEST)

    # Update user's difficulty
    try:
        difficulty = DifficultyLevel.objects.get(id=difficulty_id)
        user.current_difficulty = difficulty
    except DifficultyLevel.DoesNotExist:
        return Response({'error': 'Invalid difficulty level'}, status=status.HTTP_400_BAD_REQUEST)

    # Update user's age group
    user.age_group = age_group
    user.save()

    # Clear existing topics
    UserTopic.objects.filter(user=user).delete()
    UserProgress.objects.filter(user=user).delete()

    # Create UserTopic AND UserProgress for each selected topic
    for topic_id in topic_ids:
        try:
            topic = Topic.objects.get(id=topic_id)

            # Create UserTopic (used by start_quiz to find user's topics)
            UserTopic.objects.create(user=user, topic=topic)

            # Create UserProgress (used for tracking progress)
            UserProgress.objects.create(
                user=user,
                topic=topic,
                total_questions=0,
                total_correct=0
            )
        except Topic.DoesNotExist:
            continue

    # Return updated user data
    return Response({
        'message': 'Setup completed successfully',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'age_group': user.age_group,
            'current_difficulty': user.current_difficulty.id if user.current_difficulty else None,
            'current_difficulty_name': user.current_difficulty.name if user.current_difficulty else None,
            'total_points': user.total_points,
            'badge': user.get_badge(),
            'role': user.role,
        }
    })
# =============================================================================
# PROFILE VIEWS
# =============================================================================

@csrf_exempt
@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def user_profile(request):
    """Get or update user profile."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        return Response(UserProfileSerializer(user).data)

    elif request.method == 'PUT':
        serializer = UserProfileSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['PUT'])
@permission_classes([AllowAny])
def change_difficulty(request):
    """Change user's difficulty level."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        difficulty = DifficultyLevel.objects.get(id=request.data.get('difficulty_id'))
        user.current_difficulty = difficulty
        user.save()
        return Response({
            'message': 'Difficulty updated',
            'difficulty': DifficultyLevelSerializer(difficulty).data
        })
    except DifficultyLevel.DoesNotExist:
        return Response({'error': 'Invalid difficulty'}, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['PUT'])
@permission_classes([AllowAny])
def change_topics(request):
    """Change user's selected topics."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    topic_ids = request.data.get('topic_ids', [])
    if not topic_ids:
        return Response({'error': 'Select at least one topic'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        UserTopic.objects.filter(user=user).delete()
        for topic_id in topic_ids:
            topic = Topic.objects.get(id=topic_id)
            UserTopic.objects.create(user=user, topic=topic)

        user_topics = Topic.objects.filter(user_topics__user=user)
        return Response({
            'message': 'Topics updated',
            'topics': TopicSerializer(user_topics, many=True).data
        })
    except Topic.DoesNotExist:
        return Response({'error': 'Invalid topic'}, status=status.HTTP_400_BAD_REQUEST)


# =============================================================================
# DATA VIEWS (Topics, Difficulties)
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def get_topics(request):
    """Get all active topics."""
    topics = Topic.objects.filter(is_active=True)
    return Response(TopicSerializer(topics, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_difficulties(request):
    """Get all difficulty levels."""
    difficulties = DifficultyLevel.objects.all()
    return Response(DifficultyLevelSerializer(difficulties, many=True).data)


# =============================================================================
# QUIZ VIEWS
# =============================================================================

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def start_quiz(request):
    """Start a new quiz."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        if not user.current_difficulty or not user.age_group:
            return Response({'error': 'Please complete setup first'}, status=status.HTTP_400_BAD_REQUEST)

        topic_id = request.data.get('topic_id')
        if topic_id:
            topic = Topic.objects.get(id=topic_id)
        else:
            user_topics = Topic.objects.filter(user_topics__user=user, is_active=True)
            if not user_topics.exists():
                return Response({'error': 'No topics selected'}, status=status.HTTP_400_BAD_REQUEST)
            topic = random.choice(list(user_topics))

        # Check for existing in-progress milestone for this topic
        milestone = Milestone.objects.filter(
            user=user,
            topic=topic,
            status='in_progress'
        ).first()

        if milestone:
            # Use EXISTING milestone with its ORIGINAL target_questions
            print(f"DEBUG: Using existing milestone with target_questions={milestone.target_questions}")
        else:
            # Create NEW milestone with CURRENT admin setting
            current_milestone_size = SystemSettings.get_milestone_size()

            last_milestone = Milestone.objects.filter(user=user, topic=topic).order_by('-milestone_number').first()
            milestone_number = (last_milestone.milestone_number + 1) if last_milestone else 1

            milestone = Milestone.objects.create(
                user=user,
                topic=topic,
                difficulty=user.current_difficulty,
                milestone_number=milestone_number,
                target_questions=current_milestone_size
            )
            print(f"DEBUG: Created NEW milestone with target_questions={current_milestone_size}")

        question = get_next_question(user, topic)

        if not question:
            return Response({
                'message': 'No questions available for your criteria',
                'milestone': MilestoneSerializer(milestone).data,
                'question': None
            })

        return Response({
            'milestone': MilestoneSerializer(milestone).data,
            'question': QuestionSerializer(question).data
        })

    except Topic.DoesNotExist:
        return Response({'error': 'Topic not found'}, status=status.HTTP_404_NOT_FOUND)


def get_next_question(user, topic):
    """
    Helper function to get next question for user.
    Includes fallback logic if exact match not found.
    """
    # Get IDs of questions user has already answered
    answered_ids = UserAnsweredQuestion.objects.filter(user=user).values_list('question_id', flat=True)

    # Try exact match first (topic + difficulty + age_group)
    questions = Question.objects.filter(
        topic=topic,
        difficulty=user.current_difficulty,
        age_group=user.age_group,
        is_active=True
    ).exclude(id__in=answered_ids)

    if questions.exists():
        return random.choice(list(questions))

    # Fallback 1: Same topic and difficulty, any age group
    questions = Question.objects.filter(
        topic=topic,
        difficulty=user.current_difficulty,
        is_active=True
    ).exclude(id__in=answered_ids)

    if questions.exists():
        return random.choice(list(questions))

    # Fallback 2: Same topic, any difficulty and age (last resort)
    questions = Question.objects.filter(
        topic=topic,
        is_active=True
    ).exclude(id__in=answered_ids)

    if questions.exists():
        return random.choice(list(questions))

    return None


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def submit_answer(request):
    """Submit an answer for current question."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = QuizAnswerSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    print("=" * 50)
    print("DEBUG: Raw request data:", request.data)
    print("DEBUG: Validated data:", serializer.validated_data)
    print("DEBUG: time_taken_seconds:", serializer.validated_data.get('time_taken_seconds', 'NOT FOUND'))
    print("=" * 50)

    try:
        question = Question.objects.get(id=serializer.validated_data['question_id'])
        selected_option = Option.objects.get(id=serializer.validated_data['option_id'])
        time_taken = serializer.validated_data['time_taken_seconds']

        milestone = Milestone.objects.filter(
            user=user,
            topic=question.topic,
            status='in_progress'
        ).first()

        if not milestone:
            return Response({'error': 'No active milestone'}, status=status.HTTP_400_BAD_REQUEST)

        # Calculate points
        points_earned = 0
        if selected_option.is_correct:
            points_earned = int(question.base_points * question.difficulty.points_multiplier)

        attempt = QuestionAttempt.objects.create(
            user=user,
            milestone=milestone,
            question=question,
            selected_option=selected_option,
            is_correct=selected_option.is_correct,
            time_taken_seconds=time_taken,
            question_number=milestone.questions_answered + 1,
            points_earned=points_earned
        )

        UserAnsweredQuestion.objects.get_or_create(user=user, question=question)

        milestone.questions_answered += 1
        milestone.questions_correct += 1 if attempt.is_correct else 0
        milestone.points_earned += points_earned
        milestone.save()

        progress, created = UserProgress.objects.get_or_create(
            user=user,
            topic=question.topic
        )
        progress.total_questions += 1
        progress.total_correct += 1 if attempt.is_correct else 0
        progress.total_points += points_earned
        progress.save()

        user.total_points += points_earned
        user.total_time_spent += time_taken  # ADD THIS LINE
        user.save()
        # Update learning streak
        from learning.models import LearningStreak
        streak, created = LearningStreak.objects.get_or_create(user=user)
        streak.update_streak()

        milestone_complete = milestone.questions_answered >= milestone.target_questions
        recommendation = None

        if milestone_complete:
            milestone.status = 'completed'
            milestone.completed_at = timezone.now()
            score = (milestone.questions_correct / milestone.target_questions) * 100
            milestone.score_percentage = score

            # Get thresholds
            upgrade_threshold = SystemSettings.get_upgrade_threshold()
            downgrade_threshold = SystemSettings.get_downgrade_threshold()

            # Debug prints
            print(f"DEBUG: Score = {score}%")
            print(f"DEBUG: Upgrade threshold = {upgrade_threshold}%")
            print(f"DEBUG: Downgrade threshold = {downgrade_threshold}%")

            # Determine recommendation
            if score >= upgrade_threshold:
                milestone.recommendation = 'higher'
                print(f"DEBUG: Recommending HIGHER (score {score} >= {upgrade_threshold})")
            elif score < downgrade_threshold:
                milestone.recommendation = 'lower'
                print(f"DEBUG: Recommending LOWER (score {score} < {downgrade_threshold})")
            else:
                milestone.recommendation = 'stay'
                print(f"DEBUG: Recommending STAY (score {score} between {downgrade_threshold} and {upgrade_threshold})")

            milestone.save()
            recommendation = milestone.recommendation
            milestone.save()
            recommendation = milestone.recommendation

        correct_option = question.options.filter(is_correct=True).first()

        return Response({
            'is_correct': attempt.is_correct,
            'points_earned': points_earned,
            'correct_option_id': correct_option.id if correct_option else None,
            'correct_option_text': correct_option.option_text if correct_option else '',
            'milestone_complete': milestone_complete,
            'milestone_score': float(milestone.score_percentage) if milestone_complete else None,
            'recommendation': recommendation,
            'milestone': MilestoneSerializer(milestone).data
        })

    except Question.DoesNotExist:
        return Response({'error': 'Question not found'}, status=status.HTTP_404_NOT_FOUND)
    except Option.DoesNotExist:
        return Response({'error': 'Option not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_next_question_view(request):
    """Get next question for current quiz."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        topic_id = request.query_params.get('topic_id')

        if topic_id:
            topic = Topic.objects.get(id=topic_id)
        else:
            milestone = Milestone.objects.filter(user=user, status='in_progress').first()
            if milestone:
                topic = milestone.topic
            else:
                return Response({'error': 'No active quiz'}, status=status.HTTP_400_BAD_REQUEST)

        question = get_next_question(user, topic)

        if question:
            return Response({'question': QuestionSerializer(question).data})
        else:
            return Response({'message': 'No more questions available', 'question': None})

    except Topic.DoesNotExist:
        return Response({'error': 'Topic not found'}, status=status.HTTP_404_NOT_FOUND)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def respond_to_recommendation(request):
    """Respond to difficulty change recommendation."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = DifficultyResponseSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    try:
        milestone = Milestone.objects.get(
            id=serializer.validated_data['milestone_id'],
            user=user
        )

        accepted = serializer.validated_data['accepted']
        milestone.user_response = 'accepted' if accepted else 'declined'
        milestone.save()

        if accepted and milestone.recommendation:
            current_level = user.current_difficulty.level_number

            if milestone.recommendation == 'higher':
                new_difficulty = DifficultyLevel.objects.filter(level_number=current_level + 1).first()
            elif milestone.recommendation == 'lower':
                new_difficulty = DifficultyLevel.objects.filter(level_number=current_level - 1).first()
            else:
                new_difficulty = None

            if new_difficulty:
                user.current_difficulty = new_difficulty
                user.save()

                return Response({
                    'message': f'Difficulty changed to {new_difficulty.name}',
                    'new_difficulty': DifficultyLevelSerializer(new_difficulty).data
                })

        return Response({
            'message': 'Response recorded',
            'difficulty_changed': False
        })

    except Milestone.DoesNotExist:
        return Response({'error': 'Milestone not found'}, status=status.HTTP_404_NOT_FOUND)


# =============================================================================
# PROGRESS & LEADERBOARD VIEWS
# =============================================================================

@api_view(['GET'])
@permission_classes([AllowAny])
def get_user_progress(request):
    """Get user's progress across all topics."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    progress = UserProgress.objects.filter(user=user)
    milestones = Milestone.objects.filter(user=user).order_by('-started_at')[:10]

    return Response({
        'user': UserProfileSerializer(user).data,
        'progress': UserProgressSerializer(progress, many=True).data,
        'recent_milestones': MilestoneSerializer(milestones, many=True).data
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def get_leaderboard(request):
    """Get leaderboard."""
    user = get_user_from_token(request)

    top_users = User.objects.filter(role='student').order_by('-total_points')[:10]

    leaderboard = []
    for i, u in enumerate(top_users, 1):
        u.rank = i
        leaderboard.append(u)

    response_data = {
        'leaderboard': LeaderboardEntrySerializer(leaderboard, many=True).data
    }

    if user:
        rank = User.objects.filter(
            role='student',
            total_points__gt=user.total_points
        ).count() + 1
        user.rank = rank
        response_data['current_user'] = LeaderboardEntrySerializer(user).data

    return Response(response_data)


# =============================================================================
# ADMIN VIEWS
# =============================================================================

def is_admin(request):
    """Helper to check if current user is admin"""
    user = get_user_from_token(request)
    return user and user.role == 'admin'


@api_view(['GET'])
@permission_classes([AllowAny])
def admin_dashboard(request):
    """Get admin dashboard statistics."""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    total_users = User.objects.filter(role='student').count()
    total_questions = Question.objects.filter(is_active=True).count()

    progress_data = UserProgress.objects.all()
    if progress_data.exists():
        total_correct = sum(p.total_correct for p in progress_data)
        total_questions_answered = sum(p.total_questions for p in progress_data)
        average_accuracy = (total_correct / total_questions_answered * 100) if total_questions_answered > 0 else 0
    else:
        average_accuracy = 0

    popular_topic = Topic.objects.annotate(
        user_count=Count('user_topics')
    ).order_by('-user_count').first()

    return Response({
        'total_users': total_users,
        'total_students': total_users,
        'total_questions': total_questions,
        'average_accuracy': round(average_accuracy, 2),
        'most_popular_topic': popular_topic.name if popular_topic else 'N/A'
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def admin_students(request):
    """Get list of all students."""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    students = User.objects.filter(role='student').order_by('-created_at')
    return Response(StudentListSerializer(students, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def admin_student_detail(request, student_id):
    """Get detailed progress for a specific student."""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = User.objects.get(id=student_id, role='student')
        progress = UserProgress.objects.filter(user=student)
        milestones = Milestone.objects.filter(user=student).order_by('-started_at')[:20]

        return Response({
            'student': StudentListSerializer(student).data,
            'progress': UserProgressSerializer(progress, many=True).data,
            'milestones': MilestoneSerializer(milestones, many=True).data
        })
    except User.DoesNotExist:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)


@csrf_exempt
@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def admin_questions(request):
    """List all questions or create new question."""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        questions = Question.objects.all().order_by('-created_at')

        topic_id = request.query_params.get('topic')
        difficulty_id = request.query_params.get('difficulty')
        age_group = request.query_params.get('age_group')

        if topic_id:
            questions = questions.filter(topic_id=topic_id)
        if difficulty_id:
            questions = questions.filter(difficulty_id=difficulty_id)
        if age_group:
            questions = questions.filter(age_group=age_group)

        return Response(QuestionAdminSerializer(questions, many=True).data)

    elif request.method == 'POST':
        serializer = QuestionCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = get_user_from_token(request)
            question = serializer.save()
            question.created_by = user
            question.save()
            return Response(QuestionAdminSerializer(question).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['DELETE'])
@permission_classes([AllowAny])
def admin_question_delete(request, question_id):
    """Delete a question."""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    try:
        question = Question.objects.get(id=question_id)
        question.delete()
        return Response({'message': 'Question deleted'}, status=status.HTTP_204_NO_CONTENT)
    except Question.DoesNotExist:
        return Response({'error': 'Question not found'}, status=status.HTTP_404_NOT_FOUND)


@csrf_exempt
@api_view(['GET', 'PUT'])
@permission_classes([AllowAny])
def admin_settings(request):
    """Get or update system settings."""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'GET':
        settings = SystemSettings.objects.all()
        return Response(SystemSettingsSerializer(settings, many=True).data)

    elif request.method == 'PUT':
        user = get_user_from_token(request)

        for key, value in request.data.items():
            SystemSettings.set_setting(key, value, updated_by=user)
            # NOTE: Do NOT update in-progress milestones here!
            # New setting only applies to NEW milestones

        settings = SystemSettings.objects.all()
        return Response({
            'message': 'Settings updated',
            'settings': SystemSettingsSerializer(settings, many=True).data
        })

@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def accept_recommendation(request):
    """Accept difficulty change recommendation after milestone."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    action = request.data.get('action')  # 'lower' or 'higher'

    if action not in ['lower', 'higher']:
        return Response({'error': 'Invalid action. Must be "lower" or "higher"'}, status=status.HTTP_400_BAD_REQUEST)

    # Get current difficulty
    current_difficulty = user.current_difficulty
    if not current_difficulty:
        return Response({'error': 'No current difficulty set'}, status=status.HTTP_400_BAD_REQUEST)

    # Get all difficulties ordered by level_number
    difficulties = list(DifficultyLevel.objects.order_by('level_number'))
    current_index = None

    for i, diff in enumerate(difficulties):
        if diff.id == current_difficulty.id:
            current_index = i
            break

    if current_index is None:
        return Response({'error': 'Current difficulty not found'}, status=status.HTTP_400_BAD_REQUEST)

    # Calculate new difficulty
    if action == 'lower' and current_index > 0:
        new_difficulty = difficulties[current_index - 1]
    elif action == 'higher' and current_index < len(difficulties) - 1:
        new_difficulty = difficulties[current_index + 1]
    else:
        # Can't go lower/higher
        return Response({
            'message': f'Already at {"lowest" if action == "lower" else "highest"} difficulty',
            'difficulty_changed': False,
            'current_difficulty': {
                'id': current_difficulty.id,
                'name': current_difficulty.name
            }
        })

    # Update user's difficulty
    user.current_difficulty = new_difficulty
    user.save()

    return Response({
        'message': f'Difficulty changed to {new_difficulty.name}',
        'difficulty_changed': True,
        'new_difficulty': {
            'id': new_difficulty.id,
            'name': new_difficulty.name
        },
        'previous_difficulty': {
            'id': current_difficulty.id,
            'name': current_difficulty.name
        }
    })


@csrf_exempt
@api_view(['PUT'])
@permission_classes([AllowAny])
def change_password(request):
    """Change user's password."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    current_password = request.data.get('current_password')
    new_password = request.data.get('new_password')

    if not current_password or not new_password:
        return Response({'error': 'Both current and new password are required'}, status=status.HTTP_400_BAD_REQUEST)

    # Verify current password
    if not user.check_password(current_password):
        return Response({'error': 'Current password is incorrect'}, status=status.HTTP_400_BAD_REQUEST)

    # Validate new password
    if len(new_password) < 6:
        return Response({'error': 'New password must be at least 6 characters'}, status=status.HTTP_400_BAD_REQUEST)

    # Set new password
    user.set_password(new_password)
    user.save()

    return Response({'message': 'Password changed successfully'})


@api_view(['GET'])
@permission_classes([AllowAny])
def admin_user_detail(request, user_id):
    """Get detailed user progress with time comparison for admin"""
    if not is_admin(request):
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    try:
        student = User.objects.get(id=user_id, role='student')
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    now = timezone.now()

    # Current month dates
    current_month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Previous month dates
    if now.month == 1:
        prev_month_start = now.replace(year=now.year - 1, month=12, day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        prev_month_start = now.replace(month=now.month - 1, day=1, hour=0, minute=0, second=0, microsecond=0)
    prev_month_end = current_month_start - timedelta(seconds=1)

    # Get attempts for current month
    current_month_attempts = QuestionAttempt.objects.filter(
        user=student,
        answered_at__gte=current_month_start,
        answered_at__lte=now
    )

    # Get attempts for previous month
    prev_month_attempts = QuestionAttempt.objects.filter(
        user=student,
        answered_at__gte=prev_month_start,
        answered_at__lte=prev_month_end
    )

    # Calculate current month stats
    current_total = current_month_attempts.count()
    current_correct = current_month_attempts.filter(is_correct=True).count()
    current_accuracy = (current_correct / current_total * 100) if current_total > 0 else 0
    current_time_spent = current_month_attempts.aggregate(
        total=Sum('time_taken_seconds')
    )['total'] or 0

    # Calculate previous month stats
    prev_total = prev_month_attempts.count()
    prev_correct = prev_month_attempts.filter(is_correct=True).count()
    prev_accuracy = (prev_correct / prev_total * 100) if prev_total > 0 else 0
    prev_time_spent = prev_month_attempts.aggregate(
        total=Sum('time_taken_seconds')
    )['total'] or 0

    # Calculate improvement/decline
    accuracy_change = current_accuracy - prev_accuracy
    if accuracy_change > 5:
        accuracy_trend = 'improved'
    elif accuracy_change < -5:
        accuracy_trend = 'declined'
    else:
        accuracy_trend = 'stable'

    # Get weekly breakdown for current month
    weekly_data = []
    week_start = current_month_start
    week_num = 1
    while week_start < now:
        week_end = min(week_start + timedelta(days=7), now)
        week_attempts = current_month_attempts.filter(
            answered_at__gte=week_start,
            answered_at__lt=week_end
        )
        week_total = week_attempts.count()
        week_correct = week_attempts.filter(is_correct=True).count()
        week_accuracy = (week_correct / week_total * 100) if week_total > 0 else 0

        weekly_data.append({
            'week': f'Week {week_num}',
            'week_start': week_start.strftime('%b %d'),
            'week_end': week_end.strftime('%b %d'),
            'total_questions': week_total,
            'correct_answers': week_correct,
            'accuracy': round(week_accuracy, 2)
        })
        week_start = week_end
        week_num += 1

    # Get topic-wise performance
    topic_performance = []
    topics = Topic.objects.all()
    for topic in topics:
        topic_attempts = QuestionAttempt.objects.filter(user=student, question__topic=topic)
        topic_total = topic_attempts.count()
        topic_correct = topic_attempts.filter(is_correct=True).count()
        topic_accuracy = (topic_correct / topic_total * 100) if topic_total > 0 else 0

        topic_performance.append({
            'topic_id': topic.id,
            'topic_name': topic.name,
            'total_questions': topic_total,
            'correct_answers': topic_correct,
            'accuracy': round(topic_accuracy, 2)
        })

    # Get difficulty-wise performance
    difficulty_performance = []
    difficulties = DifficultyLevel.objects.all()
    for diff in difficulties:
        diff_attempts = QuestionAttempt.objects.filter(user=student, question__difficulty=diff)
        diff_total = diff_attempts.count()
        diff_correct = diff_attempts.filter(is_correct=True).count()
        diff_accuracy = (diff_correct / diff_total * 100) if diff_total > 0 else 0

        difficulty_performance.append({
            'difficulty_id': diff.id,
            'difficulty_name': diff.name,
            'total_questions': diff_total,
            'correct_answers': diff_correct,
            'accuracy': round(diff_accuracy, 2)
        })

    # Get milestone history
    milestones = Milestone.objects.filter(user=student, status='completed').order_by('-completed_at')[:10]
    milestone_history = []
    for m in milestones:
        milestone_history.append({
            'id': m.id,
            'topic': m.topic.name,
            'difficulty': m.difficulty.name,
            'score': float(m.score_percentage) if m.score_percentage else 0,
            'recommendation': m.recommendation,
            'completed_at': m.completed_at.strftime('%Y-%m-%d %H:%M') if m.completed_at else None
        })

    # Format time helper
    def format_time(seconds):
        if seconds is None:
            seconds = 0
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"

    return Response({
        'user': {
            'id': student.id,
            'username': student.username,
            'email': student.email,
            'first_name': student.first_name,
            'last_name': student.last_name,
            'age_group': student.age_group,
            'total_points': student.total_points,
            'badge': student.get_badge(),
            'current_difficulty': student.current_difficulty.name if student.current_difficulty else None,
            'total_time_spent': student.total_time_spent,
            'total_time_formatted': format_time(student.total_time_spent),
            'joined_date': student.created_at.strftime('%Y-%m-%d') if student.created_at else None
        },
        'current_month': {
            'month_name': now.strftime('%B %Y'),
            'total_questions': current_total,
            'correct_answers': current_correct,
            'accuracy': round(current_accuracy, 2),
            'time_spent_seconds': current_time_spent,
            'time_spent_formatted': format_time(current_time_spent)
        },
        'previous_month': {
            'month_name': prev_month_start.strftime('%B %Y'),
            'total_questions': prev_total,
            'correct_answers': prev_correct,
            'accuracy': round(prev_accuracy, 2),
            'time_spent_seconds': prev_time_spent,
            'time_spent_formatted': format_time(prev_time_spent)
        },
        'comparison': {
            'accuracy_change': round(accuracy_change, 2),
            'accuracy_trend': accuracy_trend,
            'questions_change': current_total - prev_total,
            'time_change': current_time_spent - prev_time_spent
        },
        'weekly_breakdown': weekly_data,
        'topic_performance': topic_performance,
        'difficulty_performance': difficulty_performance,
        'milestone_history': milestone_history
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def get_user_streak(request):
    """Get user's learning streak"""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    from learning.models import LearningStreak
    streak, created = LearningStreak.objects.get_or_create(user=user)

    # Check if streak is broken (last activity was more than 1 day ago)
    today = timezone.now().date()
    if streak.last_activity_date and streak.last_activity_date < today - timedelta(days=1):
        # Streak is broken but not yet reset (user hasn't answered today)
        streak.current_streak = 0
        streak.save()

    return Response({
        'current_streak': streak.current_streak,
        'longest_streak': streak.longest_streak,
        'last_activity_date': streak.last_activity_date.strftime('%Y-%m-%d') if streak.last_activity_date else None,
        'is_active_today': streak.last_activity_date == today if streak.last_activity_date else False
    })


@api_view(['GET', 'POST', 'PUT'])
@permission_classes([AllowAny])
def study_goals(request):
    """Get, create, or update user's study goals"""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    from learning.models import StudyGoal

    if request.method == 'GET':
        # Get user's active goals with progress
        goals = StudyGoal.objects.filter(user=user, is_active=True)

        goals_data = []
        for goal in goals:
            progress = goal.get_progress()
            goals_data.append({
                'id': goal.id,
                'goal_type': goal.goal_type,
                'target_questions': goal.target_questions,
                'target_minutes': goal.target_minutes,
                'target_accuracy': goal.target_accuracy,
                'progress': progress
            })

        return Response({'goals': goals_data})

    elif request.method == 'POST':
        # Create new goal
        goal_type = request.data.get('goal_type', 'daily')
        target_questions = request.data.get('target_questions', 10)
        target_minutes = request.data.get('target_minutes', 30)
        target_accuracy = request.data.get('target_accuracy', 70)

        # Deactivate existing goals of same type
        StudyGoal.objects.filter(user=user, goal_type=goal_type, is_active=True).update(is_active=False)

        # Create new goal
        goal = StudyGoal.objects.create(
            user=user,
            goal_type=goal_type,
            target_questions=target_questions,
            target_minutes=target_minutes,
            target_accuracy=target_accuracy
        )

        progress = goal.get_progress()

        return Response({
            'message': 'Goal created successfully',
            'goal': {
                'id': goal.id,
                'goal_type': goal.goal_type,
                'target_questions': goal.target_questions,
                'target_minutes': goal.target_minutes,
                'target_accuracy': goal.target_accuracy,
                'progress': progress
            }
        }, status=status.HTTP_201_CREATED)

    elif request.method == 'PUT':
        # Update existing goal
        goal_id = request.data.get('goal_id')

        try:
            goal = StudyGoal.objects.get(id=goal_id, user=user)
        except StudyGoal.DoesNotExist:
            return Response({'error': 'Goal not found'}, status=status.HTTP_404_NOT_FOUND)

        goal.target_questions = request.data.get('target_questions', goal.target_questions)
        goal.target_minutes = request.data.get('target_minutes', goal.target_minutes)
        goal.target_accuracy = request.data.get('target_accuracy', goal.target_accuracy)
        goal.save()

        progress = goal.get_progress()

        return Response({
            'message': 'Goal updated successfully',
            'goal': {
                'id': goal.id,
                'goal_type': goal.goal_type,
                'target_questions': goal.target_questions,
                'target_minutes': goal.target_minutes,
                'target_accuracy': goal.target_accuracy,
                'progress': progress
            }
        })


@api_view(['DELETE'])
@permission_classes([AllowAny])
def delete_study_goal(request, goal_id):
    """Delete a study goal"""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    from learning.models import StudyGoal

    try:
        goal = StudyGoal.objects.get(id=goal_id, user=user)
        goal.delete()
        return Response({'message': 'Goal deleted successfully'})
    except StudyGoal.DoesNotExist:
        return Response({'error': 'Goal not found'}, status=status.HTTP_404_NOT_FOUND)
