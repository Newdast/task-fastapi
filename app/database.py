from datetime import datetime, timezone

from app.models import TaskDB, TaskCreate, TaskUpdate, TaskPatch, Priority

tasks_db: dict[int, TaskDB] = {}
_current_id = 0

# Helper function
def get_next_id() -> int:
  """
  General el siguiente id autoincremental
  """
  global _current_id
  _current_id += 1
  return _current_id

# POST
def create_task(task: TaskCreate) -> TaskDB:
  """
  Crea una nueva tarea en la DB

  Args:
      task_create: Datos de la tarea a crear

  Returns:
      TaskDB: Tarea con ID y timestamps
  """
  task_id = get_next_id()
  now = datetime.now(timezone.utc)

  new_task = TaskDB(
    id=task_id,
    **task.model_dump(),
    created_at=now,
    updated_at=now,
    completed_at=None,
    completed=False
  )

  tasks_db[task_id] = new_task

  return new_task

# GET A TASK
def get_task(task_id: int) -> TaskDB | None:
  """
  Obtine una tarea por un ID.

  Args:
    task_id: ID de la tarea

  Returns:
    TaskDB | None : La tarea si existe, None en caso contrario
  """
  return tasks_db.get(task_id)

# GET ALL TASK
def get_all_tasks(skip: int = 0, limit: int = 10, priority: Priority | None = None, completed: bool | None = None) -> tuple[list[TaskDB], int]:
  """
  Obtine una lista de tareas con paginación.

  Args:
    skip: Cantidad de registros a omitir
    limit: Cantidad máxima de registros a devolver
    priority: Filtrar por prioridad (opcional)
    completed: Filtrar por estado de completado (opcional)

  Returns:
    tuple[list[TaskDb], int]: (tareas filtradas y paginadas, total depues de filtros)
  """

  tasks = list(tasks_db.values())

  if priority is not None:
      tasks = [t for t in tasks if t.priority == priority]

  if completed is not None:
    tasks = [t for t in tasks if t.completed == completed]

  total = len(tasks)

  paginated_tasks = tasks[skip: skip + limit]

  return paginated_tasks, total

# POST: Updating data
def update_task(task_id: int, task_update: TaskUpdate) -> TaskDB | None:
  """
  Actualiza completamente una tarea (PUT).

  Args:
    task_id: ID de la tarea
    task_update: Datos completos para actualizar la tarea

  Returns:
    TaskDB | None: Tarea actualizada o None si no existe
  """
  task = tasks_db.get(task_id)

  if task is None:
    return None

  now = datetime.now(timezone.utc)

  update_task = TaskDB(
    id=task_id,
    **task_update.model_dump(),
    created_at=task.created_at,
    updated_at=now,
    completed_at=None
  )

  tasks_db[task_id] = update_task

  return update_task

# PATCH : Partially updating data
def patch_task(task_id: int, task_patch: TaskPatch) -> TaskDB | None:
  """
  Actuliza parcialmente una tarea (PATCH).

  Args:
    task_id: ID de la tarea.
    task_patch: Datos parciales para actulizar

  Returns:
    TaskDB | None: Tarea actualizada o None si no existe
  """
  task = tasks_db.get(task_id)

  if task is None:
    return None

  now = datetime.now(timezone.utc)
  update_data = task_patch.model_dump(exclude_unset=True)

  if "completed" in update_data:
    if update_data["completed"] and not task.completed:
      update_data["completed_at"] = now
    elif not update_data["completed"]:
      update_data["completed_at"] = None

  update_data["update_at"] = now

  update_task = task.model_copy(update=update_data)

  tasks_db[task_id] = update_task

  return update_task

def delete_task(task_id: int) -> bool:
  """
  Elimina una tarea de la DB

  Args:
    task_id: ID de la tarea

  Returns:
    bool: True si se eliminó, False si no existía
  """
  if task_id not in tasks_db:
    raise ValueError("Tarea no encontrada")

  del tasks_db[task_id]
  return True

def toggle_completed(task_id: int) -> TaskDB | None:
  """
  Cambia el estado de completado de una tarea (toggle).

  Args:
    task_id: ID de la tarea

  Returns:
    TaskDB | None: Tarea actualizada o None si no existe
  """
  task = tasks_db.get(task_id)

  if task is None:
    return None

  now = datetime.now(timezone.utc)

  new_completed = not task.completed

  update_task = task.model_copy(update={
    "completed": new_completed,
    "completed_at": now if new_completed else None,
    "updated_at": now
  })

  tasks_db[task_id] = update_task

  return update_task
