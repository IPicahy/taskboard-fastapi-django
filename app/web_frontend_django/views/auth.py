import requests
import json
import base64
from django.shortcuts import redirect, render
from django.contrib import messages
from django.conf import settings
import time

def is_spam(request):
    """
    Проверяет, не отправляет ли пользователь запросы слишком часто (антиспам).
    
    Сравнивает время последнего POST-запроса с текущим. Если прошло менее 1.5 секунд,
    считает запрос спамом.
    """
    if request.method == 'POST':
        last_time = request.session.get('last_post_time', 0)
        curr_time = time.time()
        if curr_time - last_time < 1.5:
            return True
        request.session['last_post_time'] = curr_time
    return False

FASTAPI_URL = settings.FASTAPI_BASE_URL

def decode_jwt(token):
    """
    Извлекает payload из JWT-токена без проверки криптографической подписи.
    """
    try:
        payload_b64 = token.split('.')[1]
        payload_b64 += "=" * ((4 - len(payload_b64) % 4) % 4)
        return json.loads(base64.b64decode(payload_b64).decode('utf-8'))
    except Exception:
        return {}

def get_headers(request):
    """
    Формирует заголовки HTTP для запросов к FastAPI.
    
    Подставляет JWT-токен из сессии пользователя в заголовок Authorization.
    """
    token = request.session.get('jwt_token')
    return {"Authorization": f"Bearer {token}"} if token else {}

def login_action(request):
    """
    Обрабатывает процесс аутентификации пользователя через веб-интерфейс.
    
    Принимает логин и пароль из формы, отправляет их в FastAPI бэкенд. 
    В случае успеха сохраняет токен и базовую информацию (роль, логин) в сессии Django.
    """
    if request.method == 'POST':
        if is_spam(request): return redirect('index')
        raw_login = request.POST.get('login', '').strip()
        raw_pwd = request.POST.get('password', '')
        
        if not raw_login:
            messages.error(request, "Ошибка: Поле 'Логин' не заполнено.")
            return redirect('index')
        if not raw_pwd:
            messages.error(request, "Ошибка: Поле 'Пароль' не заполнено.")
            return redirect('index')
        if len(raw_pwd) < 5 and raw_pwd not in ["admin", "user"]:
            messages.error(request, "Ошибка: Пароль должен быть длиннее 5 символов.")
            return redirect('index')

        data = {
            'username': raw_login,
            'password': raw_pwd
        }
        try:
            resp = requests.post(f"{FASTAPI_URL}/auth/login", data=data, timeout=5)
            if resp.status_code == 200:
                token = resp.json().get('access_token')
                request.session['jwt_token'] = token

                payload = decode_jwt(token)
                request.session['user_login'] = payload.get('sub')
                request.session['user_role'] = payload.get('role')
                request.session['username'] = payload.get('sub')

                messages.success(request, f"Добро пожаловать, {payload.get('sub')}!")
            else:
                messages.error(request, "Неверный логин или пароль")
        except requests.RequestException:
            messages.error(request, "Ошибка соединения с API.")
        return redirect('index')
    return render(request, 'Main.html', {'show_login': True})

def logout_action(request):
    """
    Завершает сессию пользователя и удаляет все связанные с ней данные (включая JWT).
    """
    request.session.flush()
    return redirect('index')