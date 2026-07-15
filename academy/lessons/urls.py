from django.urls import path

from . import views

app_name = 'lessons'

urlpatterns = [
    path('module/<int:module_id>/', views.lesson_list_view, name='list_by_module'),
    path('<slug:slug>/', views.lesson_detail_view, name='detail'),
    path('<slug:slug>/complete/', views.mark_complete_view, name='mark_complete'),
]
