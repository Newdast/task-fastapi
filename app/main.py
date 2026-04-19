from fastapi import FastAPI
from app.routes import tasks

app = FastAPI(
  title="Task API",
  description="API de gestión de tareas",
  version="1.0.0"
)

app.include_router(tasks.router)

@app.get("/", tags=["Root"])
def read_root():
  """
  Endpoint raíz de la API.
  Retorna información básica.
  """
  return{
    "message":"Tasks API",
    "docs": "/docs",
    "endpoint": {
      "create": "POST /tasks/",
      "list": "GET /tasks/",
      "get": "GET /tasks/{id}",
      "update": "PUT /tasks/{id}",
      "patch": "PATCH /tasks/{id}",
      "complete": "POST /tasks/{id}/complete",
      "delete": "DELETE /tasks/{id}"
    }
  }
