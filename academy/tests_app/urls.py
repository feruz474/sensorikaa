from django.urls import path

from . import views

app_name = 'tests_app'

urlpatterns = [
    path('', views.quiz_list_view, name='list'),
    path('lesson/<int:lesson_id>/', views.quiz_list_view, name='list_by_lesson'),
    path('course/<slug:course_slug>/', views.quiz_list_view, name='list_by_course'),
    path('<int:pk>/', views.quiz_detail_view, name='detail'),
    path('<int:quiz_id>/start/', views.start_quiz_view, name='start'),
    path('attempt/<int:attempt_id>/take/', views.take_quiz_view, name='take'),
    path('attempt/<int:attempt_id>/result/', views.quiz_result_view, name='result'),
    path('results/', views.my_results_view, name='my_results'),
]
