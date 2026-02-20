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
    """First-time user setup: set difficulty, age, and topics."""
    user = get_user_from_token(request)
    if not user:
        return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = UserSetupSerializer(data=request.data)
    if serializer.is_valid():
        try:
            # Set difficulty
            difficulty = DifficultyLevel.objects.get(id=serializer.validated_data['difficulty_id'])
            user.current_difficulty = difficulty

            # Set age group
            user.age_group = serializer.validated_data['age_group']
            user.save()

            # Set topics
            UserTopic.objects.filter(user=user).delete()
            for topic_id in serializer.validated_data['topic_ids']:
                topic = Topic.objects.get(id=topic_id)
                UserTopic.objects.create(user=user, topic=topic)

            return Response({
                'message': 'Setup complete',
                'user': UserProfileSerializer(user).data
            })
        except DifficultyLevel.DoesNotExist:
            return Response({'error': 'Invalid difficulty level'}, status=status.HTTP_400_BAD_REQUEST)
        except Topic.DoesNotExist:
            return Response({'error': 'Invalid topic'}, status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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

        milestone = Milestone.objects.filter(
            user=user,
            topic=topic,
            status='in_progress'
        ).first()

        if not milestone:
            last_milestone = Milestone.objects.filter(user=user, topic=topic).order_by('-milestone_number').first()
            milestone_number = (last_milestone.milestone_number + 1) if last_milestone else 1

            milestone = Milestone.objects.create(
                user=user,
                topic=topic,
                difficulty=user.current_difficulty,
                milestone_number=milestone_number,
                target_questions=SystemSettings.get_milestone_size()
            )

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

    # DEBUG: Print what we received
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

        milestone_complete = milestone.questions_answered >= milestone.target_questions
        recommendation = None

        if milestone_complete:
            milestone.status = 'completed'
            milestone.completed_at = timezone.now()
            score = (milestone.questions_correct / milestone.target_questions) * 100
            milestone.score_percentage = score

            if score >= SystemSettings.get_upgrade_threshold():
                milestone.recommendation = 'higher'
            elif score < SystemSettings.get_downgrade_threshold():
                milestone.recommendation = 'lower'
            else:
                milestone.recommendation = 'stay'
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