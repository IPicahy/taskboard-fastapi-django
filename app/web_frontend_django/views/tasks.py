import requests
from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from django.http import HttpResponse
from .auth import get_headers

import time

class APIClient:
    @staticmethod
    def get(*args, **kwargs):
        kwargs.setdefault('timeout', 5)
        return requests.get(*args, **kwargs)

    @staticmethod
    def post(*args, **kwargs):
        kwargs.setdefault('timeout', 5)
        return requests.post(*args, **kwargs)

    @staticmethod
    def put(*args, **kwargs):
        kwargs.setdefault('timeout', 5)
        return requests.put(*args, **kwargs)

    @staticmethod
    def delete(*args, **kwargs):
        kwargs.setdefault('timeout', 5)
        return requests.delete(*args, **kwargs)

FASTAPI_URL = getattr(settings, "FASTAPI_BASE_URL", "http://127.0.0.1:8000/api/v1")
api_client = APIClient()

def is_spam(request):
    """Предотвращает многократную отправку форм без JS (debounce)"""
    if request.method == 'POST':
        last_time = request.session.get('last_post_time', 0)
        curr_time = time.time()
        if curr_time - last_time < 0.1:
            return True
        request.session['last_post_time'] = curr_time
    return False



def index_view(request):
    """
    Главный контроллер для рендеринга основной страницы (dashboard).
    Загружает задачи, отделы и профиль пользователя с бэкенда FastAPI.
    """
    if not request.session.get('jwt_token'):
        return redirect('login_action')

    headers = get_headers(request)
    context = {'current_section': request.GET.get('section', 'tasks')}

    # Получаем информацию о текущем пользователе
    user_login = request.session.get('user_login')
    if user_login:
        try:
            user_resp = api_client.get(f"{FASTAPI_URL}/users/{user_login}", headers=headers)
            if user_resp.status_code == 200:
                context['user'] = user_resp.json()
        except Exception:
            pass

    # Получаем список пользователей (доступно менеджерам и админам)
    try:
        users_resp = api_client.get(f"{FASTAPI_URL}/users", headers=headers)
        if users_resp.status_code == 200:
            all_users = users_resp.json()
            context['total_users'] = len(all_users)
            
            assignee_search = request.GET.get('assignee_search', '').lower()
            for u in all_users:
                u['is_hidden_by_filter'] = False
                if assignee_search and assignee_search not in f"{u.get('first_name', '')} {u.get('last_name', '')} {u.get('login', '')}".lower():
                    u['is_hidden_by_filter'] = True
            
            context['all_users_for_datalist'] = all_users
                
            context['selected_assignees'] = request.GET.getlist('assigned_to_logins')
            
            if context['current_section'] == 'employees':
                emp_search = request.GET.get('emp_search', '').lower()
                context['emp_search'] = request.GET.get('emp_search', '')
                if emp_search:
                    from thefuzz import fuzz
                    def match_user(u):
                        fio = f"{u.get('first_name', '')} {u.get('last_name', '')} {u.get('login', '')}".lower()
                        if emp_search in fio: return True
                        return fuzz.partial_ratio(emp_search, (u.get('last_name') or '').lower()) > 75
                    context['users_list'] = [u for u in all_users if match_user(u)]
                else:
                    context['users_list'] = all_users
        else:
            context['total_users'] = 0
            context['users_list'] = []
            context['all_users_for_datalist'] = []
            context['selected_assignees'] = []
    except Exception:
        context['total_users'] = 0
        context['users_list'] = []
        context['all_users_for_datalist'] = []
        context['selected_assignees'] = []

    params = {}
    if request.GET.get('search'): params['search'] = request.GET.get('search')
    if request.GET.get('priority'): params['priority'] = request.GET.get('priority')
    if request.GET.get('department'): params['department_id'] = request.GET.get('department')

    try:
        tasks_resp = api_client.get(f"{FASTAPI_URL}/tasks", headers=headers, params=params)
        if tasks_resp.status_code == 200:
            tasks_data = tasks_resp.json()
            
            # РАБОТНИК (employee) видит только свои задачи
            if request.session.get('user_role') == 'employee':
                tasks_data = [t for t in tasks_data if user_login in t.get('assigned_users_list', [])]

            from datetime import date
            today_str = date.today().isoformat()
            
            for t in tasks_data:
                t['is_overdue'] = t['status'] != 'завершена' and t.get('deadline') and t['deadline'] < today_str

            context['tasks_new'] = [t for t in tasks_data if t['status'] == 'новая']
            context['tasks_progress'] = [t for t in tasks_data if t['status'] == 'в процессе']
            context['tasks_done'] = [t for t in tasks_data if t['status'] == 'завершена']
            
            # Просроченные задачи
            context['tasks_overdue'] = [t for t in tasks_data if t['status'] != 'завершена' and t.get('deadline') and t['deadline'] < today_str]
            context['count_overdue'] = len(context['tasks_overdue'])
            
            context['count_new'] = len(context['tasks_new'])
            context['count_progress'] = len(context['tasks_progress'])
            context['count_done'] = len(context['tasks_done'])
            context['total_tasks'] = len(tasks_data)

            context['my_tasks'] = [t for t in tasks_data if t.get('is_pinned')]
            context['my_tasks_count'] = len(context['my_tasks'])
    except Exception as e:
        messages.error(request, f"Ошибка загрузки задач: {e}")

    try:
        dept_resp = api_client.get(f"{FASTAPI_URL}/departments", headers=headers)
        if dept_resp.status_code == 200:
            departments = dept_resp.json()
            if context['current_section'] == 'departments':
                all_users = context.get('all_users_for_datalist', [])
                for dept in departments:
                    dept_id = dept.get('id_department')
                    # Find users belonging to this department
                    dept_users = [u for u in all_users if u.get('department') and u['department'].get('id_department') == dept_id]
                    # Filter managers and employees
                    dept['managers'] = [u for u in dept_users if u.get('role') in ('manager', 'admin')]
                    dept['employees'] = [u for u in dept_users if u.get('role') == 'employee']
            context['departments'] = departments
            context['total_departments'] = len(departments)
        else:
            with open("C:/Users/admak/PycharmProjects/TaskBoard/django_debug.log", "a") as f:
                f.write(f"DEPT ERROR: {dept_resp.status_code} {dept_resp.text}\n")
            context['departments'] = []
            context['total_departments'] = 0
    except Exception as e:
        with open("C:/Users/admak/PycharmProjects/TaskBoard/django_debug.log", "a") as f:
            f.write(f"DEPT EXCEPTION: {e}\n")
        context['departments'] = []
        context['total_departments'] = 0

    task_id = request.GET.get('task_detail') or request.GET.get('edit_task') or request.GET.get('task_history')
    if task_id:
        try:
            detail_resp = api_client.get(f"{FASTAPI_URL}/tasks/{task_id}", headers=headers)
            if detail_resp.status_code == 200:
                context['selected_task'] = detail_resp.json()
                
            if request.GET.get('task_history'):
                hist_resp = api_client.get(f"{FASTAPI_URL}/tasks/{task_id}/history", headers=headers)
                if hist_resp.status_code == 200:
                    context['task_history_logs'] = hist_resp.json()
        except Exception:
            pass

    dept_id = request.GET.get('edit_department') or request.GET.get('view_department')
    if dept_id:
        try:
            dept_detail_resp = api_client.get(f"{FASTAPI_URL}/departments/{dept_id}", headers=headers)
            if dept_detail_resp.status_code == 200:
                selected_dept = dept_detail_resp.json()
                all_users = context.get('all_users_for_datalist', [])
                dept_users = [u for u in all_users if u.get('department') and str(u['department'].get('id_department')) == str(dept_id)]
                selected_dept['managers'] = [u for u in dept_users if u.get('role') in ('manager', 'admin')]
                selected_dept['employees'] = [u for u in dept_users if u.get('role') == 'employee']
                
                all_tasks_resp = api_client.get(f"{FASTAPI_URL}/tasks", headers=headers)
                all_tasks = all_tasks_resp.json() if all_tasks_resp.status_code == 200 else []
                selected_dept['tasks'] = [t for t in all_tasks if t.get('department') and str(t['department'].get('id_department')) == str(dept_id)]
                
                dept_search = request.GET.get('dept_search', '').lower()
                if dept_search:
                    from thefuzz import fuzz
                    def match(item, keys):
                        for k in keys:
                            val = str(item.get(k, '')).lower()
                            if dept_search in val or fuzz.partial_ratio(dept_search, val) > 75:
                                return True
                        return False
                    selected_dept['managers'] = [m for m in selected_dept['managers'] if match(m, ['first_name', 'last_name', 'login', 'email', 'phone'])]
                    selected_dept['employees'] = [e for e in selected_dept['employees'] if match(e, ['first_name', 'last_name', 'login', 'email', 'phone'])]
                    selected_dept['tasks'] = [t for t in selected_dept['tasks'] if match(t, ['title', 'description', 'status'])]
                
                context['dept_search'] = request.GET.get('dept_search', '')
                context['selected_department'] = selected_dept
        except Exception:
            pass

    edit_emp_login = request.GET.get('edit_employee')
    if edit_emp_login:
        try:
            emp_resp = api_client.get(f"{FASTAPI_URL}/users/{edit_emp_login}", headers=headers)
            if emp_resp.status_code == 200:
                emp_data = emp_resp.json()
                context['selected_employee'] = emp_data
                
                context['modal_data'] = {
                    'first_name': emp_data.get('first_name', ''),
                    'last_name': emp_data.get('last_name', ''),
                    'patronymic': emp_data.get('patronymic', ''),
                    'email': emp_data.get('email', ''),
                    'phone': emp_data.get('phone', ''),
                    'passport': emp_data.get('passport', ''),
                    'inn': emp_data.get('inn', ''),
                    'snils': emp_data.get('snils', ''),
                    'department_id': emp_data.get('department', {}).get('id_department') if emp_data.get('department') else None,
                    'role': emp_data.get('role', 'employee'),
                    'modal_department_id': int(request.GET.get('modal_department_id')) if request.GET.get('modal_department_id') and request.GET.get('modal_department_id').isdigit() else None,
                    'search': request.GET.get('modal_task_search', ''),
                }

                all_tasks_resp = api_client.get(f"{FASTAPI_URL}/tasks", headers=headers)
                all_tasks = all_tasks_resp.json() if all_tasks_resp.status_code == 200 else []

                emp_assigned = [t.get('id_task') for t in all_tasks if edit_emp_login in t.get('assigned_users_list', [])]
                context['emp_assigned_tasks'] = emp_assigned
                context['emp_assigned_task_objects'] = [t for t in all_tasks if t.get('id_task') in emp_assigned]

                modal_tasks = all_tasks
                modal_dept = context['modal_data']['modal_department_id']
                if modal_dept:
                    modal_tasks = [t for t in modal_tasks if t.get('department') and t['department'].get('id_department') == modal_dept]
                
                modal_search = context['modal_data']['search'].lower()
                if modal_search:
                    modal_tasks = [t for t in modal_tasks if modal_search in t.get('title', '').lower()]
                
                context['all_tasks_for_assign'] = modal_tasks
                modal_task_ids = set(t.get('id_task') for t in modal_tasks)
                context['hidden_assigned_tasks'] = [tid for tid in emp_assigned if tid not in modal_task_ids]

                # Считаем статистику для Chart.js
                emp_new = len([t for t in context['emp_assigned_task_objects'] if t.get('status') == 'новая'])
                emp_progress = len([t for t in context['emp_assigned_task_objects'] if t.get('status') == 'в процессе'])
                emp_done = len([t for t in context['emp_assigned_task_objects'] if t.get('status') == 'завершена'])
                context['emp_stats'] = {'new': emp_new, 'progress': emp_progress, 'done': emp_done}
        except Exception as e:
            messages.error(request, f"Ошибка загрузки сотрудника: {e}")

    return render(request, 'Main.html', context)



