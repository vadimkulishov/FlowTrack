from django.shortcuts import render, redirect
from django.utils import timezone
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from django.contrib import messages
import logging
from .models import WorkSession, Task, EmailVerification

logger = logging.getLogger(__name__)


def send_verification_email(email, code):
    """Отправляет письмо с кодом подтверждения"""
    subject = 'FlowTrack - Код подтверждения регистрации'
    message = f'''
    Спасибо за регистрацию на FlowTrack!
    
    Ваш код подтверждения: {code}
    
    Код действителен 15 минут.
    Не делитесь этим кодом ни с кем.
    
    Если вы не регистрировались, проигнорируйте это письмо.
    '''
    print(f"\n{'='*50}")
    print(f"ОТПРАВКА EMAIL")
    print(f"{'='*50}")
    print(f"TO: {email}")
    print(f"SUBJECT: {subject}")
    print(f"CODE: {code}")
    print(f"MESSAGE:\n{message}")
    print(f"{'='*50}\n")
    
    try:
        result = send_mail(
            subject,
            message,
            'noreply@flowtrack.local',
            [email],
            fail_silently=False,
        )
        print(f"✅ Email отправлен успешно! Результат: {result}")
    except Exception as e:
        print(f"❌ Ошибка при отправке email: {str(e)}")
        raise


@require_http_methods(["GET", "POST"])
def register(request):
    """
    Регистрация нового пользователя
    Первый шаг - ввод email
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        # Проверяем, не зарегистрирован ли уже этот email
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Этот email уже зарегистрирован')
            return render(request, 'registration/register.html')
        
        # Проверяем корректность email
        if not email or '@' not in email:
            messages.error(request, 'Введите корректный email адрес')
            return render(request, 'registration/register.html')
        
        # Создаём или обновляем запись верификации
        verification, created = EmailVerification.objects.get_or_create(email=email)
        verification.is_verified = False
        verification.attempts = 0
        code = verification.generate_code()
        
        # Отправляем email с кодом
        try:
            send_verification_email(email, code)
            messages.success(request, f'Код подтверждения отправлен на {email}')
            return redirect('verify_email', email=email)
        except Exception as e:
            messages.error(request, f'Ошибка при отправке письма: {str(e)}')
            return render(request, 'registration/register.html')
    
    return render(request, 'registration/register.html')


@require_http_methods(["GET", "POST"])
def verify_email(request, email=None):
    """
    Верификация email по коду подтверждения
    Второй шаг - ввод кода
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    email = email or request.GET.get('email') or request.POST.get('email')
    
    if not email:
        messages.error(request, 'Email не указан')
        return redirect('register')
    
    try:
        verification = EmailVerification.objects.get(email=email)
    except EmailVerification.DoesNotExist:
        messages.error(request, 'Email не найден. Пожалуйста, зарегистрируйтесь сначала.')
        return redirect('register')
    
    if verification.is_code_expired():
        verification.delete()
        messages.error(request, 'Код подтверждения истёкся. Пожалуйста, зарегистрируйтесь заново.')
        return redirect('register')
    
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()
        
        if code == verification.verification_code:
            verification.is_verified = True
            verification.save()
            messages.success(request, 'Email подтверждён! Теперь создайте пароль.')
            return redirect('create_account', email=email)
        else:
            verification.attempts += 1
            verification.save()
            
            if verification.attempts >= 5:
                verification.delete()
                messages.error(request, 'Слишком много неправильных попыток. Зарегистрируйтесь заново.')
                return redirect('register')
            
            remaining = 5 - verification.attempts
            messages.error(request, f'Неправильный код. Осталось {remaining} попыток.')
    
    return render(request, 'registration/verify_email.html', {'email': email})


@require_http_methods(["GET", "POST"])
def create_account(request, email=None):
    """
    Создание аккаунта с паролем
    Третий шаг - ввод пароля
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    email = email or request.GET.get('email') or request.POST.get('email')
    
    if not email:
        messages.error(request, 'Email не указан')
        return redirect('register')
    
    try:
        verification = EmailVerification.objects.get(email=email, is_verified=True)
    except EmailVerification.DoesNotExist:
        messages.error(request, 'Email не верифицирован. Пожалуйста, подтвердите email.')
        return redirect('register')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        password_confirm = request.POST.get('password_confirm', '').strip()
        
        # Валидация
        if not username:
            messages.error(request, 'Введите имя пользователя')
            return render(request, 'registration/create_account.html', {
                'email': email,
                'username': username
            })
        
        if len(username) < 3:
            messages.error(request, 'Имя пользователя должно быть минимум 3 символа')
            return render(request, 'registration/create_account.html', {
                'email': email,
                'username': username
            })
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Это имя пользователя уже занято')
            return render(request, 'registration/create_account.html', {
                'email': email,
                'username': username
            })
        
        if len(password) < 6:
            messages.error(request, 'Пароль должен быть минимум 6 символов')
            return render(request, 'registration/create_account.html', {
                'email': email,
                'username': username
            })
        
        if password != password_confirm:
            messages.error(request, 'Пароли не совпадают')
            return render(request, 'registration/create_account.html', {
                'email': email,
                'username': username
            })
        
        # Создаём пользователя
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        # Удаляем запись верификации
        verification.delete()
        
        # Заходим под новым пользователем
        login(request, user)
        messages.success(request, 'Добро пожаловать на FlowTrack! Ваш аккаунт создан.')
        return redirect('dashboard')
    
    return render(request, 'registration/create_account.html', {'email': email})


@login_required
def dashboard(request):
    """
    Отвечает за рендер страницы дашборда
    TODO: Пока не настроенна страница отображения (не написан HTML код)
    """
    active_session = WorkSession.objects.filter(user=request.user, is_active=True).first()
    return render(request, "tracker/dashboard.html", {
        "active_session": active_session
    })

@login_required
def start_session(request):
    """
    Создаёт новую сессию.
    Делает redirect.
    """
    WorkSession.objects.create(user=request.user)
    return redirect("dashboard")

@login_required
def end_session(request, session_id):
    """
    Закрываем сессию
    """
    session = WorkSession.objects.get(id=session_id)
    session.ended_at = timezone.now()
    session.is_active = False
    session.save()
    return redirect("dashboard")