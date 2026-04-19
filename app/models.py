from datetime import datetime, timezone
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, Field, BeforeValidator



def validate_not_empty(value: str | None) -> str | None:
  """
  Valida que un string no esté vacío ni contenga solo espacios.
  Retorna None si el valor es None, sino retorna el string con strip.
  """
  if value is None:
      return value
  value = value.strip()
  if not value:
      raise ValueError("No puede estar vacío")
  return value

# Type Aliases
TITLE = Annotated[str, Field(max_length=100), BeforeValidator(validate_not_empty)]
DESCRIPTION = Annotated[str | None, Field(max_length=500)]

# ENUM
class Priority(StrEnum):
  """
  Niveles de prioridad de las tareas
  """
  LOW = "low"
  MEDIUM = "medium"
  HIGH =  "high"


# BASEMODEL TASK
class TaskBase(BaseModel):
  """
  Base con los campos comunes de una tarea
  """
  title: TITLE
  description: DESCRIPTION = None
  priority: Priority = Priority.MEDIUM


# POST
class TaskCreate(TaskBase):
  """
  Esquema para crear una nueva tarea (POST /tasks/)
  """
  pass


# PUT
class TaskUpdate(BaseModel):
  """
  Actualización completa (PUT /tasks/{id})
  """
  title: TITLE
  description: DESCRIPTION = None
  priority: Priority
  completed: bool


# PATCH
class TaskPatch(BaseModel):
  """
  Actualización parcial (PATCH /tasks/{id})
  """
  title: Annotated[str | None, Field(max_length=100), BeforeValidator(validate_not_empty)] = None
  description: DESCRIPTION = None
  priority: Priority | None = None
  completed: bool | None = None


# DB: schema interno
class TaskDB(TaskBase):
  """
  Representación de una tarea en la DB.
  Incluye todos los campos, incluyendo metadatos.
  """
  id: int
  created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
  updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
  completed_at: datetime | None = None
  completed: bool = False


class TaskResponse(TaskBase):
  """
  Respuesta de una tarea individual.
  """
  id: int
  completed: bool =  False
  created_at: datetime
  completed_at: datetime | None

  model_config = {
      "from_attributes": True
  }


class TaskListResponse(BaseModel):
  """
  Listado de tareas con paginación
  """
  items: list[TaskResponse]
  total: int
  skip: int
  limit: int

  # Formato de respuesta esperado
  model_config = {
      "from_attributes": True,
      "json_schema_extra": {
          "example": {
              "task" : [
                  {
                      "id": 1,
                      "title": "Tarea A",
                      "description": "Gestión interna",
                      "priority": "high",
                      "completed": False,
                      "created_at": "2024-01-15T10:30:00Z",
                      "completed_at": None
                  }
              ],
              "total": 1,
              "skip": 0,
              "limit": 10
          }
      },
  }