def create_task_action(request):
    """
    Обрабатывает форму создания новой задачи.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect('/?section=tasks')
        headers = get_headers(request)
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()

        if not title:
            messages.error(request, "Ошибка: Поле 'Название задачи' не заполнено.")
            return redirect('/?section=tasks')
        if len(title) < 10:
            messages.error(request, "Ошибка: 'Название задачи' слишком короткое (минимум 10 символов).")
            return redirect('/?section=tasks')
        if not description or description == "None":
            messages.error(request, "Ошибка: Поле 'Полное описание' не заполнено.")
            return redirect('/?section=tasks')

        data = {
            "title": title,
            "description": description,
            "status": "новая",
            "priority": request.POST.get("priority"),
            "deadline": request.POST.get("deadline"),
            "department_id": int(request.POST.get("department_id")),
            "assigned_to_logins": request.POST.getlist("assigned_to_logins")
        }
        try:
            resp = api_client.post(f"{FASTAPI_URL}/tasks", json=data, headers=headers)
            with open("C:/Users/admak/PycharmProjects/TaskBoard/my_debug.log", "a") as f:
                f.write(f"REQUEST: {data}\nRESPONSE: {resp.status_code} {resp.text}\n")
            print("FASTAPI CREATE TASK RESPONSE:", resp.status_code, resp.text)
            if resp.status_code == 201:
                messages.success(request, "Задача успешно создана!")
                return redirect('/?section=tasks')
            else:
                try:
                    error_data = resp.json()
                    detail = error_data.get('detail', 'Неизвестная ошибка')
                except Exception:
                    detail = resp.text
                messages.error(request, f"Ошибка при создании задачи: {detail}")
                return redirect('/?section=tasks')
        except Exception as e:
            messages.error(request, f"Системная ошибка: {e}")
    return redirect('/?section=tasks')


def edit_task_action(request, task_id):
    """
    Обрабатывает редактирование полей задачи (название, дедлайн и т.д.).
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect(f'/?section=tasks&task_detail={task_id}')
        headers = get_headers(request)
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()

        if not title:
            messages.error(request, "Ошибка: Поле 'Название задачи' не заполнено.")
            return redirect(f'/?section=tasks&task_detail={task_id}')
        if len(title) < 10:
            messages.error(request, "Ошибка: 'Название задачи' слишком короткое (минимум 10 символов).")
            return redirect(f'/?section=tasks&task_detail={task_id}')
        if not description or description == "None":
            messages.error(request, "Ошибка: Поле 'Полное описание' не заполнено.")
            return redirect(f'/?section=tasks&task_detail={task_id}')

        data = {
            "title": title,
            "description": description,
            "priority": request.POST.get("priority"),
            "deadline": request.POST.get("deadline"),
            "department_id": int(request.POST.get("department_id")),
            "assigned_to_logins": request.POST.getlist("assigned_to_logins")
        }
        try:
            resp = api_client.put(f"{FASTAPI_URL}/tasks/{task_id}", json=data, headers=headers)
            if resp.status_code == 200:
                messages.success(request, "Задача обновлена.")
            else:
                messages.error(request, f"Ошибка обновления: {resp.text}")
        except Exception as e:
            messages.error(request, f"Ошибка обновления: {e}")
            
        return_url = request.POST.get("return_url")
        if return_url:
            return redirect(return_url)
            
    return redirect(f'/?section=tasks&task_detail={task_id}')


