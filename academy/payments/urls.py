from django.urls import path

from . import views

app_name = 'payments'

urlpatterns = [
    path('', views.payment_list_view, name='list'),
    path('make/', views.make_payment_view, name='make'),
    path('history/', views.payment_history_view, name='history'),
    path('<str:transaction_id>/', views.payment_detail_view, name='detail'),
    path('<str:transaction_id>/invoice/', views.invoice_download_view, name='invoice'),
]
