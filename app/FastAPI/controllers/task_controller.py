from fastapi import HTTPException, status
from typing import List, Optional
from sqlmodel import select, Session, delete
from app.FastAPI.models import Tasks, TaskAssignment, Users, Departments
from app.FastAPI.schemas.task_schema import TaskCreate, TaskUpdate, TaskRead
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone # <-- Добавьте date сюда
import logging

# Измените строку импорта с:
# from datetime import datetime, timezone
# На:
from datetime import datetime, timezone, date
# Или просто добавьте date к существующему импорту, как показано выше.

logger = logging.getLogger(__name__)


def get_tasks(session: Session, status_filter: str = None, priority: str = None, assigned_to: str = None,
              department_id: int = None, current_user: Users = None, search: str = None) -> List[TaskRead]:
    """Вывод списка задач с фильтрацией."""
    try:
        # Базовый запрос — выбираем ТОЛЬКО Tasks, но JOIN с TaskAssignment для фильтрации
        query = select(Tasks).join(
            TaskAssignment,
            Tasks.id_task == TaskAssignment.task_id,
            isouter=True  # LEFT JOIN, чтобы задачи без назначений тоже попадали
        ).distinct(Tasks.id_task)  # Убираем дубликаты

        if status_filter:
            query = query.where(Tasks.status == status_filter)
        if priority:
            query = query.where(Tasks.priority == priority)
        if assigned_to:
            query = query.where(TaskAssignment.user_login == assigned_to)
        if department_id:
            query = query.where(Tasks.department_id == department_id)
        if search:
            query = query.where(Tasks.title.ilike(f"%{search}%") | Tasks.description.ilike(f"%{search}%"))

        # Фильтрация по роли пользователя
        if current_user and current_user.role == "employee":
            query = query.where(TaskAssignment.user_login == current_user.login)
        elif current_user and current_user.role == "manager":
            if current_user.department_id:
                subordinates_query = select(Users.login).where(
                    Users.department_id == current_user.department_id,
                    Users.role == 'employee'
                )
                subordinate_logins = session.exec(subordinates_query).all()
                if subordinate_logins:
                    query = query.where(
                        (Tasks.department_id == current_user.department_id) &
                        (TaskAssignment.user_login.in_(subordinate_logins))
                    )
                else:
                    query = query.where(False)  # Нет подчинённых → нет задач
            else:
                query = query.where(False)

        tasks_db = session.exec(query).all()

        # Конвертируем в TaskRead с учётом назначений
        tasks_result = []
        for task in tasks_db:
            # Получаем список назначенных пользователей
            assignments = session.exec(
                select(TaskAssignment.user_login).where(TaskAssignment.task_id == task.id_task)
            ).all()
            task_data = task.model_dump()
            task_data['assigned_users_list'] = assignments
            tasks_result.append(TaskRead(**task_data))

        return tasks_result

    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка получения задач: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def get_task_by_id(id_task: int, session: Session, current_user: Users = None) -> TaskRead: # <-- Изменили возвращаемый тип
    """Вывод информации о конкретной задаче."""
    try:
        # --- ИЗМЕНЕНО: проверяем права доступа ---
        task_db = session.get(Tasks, id_task)
        if not task_db:
            logger.warning(f"Задача с ID {id_task} не найдена")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Задача с ID {id_task} не найдена")
        # Проверяем, может ли пользователь видеть эту задачу
        can_view = False
        if current_user.role in ["admin"]:
            can_view = True
        elif current_user.role == "manager" and task_db.department_id == current_user.department_id:
            # Менеджер может видеть задачу своего отдела
            can_view = True
        elif current_user.role == "employee":
            # Сотрудник может видеть задачу, если он в списке назначенных
            assigned_users_query = select(TaskAssignment.user_login).where(TaskAssignment.task_id == id_task)
            assigned_logins = session.exec(assigned_users_query).all()
            if current_user.login in assigned_logins:
                can_view = True

        if not can_view:
            logger.warning(f"Пользователь {current_user.login} не может просматривать задачу {id_task}")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="У вас нет прав для просмотра этой задачи.")

        # --- СОЗДАЁМ СХЕМУ TaskRead ---
        # Получаем список назначенных пользователей
        assignments = session.exec(select(TaskAssignment).where(TaskAssignment.task_id == task_db.id_task)).all()
        assigned_users_logins = [a.user_login for a in assignments]
        # Создаём словарь из модели БД
        task_data = task_db.model_dump()
        # Добавляем список назначенных пользователей
        task_data['assigned_users_list'] = assigned_users_logins
        # Создаём схему Pydantic
        task_schema = TaskRead(**task_data)
        # ---
        return task_schema
    except HTTPException:
        raise # Пробрасываем ошибки HTTPException
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка получения задачи {id_task}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def create_task(task_data: TaskCreate, session: Session, current_user: Users) -> TaskRead: # <-- Изменили возвращаемый тип
    """Добавление новой задачи (только для менеджеров своего отдела)."""
    try:
        # --- ПРОВЕРКА ПРАВ ---
        if current_user.role not in ["admin", "manager"]:
            logger.warning(f"Пользователь {current_user.login} (роль {current_user.role}) не может создать задачу")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Доступ запрещен: требуется роль администратора или менеджера")
        # Менеджер может создавать задачи только для своего отдела
        if current_user.role == "manager" and task_data.department_id != current_user.department_id:
            logger.warning(f"Менеджер {current_user.login} пытается создать задачу не для своего отдела")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Менеджер может создавать задачи только для своего отдела.")

        # --- СОЗДАНИЕ ЗАДАЧИ ---
        task = Tasks(
            title=task_data.title,
            description=task_data.description,
            status=task_data.status,
            priority=task_data.priority,
            deadline=task_data.deadline,
            department_id=task_data.department_id
        )
        session.add(task)
        session.flush() # flush, чтобы получить id_task до коммита

        # --- НАЗНАЧЕНИЕ ПОЛЬЗОВАТЕЛЕЙ ---
        if task_data.assigned_to_logins:
            for login in task_data.assigned_to_logins:
                # Проверяем, существует ли пользователь и принадлежит ли к нужному отделу
                user = session.exec(select(Users).where(Users.login == login)).first()
                if not user:
                     logger.warning(f"Пользователь с логином {login} не найден при создании задачи")
                     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                         detail=f"Пользователь с логином {login} не найден")
                # Менеджер может назначать только пользователям из своего отдела
                if current_user.role == "manager" and user.department_id != current_user.department_id:
                     logger.warning(f"Менеджер {current_user.login} пытается назначить задачу пользователю {login} не из своего отдела")
                     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                         detail=f"Менеджер не может назначать задачи пользователю {login}, не из его отдела.")
                assignment = TaskAssignment(task_id=task.id_task, user_login=login)
                session.add(assignment)

        session.commit()
        session.refresh(task)

        # --- СОЗДАЁМ СХЕМУ TaskRead ---
        # Получаем список назначенных пользователей
        assignments = session.exec(select(TaskAssignment).where(TaskAssignment.task_id == task.id_task)).all()
        assigned_users_logins = [a.user_login for a in assignments]
        # Создаём словарь из модели БД
        task_schema_data = task.model_dump()
        # Добавляем список назначенных пользователей
        task_schema_data['assigned_users_list'] = assigned_users_logins
        # Создаём схему Pydantic
        task_schema = TaskRead(**task_schema_data)
        # ---
        return task_schema
    except IntegrityError:
        session.rollback()
        logger.error(f"Ошибка целостности данных при создании задачи: {task_data}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Ошибка: нарушение целостности данных")
    except HTTPException:
        # Пробрасываем ошибки HTTPException
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка создания задачи: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")


