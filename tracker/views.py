from django.shortcuts import render, redirect
from django.utils import timezone
from .models import WorkSession, Task
from django.contrib.auth.decorators import login_required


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