def delete_task_action(request, task_id):
    """
    Удаляет задачу по её ID.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect('/?section=tasks')
        headers = get_headers(request)
        try:
            api_client.delete(f"{FASTAPI_URL}/tasks/{task_id}", headers=headers)
            messages.success(request, "Задача удалена.")
        except Exception as e:
            messages.error(request, f"Ошибка: {e}")
    return redirect('/?section=tasks')


def assign_user_action(request, task_id):
    """
    Назначает нового пользователя на существующую задачу.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect(request.META.get('HTTP_REFERER', f'/?section=tasks&task_detail={task_id}'))
        headers = get_headers(request)
        new_assignee = request.POST.get('new_assignee')
        if new_assignee:
            data = {"id_task": task_id, "assigned_to": new_assignee}
            try:
                resp = api_client.post(f"{FASTAPI_URL}/tasks/assign", json=data, headers=headers)
                if resp.status_code == 200:
                    messages.success(request, f"Пользователь {new_assignee} назначен!")
                else:
                    messages.error(request, f"Ошибка: {resp.text}")
            except Exception as e:
                messages.error(request, f"Ошибка: {e}")
    return redirect(request.META.get('HTTP_REFERER', f'/?section=tasks&task_detail={task_id}'))


def unassign_user_action(request, task_id, user_login):
    """
    Снимает пользователя с задачи.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect(request.META.get('HTTP_REFERER', f'/?section=tasks&task_detail={task_id}'))
        headers = get_headers(request)
        try:
            resp = api_client.delete(f"{FASTAPI_URL}/tasks/{task_id}/assign/{user_login}", headers=headers)
            if resp.status_code == 200:
                messages.success(request, f"Пользователь {user_login} снят с задачи!")
            else:
                messages.error(request, f"Ошибка: {resp.text}")
        except Exception as e:
            messages.error(request, f"Ошибка: {e}")
    return redirect(request.META.get('HTTP_REFERER', f'/?section=tasks&task_detail={task_id}'))


def update_status_action(request, task_id):
    """
    Обновляет статус задачи (новая, в процессе, завершена).
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        with open("C:/Users/admak/PycharmProjects/TaskBoard/my_debug.log", "a") as f:
            f.write(f"UPDATE STATUS ACTION TRIGGERED for task {task_id}\n")
        if is_spam(request): 
            with open("C:/Users/admak/PycharmProjects/TaskBoard/my_debug.log", "a") as f:
                f.write(f"UPDATE STATUS REJECTED AS SPAM for task {task_id}\n")
            return redirect('/?section=tasks')
        headers = get_headers(request)
        new_status = request.POST.get("status")
        try:
            resp = api_client.put(f"{FASTAPI_URL}/tasks/{task_id}", json={"status": new_status}, headers=headers)
            with open("C:/Users/admak/PycharmProjects/TaskBoard/my_debug.log", "a") as f:
                f.write(f"UPDATE STATUS RESPONSE: {resp.status_code} {resp.text}\n")
            if resp.status_code == 200:
                messages.success(request, "Статус обновлен.")
        except Exception as e:
            messages.error(request, f"Ошибка обновления статуса: {e}")
    return redirect('/?section=tasks')