def update_task(id_task: int, task_update: TaskUpdate, session: Session, current_user: Users) -> TaskRead:
    """Обновление информации о задаче."""
    try:
        task = session.get(Tasks, id_task)
        if not task:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Задача с ID {id_task} не найдена")

        # Проверка прав
        if current_user.role == "employee":
            update_data = task_update.model_dump(exclude_unset=True, exclude={'assigned_to_logins'})
            if set(update_data.keys()) - {'status'}:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="Сотрудник может изменять только статус задачи.")
            assignment_exists = session.exec(
                select(TaskAssignment).where(
                    TaskAssignment.task_id == id_task,
                    TaskAssignment.user_login == current_user.login
                )
            ).first()
            if not assignment_exists:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="Вы не можете менять статус чужой задачи.")
        elif current_user.role not in ["admin", "manager"]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Доступ запрещен: требуется роль администратора или менеджера")
        elif current_user.role == "manager" and task.department_id != current_user.department_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Менеджер может обновлять задачи только своего отдела.")

        # Обновляем поля
        for key, value in task_update.model_dump(exclude_unset=True, exclude={'assigned_to_logins'}).items():
            setattr(task, key, value)

        # Обновляем назначения, если переданы
        if task_update.assigned_to_logins is not None:
            # Удаляем старые
            session.exec(delete(TaskAssignment).where(TaskAssignment.task_id == id_task))
            # Создаём новые
            for login in task_update.assigned_to_logins:
                user = session.exec(select(Users).where(Users.login == login)).first()
                if not user:
                    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                        detail=f"Пользователь с логином {login} не найден")
                if current_user.role == "manager" and user.department_id != current_user.department_id:
                    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                        detail=f"Менеджер не может назначать задачи пользователю {login}, не из его отдела.")
                session.add(TaskAssignment(task_id=task.id_task, user_login=login))

        session.commit()
        session.refresh(task)

        # Возвращаем TaskRead
        assignments = session.exec(
            select(TaskAssignment.user_login).where(TaskAssignment.task_id == task.id_task)
        ).all()
        task_data = task.model_dump()
        task_data['assigned_users_list'] = assignments
        return TaskRead(**task_data)

    except HTTPException:
        raise
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка обновления задачи {id_task}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

