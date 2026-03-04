# Система регистрации FlowTrack

## Описание

Реализована трёхэтапная система регистрации пользователей с подтверждением email:

1. **Регистрация** - пользователь вводит email адрес
2. **Верификация** - пользователь вводит 6-значный код из письма
3. **Создание аккаунта** - пользователь устанавливает username и пароль

## Архитектура

### Новые модели

**EmailVerification** (`tracker/models.py`)
- Хранит данные для верификации email
- `email` - email адрес пользователя
- `verification_code` - 6-значный код подтверждения
- `is_verified` - статус верификации
- `created_at` - время создания (код действителен 15 минут)
- `attempts` - количество попыток ввода кода (максимум 5)

### Views

В файле `tracker/views.py` реализованы:

1. **register** - обработка регистрации по email
   - Отправляет код подтверждения на email
   - Проверяет корректность email
   - Предотвращает дублирование зарегистрированных email

2. **verify_email** - верификация кода подтверждения
   - Проверяет код (действителен 15 минут)
   - Ограничивает попытки ввода (максимум 5)
   - Автоматически удаляет просроченные коды

3. **create_account** - создание аккаунта
   - Создаёт нового пользователя Django
   - Проверяет длину username (минимум 3 символа)
   - Проверяет длину пароля (минимум 6 символов)
   - Автоматически входит в систему после регистрации

### URL маршруты

```
/register/                  - Страница регистрации
/verify-email/             - Верификация + ввод кода
/verify-email/<email>/     - Верификация с указанным email
/create-account/<email>/   - Создание аккаунта
/accounts/login/           - Страница входа
/                          - Дашборд (требует авторизации)
```

## Настройка Email

### Для разработки (Console Backend)

По умолчанию письма выводятся в консоль Django. Никакой дополнительной настройки не требуется.

Письмо будет выглядеть так в консоли:
```
Subject: FlowTrack - Код подтверждения регистрации
From: noreply@flowtrack.local
To: user@example.com
...
```

### Для Production (Gmail SMTP)

Установите переменные окружения:

```bash
export EMAIL_BACKEND='django.core.mail.backends.smtp.EmailBackend'
export EMAIL_HOST='smtp.gmail.com'
export EMAIL_PORT='587'
export EMAIL_USE_TLS='True'
export EMAIL_HOST_USER='your-email@gmail.com'
export EMAIL_HOST_PASSWORD='your-app-password'
export DEFAULT_FROM_EMAIL='noreply@flowtrack.local'
```

**Важно**: Используйте [App Password](https://support.google.com/accounts/answer/185833) для Gmail, а не основной пароль.

### Для других SMTP сервисов

Обновите `flowtrack/settings.py`:

```python
EMAIL_HOST = 'smtp.yourserver.com'
EMAIL_PORT = 587
EMAIL_HOST_USER = 'your-email@domain.com'
EMAIL_HOST_PASSWORD = 'your-password'
```

## Примеры использования

### Регистрация нового пользователя

1. Перейти на `http://localhost:8000/register/`
2. Ввести email адрес
3. Проверить консоль Django для получения кода подтверждения
4. Перейти на страницу верификации и ввести код
5. Создать username и пароль
6. Готово! Пользователь автоматически залогинен

### Проверка в Django Admin

Перейти на `http://localhost:8000/admin/`

Все модели зарегистрированы в админ-панели:
- WorkSession
- Task
- EmailVerification (для отладки)

## Безопасность

- Код верификации генерируется автоматически (6 случайных цифр)
- Коды действительны только 15 минут
- Ограничено 5 попыток ввода неправильного кода
- Пароли хранятся в виде хешей (Django default)
- CSRF защита на всех формах

## Возможные улучшения

1. Отправка HTML письма вместо текстового
2. Повторная отправка кода подтверждения
3. Восстановление пароля по email
4. Двухфакторная аутентификация
5. Социальная аутентификация (Google, GitHub)

## Решение проблем

### Письма не отправляются

**Проверка 1**: Убедиться, что EMAIL_BACKEND правильно установлен
```python
# Должно быть одно из:
'django.core.mail.backends.console.EmailBackend'  # для разработки
'django.core.mail.backends.smtp.EmailBackend'     # для production
```

**Проверка 2**: На локальной машине письма выводятся в консоль, это нормально

**Проверка 3**: Для Gmail используйте App Password, а не основной пароль

### Код не приходит

- Проверить папку Spam
- Убедиться, что EMAIL_HOST_USER правильно установлен
- Проверить логи Django консоли

### Код истёкся

- Новый код генерируется при повторной регистрации на то же email
- Старая запись автоматически удаляется

## Миграции

При обновлении моделей:

```bash
python manage.py makemigrations
python manage.py migrate
```

Создана миграция: `tracker/migrations/0002_emailverification.py`
