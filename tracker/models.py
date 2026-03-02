from datetime import timezone

from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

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