def add_comment_action(request, task_id):
    """
    Добавляет текстовый комментарий к задаче.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect(f'/?section=tasks&task_detail={task_id}')
        headers = get_headers(request)
        data = {"content": request.POST.get('content')}
        try:
            api_client.post(f"{FASTAPI_URL}/tasks/{task_id}/comments", json=data, headers=headers)
        except Exception as e:
            messages.error(request, f"Ошибка отправки комментария: {e}")
    return redirect(f'/?section=tasks&task_detail={task_id}')


def toggle_pin_comment(request, comment_id, task_id):
    """
    Закрепляет или открепляет комментарий.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect(f'/?section=tasks&task_detail={task_id}')
        headers = get_headers(request)
        try:
            api_client.post(f"{FASTAPI_URL}/comments/{comment_id}/toggle-pin", headers=headers)
        except Exception as e:
            messages.error(request, f"Ошибка закрепления: {e}")
    return redirect(f'/?section=tasks&task_detail={task_id}')


def upload_file_action(request, task_id):
    """
    Загружает файл и прикрепляет его к задаче.
    """
    if request.method == 'POST' and request.session.get('jwt_token'):
        if is_spam(request): return redirect(f'/?section=tasks&task_detail={task_id}')
        headers = get_headers(request)
        file = request.FILES.get('task_file')
        if file:
            files = {'file': (file.name, file.read(), file.content_type)}
            try:
                api_client.post(f"{FASTAPI_URL}/tasks/{task_id}/files", files=files, headers=headers)
                messages.success(request, "Файл успешно загружен!")
            except Exception as e:
                messages.error(request, f"Ошибка загрузки: {e}")
    return redirect(f'/?section=tasks&task_detail={task_id}')


