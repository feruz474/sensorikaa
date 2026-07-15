from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('password/forgot/', views.forgot_password_view, name='forgot_password'),
    path(
        'password/reset/<uidb64>/<token>/',
        views.verify_email_view,
        name='verify_email',
    ),
    path(
        'password/reset/sent/',
        views.email_verification_sent_view,
        name='email_verification_sent',
    ),
    path('profile/', views.profile_view, name='profile'),
    path('profile/update/', views.profile_update_view, name='profile_update'),
    path(
        'password/change/',
        views.password_change_view,
        name='password_change',
    ),
]
