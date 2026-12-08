import requests
from django.shortcuts import redirect
from django.contrib import messages
from django.conf import settings
from .auth import get_headers

FASTAPI_URL = settings.FASTAPI_BASE_URL

def create_department_action(request):
    if request.method == 'POST' and request.session.get('jwt_token') and request.session.get('user_role') == 'admin':
        headers = get_headers(request)
        data = {
            "name": request.POST.get('name', '').strip(),
            "description": request.POST.get('description', '').strip()
        }
        
        try:
            resp = requests.post(f"{FASTAPI_URL}/departments", json=data, headers=headers, timeout=5)
            if resp.status_code == 201:
                messages.success(request, "Отдел успешно создан!")
            else:
                messages.error(request, f"Ошибка создания отдела: {resp.json().get('detail', resp.text)}")
        except Exception as e:
            messages.error(request, f"Ошибка сети: {e}")
            
    return redirect('/?section=departments')

def edit_department_action(request, department_id):
    if request.method == 'POST' and request.session.get('jwt_token') and request.session.get('user_role') == 'admin':
        headers = get_headers(request)
        data = {
            "name": request.POST.get('name', '').strip(),
            "description": request.POST.get('description', '').strip()
        }
        
        try:
            resp = requests.put(f"{FASTAPI_URL}/departments/{department_id}", json=data, headers=headers, timeout=5)
            if resp.status_code == 200:
                messages.success(request, "Отдел успешно обновлен!")
            else:
                messages.error(request, f"Ошибка обновления отдела: {resp.json().get('detail', resp.text)}")
        except Exception as e:
            messages.error(request, f"Ошибка сети: {e}")
            
    return redirect('/?section=departments')

def delete_department_action(request, department_id):
    if request.method == 'POST' and request.session.get('jwt_token') and request.session.get('user_role') == 'admin':
        headers = get_headers(request)
        
        try:
            resp = requests.delete(f"{FASTAPI_URL}/departments/{department_id}", headers=headers, timeout=5)
            if resp.status_code == 204:
                messages.success(request, "Отдел удален!")
            else:
                try:
                    err = resp.json().get('detail', resp.text)
                except:
                    err = resp.text
                messages.error(request, f"Ошибка удаления отдела: {err}")
        except Exception as e:
            messages.error(request, f"Ошибка сети: {e}")
            
    return redirect('/?section=departments')