def delete_task(id_task: int, session: Session, current_user: Users):
    """Удаление задачи (только для администратора)."""
    try:
        # Только администратор может удалять задачи
        if current_user.role != "admin":
            logger.warning(f"Пользователь {current_user.login} (роль {current_user.role}) не может удалить задачу")
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Доступ запрещен: удаление возможно только для администратора.")
        task = session.get(Tasks, id_task)
        if not task:
            logger.warning(f"Задача с ID {id_task} не найдена для удаления")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Задача с ID {id_task} не найдена")

        session.delete(task)
        session.commit()
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка удаления задачи {id_task}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

# --- ОБНОВЛЁННАЯ ФУНКЦИЯ assign_task ---
def assign_task(id_task: int, assigned_to: str, session: Session, current_user: Users) -> TaskRead: # <-- Изменили возвращаемый тип
    """Назначение задачи сотруднику (теперь использует список и обновление задачи)."""
    try:
        task = session.get(Tasks, id_task)
        if not task:
            logger.warning(f"Задача с ID {id_task} не найдена для назначения")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Задача с ID {id_task} не найдена")

        # Получаем текущие назначения
        current_assignments = session.exec(select(TaskAssignment).where(TaskAssignment.task_id == id_task)).all()
        current_logins = [a.user_login for a in current_assignments]
        if assigned_to not in current_logins:
            current_logins.append(assigned_to)

        # Обновляем задачу с новым списком
        updated_task_data = TaskUpdate(assigned_to_logins=current_logins)
        return update_task(id_task, updated_task_data, session, current_user) # <-- update_task теперь возвращает TaskRead
    except Exception as e:
        # Ошибки обрабатываются внутри update_task
        raise e
# ---

def complete_task(id_task: int, session: Session, current_user: Users) -> TaskRead: # <-- Изменили возвращаемый тип
    """Отметка задачи как выполненной."""
    try:
        task = session.get(Tasks, id_task)
        if not task:
            logger.warning(f"Задача с ID {id_task} не найдена для завершения")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Задача с ID {id_task} не найдена")

        # Проверяем, назначен ли пользователь на эту задачу через связующую таблицу
        assignment_exists = session.exec(
            select(TaskAssignment).where(
                TaskAssignment.task_id == id_task,
                TaskAssignment.user_login == current_user.login
            )
        ).first()
        if not assignment_exists:
             logger.warning(f"Пользователь {current_user.login} не может завершить задачу {id_task}, на которую не назначен")
             raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Вы не можете отметить эту задачу как выполненную")

        task.status = "завершена"
        task.completed_at = datetime.now(timezone.utc)
        session.add(task)
        session.commit()
        session.refresh(task)

        # --- СОЗДАЁМ СХЕМУ TaskRead ---
        # Получаем список назначенных пользователей
        assignments = session.exec(select(TaskAssignment).where(TaskAssignment.task_id == task.id_task)).all()
        assigned_users_logins = [a.user_login for a in assignments]
        # Создаём словарь из модели БД
        task_schema_data = task.model_dump()
        # Добавляем список назначенных пользователей
        task_schema_data['assigned_users_list'] = assigned_users_logins
        # Создаём схему Pydantic
        task_schema = TaskRead(**task_schema_data)
        # ---
        return task_schema
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка завершения задачи {id_task}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Внутренняя ошибка сервера: {str(e)}")

# --- НОВАЯ ФУНКЦИЯ: объединяет логику назначения и создания ---
def assign_or_create_task(
    id_task: Optional[int],
    assigned_to: str,
    title: Optional[str],
    description: Optional[str],
    status: Optional[str],
    priority: Optional[str],
    deadline: Optional[date],
    department_id: Optional[int],
    session: Session,
    current_user: Users
) -> TaskRead: # <-- Изменили возвращаемый тип на TaskRead
    """
    Назначает существующую задачу или создаёт новую и назначает её.
    :return: Pydantic схема TaskRead созданной или обновлённой задачи.
    """
    if id_task is not None:
        # Назначаем существующую задачу -> вызывает assign_task, который возвращает TaskRead
        return assign_task(id_task, assigned_to, session, current_user)
    else:
        # Создаем новую персональную задачу -> вызывает create_task, который возвращает TaskRead
        if not title:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Для создания новой задачи необходимо указать её название (title).")
        new_task_data = TaskCreate(
            title=title,
            description=description,
            status=status,
            priority=priority,
            deadline=deadline,
            department_id=department_id,
            assigned_to_logins=[assigned_to] # <-- Назначаем сразу этому сотруднику
        )
        return create_task(new_task_data, session, current_user)
# ---

from app.FastAPI.models import TaskHistory

def get_task_history(id_task: int, session: Session):
    return session.exec(select(TaskHistory).where(TaskHistory.task_id == id_task).order_by(TaskHistory.changed_at.desc())).all()
