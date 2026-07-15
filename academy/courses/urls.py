from django.urls import path

from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list_view, name='list'),
    path('<slug:slug>/', views.course_detail_view, name='detail'),
    path('<slug:slug>/enroll/', views.course_enroll_view, name='enroll'),
    path('my/enrollments/', views.my_courses_view, name='my_courses'),
]
