from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
import random
import string

class WorkSession(models.Model):
    """
    Модель, которая отвечает
    За сессию работы, чтоб пользователь мог записывать и трекать, когда начал работать
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def duration(self):
        if self.ended_at:
            return self.ended_at - self.started_at
        return timezone.now() - self.started_at

    def __str__(self):
        return  f'Session {self.user} - {self.started_at}'

class Task(models.Model):
    """
    Модель, которая отвечает за самого пользователя.
    Позволяет понять, из каких данных формируется профиль пользователя
    """
    session = models.ForeignKey(WorkSession, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class EmailVerification(models.Model):
    """
    Модель для отслеживания кодов подтвержденияEmail
    """
    email = models.EmailField(unique=True)
    verification_code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    attempts = models.IntegerField(default=0)

    def generate_code(self):
        """Генерирует 6-значный код подтверждения"""
        self.verification_code = ''.join(random.choices(string.digits, k=6))
        self.save()
        return self.verification_code

    def is_code_expired(self):
        """Проверяет, истёк ли код (15 минут)"""
        from django.utils import timezone
        from datetime import timedelta
        expiry_time = self.created_at + timedelta(minutes=15)
        return timezone.now() > expiry_time

    def __str__(self):
        return f'Verification for {self.email}'


