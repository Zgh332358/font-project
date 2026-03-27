# api/routes/tasks.py
from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
from api.models.schemas import TaskStatusResponse

router = APIRouter(prefix="/tasks", tags=["tasks"])

# In-memory task storage (same as in font.py)
_tasks: Dict[str, Dict] = {}


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """Get status of a background task."""
    if task_id not in _tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = _tasks[task_id]
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        created_at=task["created_at"],
        completed_at=task.get("completed_at"),
        progress=task.get("progress"),
        result=task.get("result"),
        error=task.get("error")
    )