def toggle_pin_action(request, task_id):
    """
    Добавляет или удаляет задачу из закрепа пользователя.
    """
    if request.session.get('jwt_token'):
        if request.method == 'POST' and is_spam(request): 
            return redirect(request.META.get('HTTP_REFERER', '/?section=tasks'))
        headers = get_headers(request)
        target_user = request.POST.get('target_user_login') if request.method == 'POST' else None
        params = {"target_user_login": target_user} if target_user else {}
        try:
            resp = api_client.post(f"{FASTAPI_URL}/tasks/{task_id}/toggle-pin", params=params, headers=headers)
            if resp.status_code != 200:
                messages.error(request, f"Ошибка API: {resp.json().get('detail', resp.text)}")
        except Exception as e:
            messages.error(request, f"Ошибка: {e}")
    return redirect(request.META.get('HTTP_REFERER', '/?section=tasks'))


def download_task_file(request, file_id):
    """
    Скачивает файл, прикрепленный к задаче, через проксирование из FastAPI.
    """
    if not request.session.get('jwt_token'):
        return redirect('login_action')

    headers = get_headers(request)
    try:
        resp = api_client.get(f"{FASTAPI_URL}/files/{file_id}/download", headers=headers)

        if resp.status_code == 200:
            response = HttpResponse(resp.content, content_type=resp.headers.get('Content-Type'))
            response['Content-Disposition'] = resp.headers.get('Content-Disposition')
            return response
        else:
            messages.error(request, "Файл не найден в базе данных.")
    except Exception as e:
        messages.error(request, f"Ошибка скачивания: {e}")

    return redirect(request.META.get('HTTP_REFERER', '/?section=tasks'))