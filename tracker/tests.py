from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from django.core.mail import send_mail
from django.urls import reverse
from datetime import timedelta
import time

from .models import WorkSession, Task, EmailVerification


class EmailVerificationModelTests(TestCase):
    """Тесты для модели EmailVerification"""

    def setUp(self):
        """Подготовка к тестам"""
        self.verification = EmailVerification.objects.create(
            email='test@example.com'
        )

    def test_email_verification_creation(self):
        """Проверка создания объекта EmailVerification"""
        self.assertIsNotNone(self.verification.email)
        self.assertEqual(self.verification.email, 'test@example.com')
        self.assertFalse(self.verification.is_verified)
        self.assertEqual(self.verification.attempts, 0)

    def test_generate_code(self):
        """Проверка генерирования кода подтверждения"""
        code = self.verification.generate_code()
        self.assertEqual(len(code), 6)
        self.assertTrue(code.isdigit())
        self.assertEqual(self.verification.verification_code, code)

    def test_code_not_expired(self):
        """Проверка, что свежий код не истёк"""
        self.verification.generate_code()
        self.assertFalse(self.verification.is_code_expired())

    def test_code_expired(self):
        """Проверка, что старый код истёк"""
        self.verification.generate_code()
        # Устанавливаем время создания на 16 минут назад
        self.verification.created_at = timezone.now() - timedelta(minutes=16)
        self.verification.save()
        self.assertTrue(self.verification.is_code_expired())

    def test_email_verification_str(self):
        """Проверка строкового представления"""
        expected = f'Verification for {self.verification.email}'
        self.assertEqual(str(self.verification), expected)

    def test_unique_email(self):
        """Проверка уникальности email"""
        with self.assertRaises(Exception):
            EmailVerification.objects.create(email='test@example.com')


class WorkSessionModelTests(TestCase):
    """Тесты для модели WorkSession"""

    def setUp(self):
        """Подготовка к тестам"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.session = WorkSession.objects.create(user=self.user)

    def test_work_session_creation(self):
        """Проверка создания сессии работы"""
        self.assertEqual(self.session.user, self.user)
        self.assertTrue(self.session.is_active)
        self.assertIsNone(self.session.ended_at)

    def test_duration_active_session(self):
        """Проверка длительности активной сессии"""
        duration = self.session.duration()
        self.assertIsNotNone(duration)
        self.assertGreater(duration.total_seconds(), -1)

    def test_duration_ended_session(self):
        """Проверка длительности завершённой сессии"""
        self.session.ended_at = timezone.now() + timedelta(hours=2)
        self.session.save()
        duration = self.session.duration()
        self.assertIsNotNone(duration)
        self.assertGreaterEqual(duration.total_seconds(), 7200)

    def test_work_session_str(self):
        """Проверка строкового представления"""
        expected = f'Session {self.user} - {self.session.started_at}'
        self.assertEqual(str(self.session), expected)

    def test_cascade_delete_with_user(self):
        """При удалении пользователя удаляется его сессия"""
        session_id = self.session.id
        self.user.delete()
        self.assertFalse(WorkSession.objects.filter(id=session_id).exists())


class TaskModelTests(TestCase):
    """Тесты для модели Task"""

    def setUp(self):
        """Подготовка к тестам"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.session = WorkSession.objects.create(user=self.user)
        self.task = Task.objects.create(
            session=self.session,
            title='Test Task'
        )

    def test_task_creation(self):
        """Проверка создания задачи"""
        self.assertEqual(self.task.title, 'Test Task')
        self.assertFalse(self.task.is_completed)
        self.assertEqual(self.task.session, self.session)

    def test_task_completion(self):
        """Проверка отметки задачи как выполненной"""
        self.task.is_completed = True
        self.task.save()
        self.assertTrue(self.task.is_completed)

    def test_task_str(self):
        """Проверка строкового представления"""
        self.assertEqual(str(self.task), 'Test Task')

    def test_cascade_delete_with_session(self):
        """При удалении сессии удаляются её задачи"""
        task_id = self.task.id
        self.session.delete()
        self.assertFalse(Task.objects.filter(id=task_id).exists())


