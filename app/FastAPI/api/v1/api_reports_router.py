import io
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlmodel import Session, select
from datetime import datetime, date
from sqlalchemy import func

from app.FastAPI.db.session import get_session
from app.FastAPI.models import Users, Departments, Tasks
from app.FastAPI.core.security import admin_required, manager_required

import openpyxl
from openpyxl.styles import Font, Alignment
from docx import Document

reports_router = APIRouter(tags=["Отчеты"])

@reports_router.get("/reports/staff_excel", summary="Выгрузка штата в Excel")
def get_staff_excel(session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для генерации Excel-отчета со списком всех сотрудников.
    
    Доступен только пользователям с ролями 'admin' и 'ceo'. 
    Формирует таблицу в оперативной памяти (BytesIO) и возвращает её как StreamingResponse.
    """
    if current_user.role not in ["admin", "ceo"]:
        raise HTTPException(status_code=403, detail="Только админ и CEO могут выгружать весь штат")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Штат сотрудников"

    headers = ["Логин", "ФИО", "Отдел", "Должность", "Телефон", "Email", "Паспорт", "ИНН", "СНИЛС"]
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    users = session.exec(select(Users)).all()
    departments = {d.id_department: d.name for d in session.exec(select(Departments)).all()}

    for row_num, user in enumerate(users, 2):
        fio = f"{user.last_name} {user.first_name} {user.patronymic}".strip()
        dept_name = departments.get(user.department_id, "Без отдела")
        
        ws.cell(row=row_num, column=1, value=user.login)
        ws.cell(row=row_num, column=2, value=fio)
        ws.cell(row=row_num, column=3, value=dept_name)
        ws.cell(row=row_num, column=4, value=user.role)
        ws.cell(row=row_num, column=5, value=user.phone or "")
        ws.cell(row=row_num, column=6, value=user.email or "")
        ws.cell(row=row_num, column=7, value=user.passport or "")
        ws.cell(row=row_num, column=8, value=user.inn or "")
        ws.cell(row=row_num, column=9, value=user.snils or "")

    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = (max_length + 2)
        ws.column_dimensions[column].width = adjusted_width

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=staff_report.xlsx"}
    )

@reports_router.get("/reports/tasks_excel", summary="Выгрузка задач в Excel")
def get_tasks_excel(session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для генерации Excel-отчета со списком доступных задач.
    """
    from app.FastAPI.controllers.task_controller import get_tasks
    tasks_data = get_tasks(session, current_user=current_user)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Список задач"

    headers = ["ID", "Название", "Описание", "Статус", "Приоритет", "Дедлайн", "Отдел", "Исполнители", "Создана"]
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    for row_num, task in enumerate(tasks_data, 2):
        task_dict = task.model_dump()
        dept_name = task_dict.get("department", {}).get("name", "") if task_dict.get("department") else "Без отдела"
        assignees = ", ".join(task_dict.get("assigned_users_list", []))
        
        ws.cell(row=row_num, column=1, value=task_dict.get("id_task"))
        ws.cell(row=row_num, column=2, value=task_dict.get("title"))
        ws.cell(row=row_num, column=3, value=task_dict.get("description") or "")
        ws.cell(row=row_num, column=4, value=task_dict.get("status"))
        ws.cell(row=row_num, column=5, value=task_dict.get("priority"))
        ws.cell(row=row_num, column=6, value=str(task_dict.get("deadline", "")))
        ws.cell(row=row_num, column=7, value=dept_name)
        ws.cell(row=row_num, column=8, value=assignees)
        ws.cell(row=row_num, column=9, value=str(task_dict.get("created_at", ""))[:10])

    for col in ws.columns:
        max_length = 0
        column = col[0].column_letter
        for cell in col:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        ws.column_dimensions[column].width = min(max_length + 2, 50)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=tasks_report.xlsx"}
    )


@reports_router.get("/reports/tasks_word", summary="Отчет по задачам отдела в Word")
def get_tasks_word(department_id: int, session: Session = Depends(get_session), current_user: Users = Depends(manager_required)):
    """
    Эндпоинт для генерации Word-отчета (DOCX) по задачам конкретного отдела.
    
    Менеджер может выгружать отчет только по своему отделу.
    В отчет включается общая статистика (выполнено, в процессе, просрочено)
    и таблица со списком всех задач подразделения.
    """
    if current_user.role == "manager" and current_user.department_id != department_id:
        raise HTTPException(status_code=403, detail="Вы можете выгрузить отчет только по своему отделу")
    
    dept = session.get(Departments, department_id)
    if not dept:
        raise HTTPException(status_code=404, detail="Отдел не найден")

    doc = Document()
    doc.add_heading(f'Отчет о выполнении задач: {dept.name}', 0)
    doc.add_paragraph(f'Дата формирования отчета: {date.today().strftime("%d.%m.%Y")}')

    tasks = session.exec(select(Tasks).where(Tasks.department_id == department_id)).all()
    
    total = len(tasks)
    done = len([t for t in tasks if t.status == "завершена"])
    in_progress = len([t for t in tasks if t.status == "в процессе"])
    new = len([t for t in tasks if t.status == "новая"])
    
    overdue = len([t for t in tasks if t.status != "завершена" and t.deadline and t.deadline < date.today()])

    doc.add_heading('Статистика', level=1)
    doc.add_paragraph(f'Всего задач: {total}')
    doc.add_paragraph(f'Завершенных: {done}')
    doc.add_paragraph(f'В процессе: {in_progress}')
    doc.add_paragraph(f'Новых: {new}')
    doc.add_paragraph(f'Просроченных: {overdue}')

    doc.add_heading('Список задач', level=1)
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'ID'
    hdr_cells[1].text = 'Название'
    hdr_cells[2].text = 'Статус'
    hdr_cells[3].text = 'Дедлайн'

    for t in tasks:
        row_cells = table.add_row().cells
        row_cells[0].text = str(t.id_task)
        row_cells[1].text = t.title
        row_cells[2].text = t.status
        row_cells[3].text = str(t.deadline)

    output = io.BytesIO()
    doc.save(output)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename=tasks_report_{department_id}.docx"}
    )
