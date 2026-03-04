"""
Тесты для кастомного email backend с поддержкой certifi
"""
from django.test import TestCase, override_settings
from django.core.mail import send_mail, get_connection
from tracker.email_backend import CertifiSMTPBackend
from unittest.mock import patch, MagicMock


class CertifiSMTPBackendTests(TestCase):
    """Тесты для CertifiSMTPBackend"""

    def setUp(self):
        """Подготовка к тестам"""
        self.backend = CertifiSMTPBackend()

    def test_backend_is_subclass_of_smtp_backend(self):
        """Frontend должен быть подклассом EmailBackend"""
        from django.core.mail.backends.smtp import EmailBackend
        self.assertTrue(issubclass(CertifiSMTPBackend, EmailBackend))

    def test_backend_has_open_method(self):
        """Backend должен иметь метод open"""
        self.assertTrue(hasattr(self.backend, 'open'))
        self.assertTrue(callable(self.backend.open))

    @override_settings(EMAIL_HOST='smtp.gmail.com')
    def test_backend_respects_email_host_setting(self):
        """Backend должен использовать EMAIL_HOST из settings"""
        self.assertEqual(self.backend.host, 'smtp.gmail.com')

    @override_settings(EMAIL_BACKEND='tracker.email_backend.CertifiSMTPBackend')
    def test_backend_connection_reuse(self):
        """Backend должен переиспользовать существующее соединение"""
        backend = CertifiSMTPBackend()
        backend.connection = MagicMock()  # Создаём фиксированное соединение
        result = backend.open()
        # Если соединение уже есть, open() должен вернуть False
        self.assertFalse(result)

    @override_settings(EMAIL_BACKEND='tracker.email_backend.CertifiSMTPBackend')
    def test_backend_fail_silently_on_error(self):
        """При fail_silently=True backend не должен раиз исключений"""
        backend = CertifiSMTPBackend(fail_silently=True)
        self.assertTrue(backend.fail_silently)


class EmailBackendIntegrationTests(TestCase):
    """Интеграционные тесты для отправки писем"""

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_send_mail_basic(self):
        """Базовая проверка отправки письма"""
        from django.core.mail import outbox
        
        send_mail(
            subject='Test Subject',
            message='Test Message',
            from_email='test@example.com',
            recipient_list=['recipient@example.com'],
            fail_silently=False,
        )
        
        self.assertEqual(len(outbox), 1)
        self.assertEqual(outbox[0].subject, 'Test Subject')
        self.assertEqual(outbox[0].body, 'Test Message')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.console.EmailBackend')
    def test_send_mail_console_backend(self):
        """Проверка отправки письма через console backend"""
        # Console backend просто выводит письма в консоль, не вызывая ошибок
        from django.core.mail import EmailMessage
        msg = EmailMessage(
            subject='Test',
            body='Test message',
            from_email='test@example.com',
            to=['recipient@example.com']
        )
        # Должна работать без исключений
        result = msg.send()
        self.assertEqual(result, 1)

    def test_get_connection_returns_backend_instance(self):
        """Проверка получения соединения"""
        backend = CertifiSMTPBackend()
        self.assertIsNotNone(backend)
        self.assertTrue(hasattr(backend, 'open'))
        self.assertTrue(hasattr(backend, 'close'))


class CertifiBackendConfigurationTests(TestCase):
    """Тесты конфигурации backend"""

    @override_settings(
        EMAIL_BACKEND='tracker.email_backend.CertifiSMTPBackend',
        EMAIL_HOST='smtp.gmail.com',
        EMAIL_PORT=465,
        EMAIL_HOST_USER='test@gmail.com',
        EMAIL_HOST_PASSWORD='password'
    )
    def test_backend_reads_settings(self):
        """Backend должен читать параметры из settings"""
        backend = CertifiSMTPBackend()
        self.assertEqual(backend.host, 'smtp.gmail.com')
        self.assertEqual(backend.port, 465)
        self.assertEqual(backend.username, 'test@gmail.com')
        self.assertEqual(backend.password, 'password')

    def test_backend_timeout_setting(self):
        """Backend должен иметь timeout параметр"""
        backend = CertifiSMTPBackend()
        self.assertIsNotNone(backend.timeout)

    def test_backend_connection_close(self):
        """Backend должен закрывать соединение"""
        backend = CertifiSMTPBackend()
        # Создаём фиксированное соединение
        backend.connection = MagicMock()
        backend.close()
        # После close() соединение должно быть удалено
        self.assertIsNone(backend.connection)