class RegisterViewTests(TestCase):
    """Тесты для представления регистрации"""

    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
        self.register_url = reverse('register')

    def test_register_page_loads(self):
        """Проверка загрузки страницы регистрации"""
        response = self.client.get(self.register_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/register.html')

    def test_register_with_valid_email(self):
        """Регистрация с корректным email"""
        response = self.client.post(self.register_url, {
            'email': 'newuser@example.com'
        })
        self.assertEqual(response.status_code, 302)  # Редирект
        self.assertTrue(EmailVerification.objects.filter(
            email='newuser@example.com'
        ).exists())

    def test_register_with_invalid_email(self):
        """Регистрация с некорректным email"""
        response = self.client.post(self.register_url, {
            'email': 'invalid-email'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Введите корректный email')

    def test_register_with_existing_email(self):
        """Попытка регистрации с уже существующим email"""
        User.objects.create_user(
            username='existing',
            email='existing@example.com',
            password='pass123'
        )
        response = self.client.post(self.register_url, {
            'email': 'existing@example.com'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже зарегистрирован')

    def test_register_with_empty_email(self):
        """Регистрация с пустым email"""
        response = self.client.post(self.register_url, {
            'email': ''
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Введите корректный email')

    def test_authenticated_user_redirected_to_dashboard(self):
        """Аутентифицированный пользователь редиректится на дашборд"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.register_url)
        self.assertRedirects(response, reverse('dashboard'))


class VerifyEmailViewTests(TestCase):
    """Тесты для представления проверки email"""

    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
        self.verification = EmailVerification.objects.create(
            email='test@example.com'
        )
        self.verification.generate_code()

    def test_verify_email_page_loads(self):
        """Проверка загрузки страницы верификации"""
        email = self.verification.email
        response = self.client.get(
            reverse('verify_email', args=[email])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/verify_email.html')

    def test_verify_with_correct_code(self):
        """Верификация с правильным кодом"""
        response = self.client.post(
            reverse('verify_email', args=[self.verification.email]),
            {'code': self.verification.verification_code}
        )
        self.assertEqual(response.status_code, 302)
        self.verification.refresh_from_db()
        self.assertTrue(self.verification.is_verified)

    def test_verify_with_wrong_code(self):
        """Верификация с неправильным кодом"""
        response = self.client.post(
            reverse('verify_email', args=[self.verification.email]),
            {'code': '000000'}
        )
        self.assertEqual(response.status_code, 200)
        self.verification.refresh_from_db()
        self.assertFalse(self.verification.is_verified)
        self.assertEqual(self.verification.attempts, 1)

    def test_verify_with_expired_code(self):
        """Верификация с истёкшим кодом"""
        self.verification.created_at = timezone.now() - timedelta(minutes=16)
        self.verification.save()
        response = self.client.post(
            reverse('verify_email', args=[self.verification.email]),
            {'code': self.verification.verification_code}
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            EmailVerification.objects.filter(
                email=self.verification.email
            ).exists()
        )

    def test_verify_max_attempts_exceeded(self):
        """Превышение лимита попыток верификации"""
        for _ in range(5):
            self.client.post(
                reverse('verify_email', args=[self.verification.email]),
                {'code': '000000'}
            )
        # Объект должен быть удален после 5 попыток
        self.assertFalse(
            EmailVerification.objects.filter(
                email=self.verification.email
            ).exists()
        )


class CreateAccountViewTests(TestCase):
    """Тесты для представления создания аккаунта"""

    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
        self.verification = EmailVerification.objects.create(
            email='test@example.com',
            is_verified=True
        )
        self.verification.generate_code()

    def test_create_account_page_loads(self):
        """Проверка загрузки страницы создания аккаунта"""
        response = self.client.get(
            reverse('create_account', args=[self.verification.email])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/create_account.html')

    def test_create_account_with_valid_data(self):
        """Создание аккаунта с корректными данными"""
        response = self.client.post(
            reverse('create_account', args=[self.verification.email]),
            {
                'username': 'newuser',
                'password': 'securepass123',
                'password_confirm': 'securepass123'
            }
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())
        user = User.objects.get(username='newuser')
        self.assertEqual(user.email, self.verification.email)

    def test_create_account_short_username(self):
        """Создание аккаунта с коротким именем пользователя"""
        response = self.client.post(
            reverse('create_account', args=[self.verification.email]),
            {
                'username': 'ab',
                'password': 'securepass123',
                'password_confirm': 'securepass123'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'минимум 3 символа')

    def test_create_account_existing_username(self):
        """Попытка создания аккаунта с существующим именем"""
        User.objects.create_user(
            username='existing',
            email='existing@example.com',
            password='pass123'
        )
        response = self.client.post(
            reverse('create_account', args=[self.verification.email]),
            {
                'username': 'existing',
                'password': 'securepass123',
                'password_confirm': 'securepass123'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже занято')

    def test_create_account_short_password(self):
        """Создание аккаунта с коротким паролем"""
        response = self.client.post(
            reverse('create_account', args=[self.verification.email]),
            {
                'username': 'newuser',
                'password': '12345',
                'password_confirm': '12345'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'минимум 6 символов')

    def test_create_account_mismatched_passwords(self):
        """Создание аккаунта с несовпадающими паролями"""
        response = self.client.post(
            reverse('create_account', args=[self.verification.email]),
            {
                'username': 'newuser',
                'password': 'pass123456',
                'password_confirm': 'different123'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'не совпадают')


class DashboardViewTests(TestCase):
    """Тесты для представления дашборда"""

    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_dashboard_requires_login(self):
        """Дашборд требует аутентификации"""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_loads_for_authenticated_user(self):
        """Дашборд загружается для аутентифицированного пользователя"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tracker/dashboard.html')

    def test_dashboard_shows_active_session(self):
        """Дашборд показывает активную сессию"""
        session = WorkSession.objects.create(user=self.user)
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['active_session'], session)

    def test_dashboard_no_active_session_when_none(self):
        """Дашборд показывает None когда нет активной сессии"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertIsNone(response.context['active_session'])


class StartSessionViewTests(TestCase):
    """Тесты для начала сессии работы"""

    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_start_session_requires_login(self):
        """Начало сессии требует аутентификации"""
        response = self.client.get(reverse('start_session'))
        self.assertEqual(response.status_code, 302)

    def test_start_session_creates_new_session(self):
        """Начало сессии создаёт новую WorkSession"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('start_session'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(WorkSession.objects.filter(user=self.user).exists())


class EndSessionViewTests(TestCase):
    """Тесты для завершения сессии работы"""

    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.session = WorkSession.objects.create(user=self.user)

    def test_end_session_requires_login(self):
        """Завершение сессии требует аутентификации"""
        response = self.client.get(
            reverse('end_session', args=[self.session.id])
        )
        self.assertEqual(response.status_code, 302)

    def test_end_session_marks_session_inactive(self):
        """Завершение сессии отмечает её как неактивную"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(
            reverse('end_session', args=[self.session.id])
        )
        self.assertEqual(response.status_code, 302)
        self.session.refresh_from_db()
        self.assertFalse(self.session.is_active)
        self.assertIsNotNone(self.session.ended_at)
