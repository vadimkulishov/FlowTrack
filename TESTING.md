# 🧪 Testing Guide для FlowTrack

Этот документ описывает как запускать и писать тесты для приложения FlowTrack.

## Структура тестов

```
tracker/
├── tests.py              # Основные тесты (моделей, вьюх)
└── test_email_backend.py # Тесты для email backend
```

## Содержание тестов

### 1. **Model Tests** (tracker/tests.py)

#### EmailVerificationModelTests
- ✅ Создание объекта EmailVerification
- ✅ Генерирование 6-значного проверочного кода
- ✅ Проверка, что свежий код не истёк
- ✅ Проверка, что старый код истёк (>15 минут)
- ✅ Уникальность email

#### WorkSessionModelTests  
- ✅ Создание сессии работы
- ✅ Расчёт длительности активной сессии
- ✅ Расчёт длительности завершённой сессии
- ✅ Каскадное удаление при удалении пользователя

#### TaskModelTests
- ✅ Создание задачи
- ✅ Отметка задачи как выполненной
- ✅ Каскадное удаление при удалении сессии

### 2. **View Tests** (tracker/tests.py)

#### RegisterViewTests
- ✅ Загрузка страницы регистрации
- ✅ Регистрация с корректным email
- ✅ Отклонение некорректного email
- ✅ Отклонение существующего email
- ✅ Редирект аутентифицированного пользователя

#### VerifyEmailViewTests
- ✅ Загрузка страницы верификации
- ✅ Верификация с правильным кодом
- ✅ Отклонение неправильного кода
- ✅ Обработка истёкшего кода
- ✅ Ограничение попыток (макс 5)

#### CreateAccountViewTests
- ✅ Загрузка страницы создания аккаунта
- ✅ Создание аккаунта с корректными данными
- ✅ Валидация длины пароля (мин 6 символов)
- ✅ Валидация длины имени (мин 3 символа)
- ✅ Проверка совпадения паролей

#### DashboardViewTests
- ✅ Требование аутентификации
- ✅ Отображение активной сессии
- ✅ Отображение None при отсутствии сессии

#### SessionViewTests
- ✅ Создание новой сессии
- ✅ Завершение сессии и установка ended_at

### 3. **Email Backend Tests** (tracker/test_email_backend.py)

#### CertifiSMTPBackendTests
- ✅ Инициализация backend
- ✅ Использование certifi для SSL
- ✅ Переиспользование существующего соединения
- ✅ Обработка ошибок без исключений при fail_silently=True

#### EmailBackendIntegrationTests
- ✅ Базовая отправка письма
- ✅ Работа console backend
- ✅ Получение соединения

## Запуск тестов локально

### Быстрый старт

```bash
# Перейти в главную папку проекта
cd flowtrack

# Запустить все тесты
python manage.py test tracker

# Запустить тесты с подробным выводом
python manage.py test tracker --verbosity=2
```

### Запуск конкретного набора тестов

```bash
# Только тесты моделей
python manage.py test tracker.tests.EmailVerificationModelTests
python manage.py test tracker.tests.WorkSessionModelTests
python manage.py test tracker.tests.TaskModelTests

# Только тесты вьюх
python manage.py test tracker.tests.RegisterViewTests
python manage.py test tracker.tests.VerifyEmailViewTests
python manage.py test tracker.tests.CreateAccountViewTests

# Только тесты email backend
python manage.py test tracker.test_email_backend.CertifiSMTPBackendTests
```

### Запуск конкретного теста

```bash
# Один конкретный тест
python manage.py test tracker.tests.EmailVerificationModelTests.test_generate_code
```

### Измерение покрытия кода (Coverage)

```bash
# Установить coverage
pip install coverage

# Запустить тесты с измерением покрытия
coverage run --source='.' manage.py test tracker

# Показать отчёт в консоли
coverage report

# Создать HTML отчёт
coverage html

# Открыть HTML отчёт в браузере (macOS)
open htmlcov/index.html
```

## GitHub Actions

Автоматические тесты запускаются при:
- **Push** на ветки `main` и `feature/*`
- **Pull Request** к веткам `main` и `develop`

