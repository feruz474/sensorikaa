from django.urls import path

from . import views

app_name = 'homework'

urlpatterns = [
    path('', views.homework_list_view, name='list'),
    path('lesson/<int:lesson_id>/', views.homework_list_view, name='list_by_lesson'),
    path('course/<slug:course_slug>/', views.homework_list_view, name='list_by_course'),
    path('<int:pk>/', views.homework_detail_view, name='detail'),
    path('<int:homework_id>/submit/', views.submit_homework_view, name='submit'),
    path('submissions/', views.my_submissions_view, name='my_submissions'),
    path('submissions/<int:submission_id>/grade/', views.grade_homework_view, name='grade'),
]
