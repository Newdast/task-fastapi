from fastapi import APIRouter, HTTPException, status, Query
from typing import Annotated

from app.models import (
  TaskDB,
  TaskCreate,
  TaskUpdate,
  TaskPatch,
  TaskResponse,
  TaskListResponse,
  Priority
)
from app import database

router = APIRouter(
  prefix="/tasks",
  tags=["Tasks"]
)

def error_page(metadata: TaskDB | None) -> TaskDB:
  if metadata is None:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Task not found"
    )
  return metadata


@router.post(
  "/",
  response_model=TaskResponse,
  status_code=status.HTTP_201_CREATED,
  summary="Crear una nueva tarea",
  description="Crea una tarea con título, descripción opcional y prioridad"
)
def create_task(task: TaskCreate) -> TaskResponse:
  """
  Crea una nueva tarea.

  - **title**: Título de la tarea (requerido, máx 100 chars)
  - **description**: Descripción opcional (máx 500 chars)
  - **priority**: Prioridad (low/medium/high), default: medium
  """
  db_task = database.create_task(task)
  return TaskResponse.model_validate(db_task)

@router.get(
  "/",
  response_model=TaskListResponse,
  summary= "Listar tareas"
)
def list_tasks(
  skip: Annotated[int, Query(ge=0)] = 0,
  limit: Annotated[int, Query(ge=1, le=100)] = 10,
  priority: Annotated[Priority | None, Query()] = None,
  completed: Annotated[bool | None, Query()] = None
)-> TaskListResponse:
  """
  Obtiene la lista de tareas, con paginación y filtros (opcionales)
  """
  tasks_db, total = database.get_all_tasks(skip, limit, priority, completed)
  tasks_response = [TaskResponse.model_validate(task) for task in tasks_db]

  return TaskListResponse(
    items=tasks_response,
    total=total,
    skip=skip,
    limit=limit
  )

@router.get(
  "/{task_id}",
  response_model=TaskResponse,
  summary="Obtener una tarea específica"
)
def get_task(task_id: int)-> TaskDB:
  """
  Obtiene una tarea por su ID

  Retorna 404 si la tarea no existe
  """
  task = database.get_task(task_id)

  return error_page(task)

@router.put(
  "/{task_id}",
  response_model=TaskResponse,
  summary="Actualizar tarea (reemplazo completo)"
)
def update_task(task_id: int, task_update: TaskUpdate) -> TaskDB:
  """
  Actualización completa de una tarea (PUT).

  Requiere enviar todos los campos.
  Retorna 404 si la tarea no existe
  """
  update_task = database.update_task(task_id, task_update)

  if update_task is None:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail=f"Task with ID {task_id} not found"
    )

  return error_page(update_task)

@router.patch(
  "/{task_id}",
  response_model=TaskResponse,
  summary="Actualizar tarea (reemplazo parcial)"
)
def patch_task(task_id: int, task_patch: TaskPatch) -> TaskDB:
  """
  Actulización parcial de una tarea (PATCH).

  Requiere solo los campos a actualizar.
  Retorna 404 si la tarea no existe.
  """
  update_task = database.patch_task(task_id, task_patch)

  return error_page(update_task)

@router.post(
  "/{task_id}/completed",
  response_model=TaskResponse,
  summary="Marcar/desmarcar como completada"
)
def toggle_task_complete(task_id: int) -> TaskDB:
  """
  Cambia el estado de completado de una tarea (toggle).

  - Si está completada -> la marca como pendiente
  - Si está pendiente -> la marca como completa

  Retorna 404 si la tarea no existe.
  """
  update_task= database.toggle_completed(task_id)

  return error_page(update_task)


@router.delete(
  "/{task_id}",
  status_code=status.HTTP_204_NO_CONTENT,
  summary="Eliminar una tarea"
)
def delete_task(task_id: int) -> None:
  """
  Elimina una tarea permanentemente.

  Retorna 204 No Content si se elimina exitosamente.
  Retorna 404 si la tarea no existe.
  """
  deleted = database.delete_task(task_id)

  if not deleted:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail="Task not found"
    )

