# 📧 Настройка Gmail SMTP для FlowTrack

## Шаг 1: Включить двухфакторную аутентификацию (2FA)

1. Откройте https://myaccount.google.com/
2. В левом меню выберите **Security** (Безопасность)
3. Найдите **2-Step Verification** и нажмите на неё
4. Следуйте инструкциям Google для включения 2FA
5. Укажите номер телефона и подтвердите смс-кодом

## Шаг 2: Создать App Password

После включения 2FA:

1. Вернитесь в **Security** → **App passwords**
2. Выберите:
   - **Select app**: Mail
   - **Select device**: Windows Computer (или ваево устройство)
3. Google сгенерирует пароль типа: `xxxx xxxx xxxx xxxx` (4 группы по 4 символа)
4. **Скопируйте пароль** (со всеми пробелами или без них)

## Шаг 3: Заполнить .env файл

Отредактируйте файл `.env` в корневой папке проекта:

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=xxxx xxxx xxxx xxxx
DEFAULT_FROM_EMAIL=your-email@gmail.com
```

Где:
- `your-email@gmail.com` — ваш Gmail адрес
- `xxxx xxxx xxxx xxxx` — App Password из Шага 2

## Шаг 4: Перезагрузить сервер

```bash
# Остановить старый сервер (Ctrl+C в консоли)
# Стартовать заново:
source .venv/bin/activate
python manage.py runserver
```

## Шаг 5: Тестировать регистрацию

1. Перейти на http://localhost:8000/register/
2. Указать своё настоящее Gmail письмо
3. Написать: `YOUR_EMAIL@gmail.com`
4. Нажать "Отправить код подтверждения"
5. На вашей почте должно прийти письмо с кодом! ✅

## Возможные проблемы

### ❌ "SMTPAuthenticationError" или "535 5.7.8 Username and password not accepted"
**Решение:**
- Убедитесь, что 2FA включена
- Проверьте, что используете App Password, а не основной пароль
- Скопируйте пароль ещё раз и заполните .env

### ❌ "SMTPServerDisconnected"
**Решение:**
- Может быть проблема с интернетом
- Попробуйте перезагрузить сервер
- Убедитесь, что EMAIL_HOST установлен на `smtp.gmail.com`

### ❌ "550 5.1.1 The email account that you tried to reach does not exist"
**Решение:**
- Проверьте, что EMAIL_HOST_USER совпадает с DEFAULT_FROM_EMAIL
- Оба должны быть вашим Gmail адресом

## Для разработки (без отправки писем)

Если вы хотите видеть письма в консоли (для разработки), отредактируйте `.env`:

```env
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@flowtrack.local
```

При регистрации код подтверждения будет выводиться в консоль, где запущен сервер.

## Безопасность

⚠️ **ВАЖНО!**
- Никогда не коммитьте `.env` в Git репозиторий
- Файл `.env` содержит пароль от вашего аккаунта
- Добавьте `.env` в `.gitignore` (уже должен быть там)

## Дополнительно

Если используете другой SMTP сервис (не Gmail), измените:
- `EMAIL_HOST` на адрес SMTP сервера
- `EMAIL_PORT` на правильный порт (обычно 587 или 465)
- `EMAIL_HOST_USER` и `EMAIL_HOST_PASSWORD` соответственно

Готово! 🎉