### Workflows

#### 1. **tests.yml** - Основные тесты
- Запускается на Python 3.10, 3.11, 3.12, 3.13
- Выполняет миграции БД
- Запускает все тесты из `tracker`
- Генерирует отчёт покрытия кода
- Проверяет синтаксис с flake8

Для просмотра статуса перейти в:
→ **Actions** → **Django Tests**

#### 2. **quality.yml** - Проверка качества кода
- Проверяет форматирование (black)
- Проверяет порядок импортов (isort)
- Запускает pylint
- Проверяет Django конфигурацию
- Проверяет миграции

Для просмотра статуса перейти в:
→ **Actions** → **Code Quality & Linting**

## Написание новых тестов

### Пример теста для модели

```python
from django.test import TestCase
from tracker.models import Task, WorkSession
from django.contrib.auth.models import User

class TaskTests(TestCase):
    def setUp(self):
        """Подготовка к тестам"""
        self.user = User.objects.create_user(username='test', password='pass')
        self.session = WorkSession.objects.create(user=self.user)
    
    def test_task_creation(self):
        """Проверка создания задачи"""
        task = Task.objects.create(session=self.session, title='Test')
        self.assertEqual(task.title, 'Test')
```

### Пример теста для вьюхи

```python
from django.test import TestCase, Client
from django.urls import reverse

class ViewTests(TestCase):
    def setUp(self):
        """Подготовка к тестам"""
        self.client = Client()
    
    def test_view_loads(self):
        """Проверка загрузки страницы"""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
```

### Пример теста с мокированием

```python
from unittest.mock import patch

class EmailTests(TestCase):
    @patch('django.core.mail.send_mail')
    def test_email_sending(self, mock_send):
        """Проверка отправки письма"""
        mock_send.return_value = 1
        # Ваш тест...
```

## Полезные команды

```bash
# Запустить тесты и вывести покрытие одной командой
python manage.py test tracker && coverage report

# Запустить тесты с параллельной обработкой (быстрее)
python manage.py test tracker --parallel

# Запустить тесты с хранением БД между запусками (ещё быстрее)
python manage.py test tracker --keepdb

# Запустить конкретный тест и вывести полный стек ошибок
python manage.py test tracker.tests.RegisterViewTests.test_register_with_valid_email --pdb
```

## Рекомендации

### Best Practices

- ✅ Каждый тест должен проверять **одну** функцию
- ✅ Давайте тестам **описательные имена**
- ✅ Используйте **setUp()** для подготовки данных
- ✅ Тестируйте **как позитивные, так и негативные** случаи
- ✅ Мокируйте **внешние зависимости** (email, API и т.д.)
- ✅ Поддерживайте **покрытие >80%**

### Что тестировать

- ✅ Бизнес-логика моделей
- ✅ Валидация данных
- ✅ Редиректы и сообщения
- ✅ Требования аутентификации
- ✅ Каскадное удаление
- ✅ Граничные случаи

### Чего НЕ нужно тестировать

- ❌ Django фреймворк (он уже протестирован)
- ❌ SQL запросы (используйте ORM)
- ❌ Сторонние библиотеки (certifi, django-dotenv)
- ❌ HTML/CSS вёрстку

## Troubleshooting

### Проблема: "ImportError: No module named 'tracker'"
**Решение:** Убедитесь, что вы запускаете `manage.py` из папки `flowtrack`
```bash
cd flowtrack
python manage.py test tracker
```

### Проблема: "Database doesn't support a feature"
**Решение:** Используйте `--keepdb` и проверьте БД в settings.py

### Проблема: Тесты падают на миграциях
**Решение:** Запустите `python manage.py migrate` перед тестами

## Дополнительные ресурсы

- [Django Testing Docs](https://docs.djangoproject.com/en/4.2/topics/testing/)
- [Coverage.py Docs](https://coverage.readthedocs.io/)
- [GitHub Actions Docs](https://docs.github.com/en/actions)
- [pytest-django](https://pytest-django.readthedocs.io/)

## Контакты

Если у вас есть вопросы о тестировании, создайте issue в GitHub репозитории.
