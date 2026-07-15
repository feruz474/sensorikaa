from django.urls import path

from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_list_view, name='list'),
    path('mark/', views.mark_attendance_view, name='mark'),
    path('my/', views.my_attendance_view, name='my'),
    path('report/', views.attendance_report_view, name='report'),
]
