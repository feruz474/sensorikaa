from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
    views as auth_views,
)
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods

from .forms import (
    ForgotPasswordForm,
    LoginForm,
    PasswordChangeForm,
    ProfileUpdateForm,
    RegisterForm,
    SetPasswordForm,
)
from .models import User


@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    form = LoginForm(data=request.POST or None, request=request)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Welcome back!')
        next_url = request.GET.get('next')
        return redirect(next_url or 'dashboard:home')

    return render(request, 'accounts/login.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    form = RegisterForm(data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(
            request,
            'Account created successfully. You can now log in.',
        )
        return redirect('accounts:login')

    return render(request, 'accounts/register.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
        return redirect('landing:home')

    return render(request, 'accounts/logout_confirm.html')


@require_http_methods(['GET', 'POST'])
def forgot_password_view(request):
    form = ForgotPasswordForm(data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(
            request=request,
            email_template_name='accounts/password_reset_email.html',
            subject_template_name='accounts/password_reset_subject.txt',
        )
        return redirect('accounts:email_verification_sent')

    return render(request, 'accounts/forgot_password.html', {'form': form})


@require_http_methods(['GET', 'POST'])
def verify_email_view(request, uidb64, token):
    return auth_views.PasswordResetConfirmView.as_view(
        form_class=SetPasswordForm,
        success_url=reverse_lazy('accounts:login'),
        template_name='accounts/verify_email.html',
    )(request, uidb64=uidb64, token=token)


def email_verification_sent_view(request):
    return render(request, 'accounts/email_verification_sent.html')


@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'profile': request.user})


@login_required
@require_http_methods(['GET', 'POST'])
def profile_update_view(request):
    form = ProfileUpdateForm(
        data=request.POST or None,
        files=request.FILES or None,
        instance=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('accounts:profile')

    return render(request, 'accounts/profile_update.html', {'form': form})


@login_required
@require_http_methods(['GET', 'POST'])
def password_change_view(request):
    form = PasswordChangeForm(user=request.user, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)
        messages.success(request, 'Password changed successfully.')
        return redirect('accounts:profile')

    return render(
        request, 'accounts/password_change.html', {'form': form},
    )
