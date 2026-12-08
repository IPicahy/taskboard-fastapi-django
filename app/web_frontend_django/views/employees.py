import requests
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from .auth import get_headers
import time

def is_spam(request):
    """
    Проверяет, не отправляет ли пользователь запросы слишком часто (антиспам).
    """
    if request.method == 'POST':
        last_time = request.session.get('last_post_time', 0)
        curr_time = time.time()
        if curr_time - last_time < 1.5:
            return True
        request.session['last_post_time'] = curr_time
    return False

FASTAPI_URL = settings.FASTAPI_BASE_URL


def edit_employee_action(request, login):
    """
    Обрабатывает форму редактирования профиля сотрудника.
    
    Отправляет PUT запрос к FastAPI для обновления персональных данных.
    Дополнительно считывает списки задач из формы и отправляет запросы на их назначение.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect('/?section=employees')
        headers = get_headers(request)
        dept_id = request.POST.get('department_id')

        user_data = {
            "first_name": request.POST.get('first_name', '').strip(),
            "last_name": request.POST.get('last_name', '').strip(),
            "patronymic": request.POST.get('patronymic', '').strip() or None,
            "email": request.POST.get('email', '').strip(),
            "phone": request.POST.get('phone', '').strip() or None,
            "passport": request.POST.get('passport', '').strip() or None,
            "inn": request.POST.get('inn', '').strip() or None,
            "snils": request.POST.get('snils', '').strip() or None,
            "department_id": int(dept_id) if dept_id and dept_id.isdigit() else None
        }
        
        if 'role' in request.POST:
            user_data["role"] = request.POST.get('role')

        try:
            # Пытаемся обновить профиль
            resp = requests.put(f"{FASTAPI_URL}/users/{login}", json=user_data, headers=headers, timeout=5)

            # ИСПРАВЛЕНИЕ: Если Менеджер не имеет прав (403) редактировать почту и ФИО,
            # мы НЕ ВЫКИДЫВАЕМ ЕГО из функции, а позволяем скрипту идти дальше и назначить задачи!
            if resp.status_code not in [200, 403]:
                messages.error(request, f"Ошибка обновления пользователя: {resp.json().get('detail', resp.text)}")
                return redirect('/?section=employees')

            assigned_tasks = request.POST.getlist('assigned_tasks')
            hidden_tasks = request.POST.getlist('hidden_assigned_tasks')
            all_assigned = set([int(x) for x in assigned_tasks + hidden_tasks if x.isdigit()])

            # Назначаем задачи
            for task_id in all_assigned:
                assign_data = {"id_task": task_id, "assigned_to": login}
                requests.post(f"{FASTAPI_URL}/tasks/assign", json=assign_data, headers=headers, timeout=5)

            messages.success(request, "Настройки сотрудника сохранены!")
        except Exception as e:
            messages.error(request, f"Ошибка: {e}")
            
        return_url = request.POST.get("return_url")
        if return_url:
            return redirect(return_url)
            
    return redirect('/?section=employees')


def department_list(request):
    """
    Загружает список отделов с FastAPI сервера и рендерит страницу их просмотра.
    """
    headers = get_headers(request)
    resp = requests.get(f"{FASTAPI_URL}/departments", headers=headers, timeout=5)
    departments = resp.json() if resp.status_code == 200 else []
    return render(request, 'departments/list.html', {'departments': departments})


def delete_employee_action(request, login):
    """
    Удаляет сотрудника из системы.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect('/?section=employees')
        headers = get_headers(request)
        try:
            resp = requests.delete(f"{FASTAPI_URL}/users/{login}", headers=headers, timeout=5)
            if resp.status_code == 204:
                messages.success(request, f"Сотрудник {login} успешно удален!")
            else:
                messages.error(request, f"Ошибка удаления: {resp.text}")
        except Exception as e:
            messages.error(request, f"Системная ошибка: {e}")
            
        return_url = request.POST.get("return_url")
        if return_url:
            return redirect(return_url)
            
    return redirect('/?section=employees')


from django.http import HttpResponse

def download_staff_excel_action(request):
    """
    Скачивает Excel-отчет о сотрудниках, проксируя запрос к FastAPI.
    """
    if not request.session.get('jwt_token'):
        return redirect('login_action')

    headers = get_headers(request)
    try:
        resp = requests.get(f"{FASTAPI_URL}/reports/staff_excel", headers=headers, timeout=10)
        if resp.status_code == 200:
            response = HttpResponse(resp.content, content_type=resp.headers.get('Content-Type'))
            response['Content-Disposition'] = resp.headers.get('Content-Disposition')
            return response
        else:
            messages.error(request, f"Ошибка скачивания отчета: {resp.json().get('detail', resp.text)}")
    except Exception as e:
        messages.error(request, f"Системная ошибка: {e}")

    return redirect('/?section=employees')


def download_tasks_excel_action(request):
    """
    Скачивает Excel-отчет о задачах, проксируя запрос к FastAPI.
    """
    if not request.session.get('jwt_token'):
        return redirect('login_action')

    headers = get_headers(request)
    try:
        resp = requests.get(f"{FASTAPI_URL}/reports/tasks_excel", headers=headers, timeout=10)
        if resp.status_code == 200:
            response = HttpResponse(resp.content, content_type=resp.headers.get('Content-Type'))
            response['Content-Disposition'] = resp.headers.get('Content-Disposition')
            return response
        else:
            messages.error(request, f"Ошибка скачивания отчета: {resp.json().get('detail', resp.text)}")
    except Exception as e:
        messages.error(request, f"Системная ошибка: {e}")

    return redirect('/?section=tasks')


def download_tasks_word_action(request):
    """
    Скачивает Word-отчет о задачах отдела, проксируя запрос к FastAPI.
    """
    if not request.session.get('jwt_token'):
        return redirect('login_action')

    department_id = request.GET.get('department_id')
    headers = get_headers(request)
    try:
        resp = requests.get(f"{FASTAPI_URL}/reports/tasks_word", params={"department_id": department_id}, headers=headers, timeout=10)
        if resp.status_code == 200:
            response = HttpResponse(resp.content, content_type=resp.headers.get('Content-Type'))
            response['Content-Disposition'] = resp.headers.get('Content-Disposition')
            return response
        else:
            messages.error(request, f"Ошибка скачивания отчета: {resp.json().get('detail', resp.text)}")
    except Exception as e:
        messages.error(request, f"Системная ошибка: {e}")

    return redirect('/?section=departments')