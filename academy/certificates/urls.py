from django.urls import path

from . import views

app_name = 'certificates'

urlpatterns = [
    path('', views.certificate_list_view, name='list'),
    path('generate/', views.generate_certificate_view, name='generate'),
    path('<uuid:certificate_id>/', views.certificate_detail_view, name='detail'),
    path('<uuid:certificate_id>/download/', views.download_certificate_view, name='download'),
    path('<uuid:certificate_id>/verify/', views.verify_certificate_view, name='verify'),
]
