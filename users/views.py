from django.shortcuts import render
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.db import transaction
from django.http import JsonResponse
from django.template.loader import render_to_string
from .forms import ProfileCreationForm, PasswordForm
from .models import User
import secrets
import uuid
from datetime import timedelta
from django.utils import timezone

# Create your views here.

def register_new(request):
    if request.method == 'POST':
        form = ProfileCreationForm(request.POST)
        if form.is_valid():
            print('woohoo!!! we printed a form successfully!!! yayyyyyayayayayya iyayitipoju')
            data = form.cleaned_data
            suffix = secrets.token_hex(3)
            username = f'{data.get('first_name').lower()}{data.get('last_name').lower()}.{suffix}'
            try:
                with transaction.atomic():
                    new_user = User.objects.create(
                        username=username,
                        first_name=data.get('first_name'),
                        middle_name=data.get('middle_name', ''),
                        last_name=data.get('last_name'),
                        age=data.get('age'),
                        email=data.get('email'),
                        role=User.Role.TEACHER,
                        status=User.Status.PENDING_REVIEW
                    )
                    new_user.onboarding_token = uuid.uuid4()
                    new_user.onboarding_token_expires_at = timezone.now() + timedelta(1)
                    new_user.set_unusable_password()
                    new_user.save()

                    onboarding_url = request.build_absolute_uri(
                        reverse('users:onboard', args=[new_user.onboarding_token])
                    )

                    send_it(new_user, onboarding_url)

                    local, domain = new_user.email.split('@')
                    masked = local[:2] + '@' + domain if len(local) > 2 else '***@' + domain
                    messages.success(request, f'We sent an onboarding link to {masked}')

                    return redirect('users:registration_success')
            except:
                print(f"Registration failed: {e}")
                form.add_error(None, "Could not send welcome email. Please try again.")


        else:
            print(form.errors())
    else:
        form = ProfileCreationForm()
    return render(request, 'users/register.html', {'form': form})
    
def onboard_new(request, token):
    user = get_object_or_404(User, onboarding_token=token)
    if user.onboarding_token_expires_at < timezone.now():
        messages.error(request, 'this token has expired. request another')
        return redirect('users:register')
    if user.s_onboarded:
        messages.warning(request, 'you have been registered')
        return redirect('users:login')
    
    if request.method == 'POST':
        form = PasswordForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            password = data.get('password')
            password_confirm = data.get('password_confirm')

            if password == password_confirm:
                user.set_password(password)
                user.status = User.Status.ACTIVE
                user.s_onboarded=True
                user.onboarding_token=None
                user.onboarding_token_expires_at=None

                user.save()

                messages.success(request, 'yyou have been successfully registered. you can now login')
                return redirect('users:login')
            else:
                form.add_error('password confirm', 'passwords do not match')

    else:
        form = PasswordForm()
    return render(request, 'users/set_password.html', {'form': form, 'user': user.first_name, 'token': user.onboarding_token})

def send_it(user, url):
    html = render_to_string('users/emails/welcome.html', {
        'user': user,
        'onboarding_url': url
    })
    send_mail(
        subject='Welcome to our site',
        message='',
        from_email='test@localhost',
        recipient_list=[user.email],
        html_message=html,
        fail_silently=False
    )
    

def registration_success(request):
    return render(request, 'users/registration_success.html')