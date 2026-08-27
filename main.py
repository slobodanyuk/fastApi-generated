"""Минимальный API для управления задачами."""

from fastapi import FastAPI, HTTPException, Path, status
from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """Данные, необходимые для создания задачи."""

    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Краткое название задачи (от 3 до 100 символов).",
        examples=["Подготовить отчёт"],
    )
    description: str | None = Field(
        default=None,
        description="Дополнительное описание задачи.",
        examples=["Собрать данные и оформить итоговый документ."],
    )
    priority: int = Field(
        ...,
        ge=1,
        le=5,
        description="Приоритет задачи: 1 — самый низкий, 5 — самый высокий.",
        examples=[3],
    )


class TaskResponse(TaskCreate):
    """Задача, возвращаемая API после создания или поиска."""

    id: int = Field(
        ...,
        description="Уникальный идентификатор задачи.",
        examples=[1],
    )


app = FastAPI(
    title="Task Manager API",
    description="Минимальный API для создания задач и получения задачи по идентификатору.",
    version="1.0.0",
)

tasks: dict[int, TaskResponse] = {}
next_task_id = 1


@app.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать задачу",
    description=(
        "Создаёт новую задачу и возвращает её данные вместе с уникальным "
        "идентификатором. Данные хранятся только в памяти приложения."
    ),
    responses={
        201: {"description": "Задача успешно создана."},
        422: {
            "description": (
                "Ошибка валидации: отсутствует обязательное поле или "
                "значение не соответствует ограничениям модели."
            )
        },
    },
)
def create_task(task: TaskCreate) -> TaskResponse:
    """Сохраняет задачу во временном хранилище и назначает ей идентификатор."""

    global next_task_id

    created_task = TaskResponse(id=next_task_id, **task.model_dump())
    tasks[next_task_id] = created_task
    next_task_id += 1
    return created_task


@app.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Получить задачу",
    description="Возвращает задачу по уникальному идентификатору.",
    responses={
        200: {"description": "Задача найдена и возвращена."},
        404: {
            "description": "Задача с указанным идентификатором отсутствует."
        },
        422: {
            "description": "Идентификатор задачи должен быть положительным целым числом."
        },
    },
)
def get_task(
    task_id: int = Path(
        ...,
        gt=0,
        description="Уникальный положительный идентификатор задачи.",
        examples=[1],
    ),
) -> TaskResponse:
    """Находит задачу в памяти или возвращает ошибку 404."""

    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Задача с таким идентификатором не найдена.",
        )
    return task