from django.urls import path
from . import views

urlpatterns = [
    # ==========================================================================
    # AUTHENTICATION ENDPOINTS
    # ==========================================================================
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login, name='login'),
    path('auth/logout/', views.logout, name='logout'),
    path('auth/me/', views.get_current_user, name='current_user'),
    path('admin/users/<int:user_id>/detail/', views.admin_user_detail, name='admin_user_detail'),
    path('user/streak/', views.get_user_streak, name='user_streak'),
    path('user/goals/', views.study_goals, name='study_goals'),
    path('user/goals/<int:goal_id>/', views.delete_study_goal, name='delete_study_goal'),
    path('user/setup', views.user_setup, name='user_setup'),
    # ==========================================================================
    # USER SETUP & PROFILE ENDPOINTS
    # ==========================================================================
    path('user/setup/', views.user_setup, name='user_setup'),
    path('user/profile/', views.user_profile, name='user_profile'),
    path('user/difficulty/', views.change_difficulty, name='change_difficulty'),
    path('user/topics/', views.change_topics, name='change_topics'),
    path('user/progress/', views.get_user_progress, name='user_progress'),

    # ==========================================================================
    # DATA ENDPOINTS (Topics, Difficulties)
    # ==========================================================================
    path('topics/', views.get_topics, name='topics'),
    path('difficulties/', views.get_difficulties, name='difficulties'),

    # ==========================================================================
    # QUIZ ENDPOINTS
    # ==========================================================================
    path('quiz/start/', views.start_quiz, name='start_quiz'),
    path('quiz/submit/', views.submit_answer, name='submit_answer'),
    path('quiz/next/', views.get_next_question_view, name='next_question'),
    path('quiz/recommendation/', views.respond_to_recommendation, name='recommendation'),

    # ==========================================================================
    # LEADERBOARD ENDPOINT
    # ==========================================================================
    path('leaderboard/', views.get_leaderboard, name='leaderboard'),

    # ==========================================================================
    # ADMIN ENDPOINTS
    # ==========================================================================
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/students/', views.admin_students, name='admin_students'),
    path('admin/students/<int:student_id>/', views.admin_student_detail, name='admin_student_detail'),
    path('admin/questions/', views.admin_questions, name='admin_questions'),
    path('admin/questions/<int:question_id>/', views.admin_question_delete, name='admin_question_delete'),
    path('admin/settings/', views.admin_settings, name='admin_settings'),
    path('quiz/accept-recommendation/', views.accept_recommendation, name='accept_recommendation'),
    path('user/progress-history/', views.get_progress_history, name='progress_history'),
    path('user/change-password/', views.change_password, name='change_password'),
]