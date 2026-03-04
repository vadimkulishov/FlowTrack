from django.contrib import admin
from .models import WorkSession, Task, EmailVerification

# Register your models here.

@admin.register(WorkSession)
class WorkSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'started_at', 'ended_at', 'is_active')
    list_filter = ('is_active', 'started_at')
    search_fields = ('user__username',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'session', 'is_completed', 'created_at')
    list_filter = ('is_completed', 'created_at')
    search_fields = ('title',)

@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ('email', 'is_verified', 'created_at', 'attempts')
    list_filter = ('is_verified', 'created_at')
    search_fields = ('email',)
    readonly_fields = ('verification_code', 'created_at')

