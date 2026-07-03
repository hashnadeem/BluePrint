from datetime import datetime, date
from typing import Literal, Optional, List
from pydantic import BaseModel, Field, ConfigDict


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = None
    project_id: int
    assignee_id: Optional[int] = None
    status: Literal["todo", "in_progress", "done"] = "todo"
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: Optional[date] = None
    tags: List[str] = Field(default_factory=list)


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = None
    assignee_id: Optional[int] = None
    status: Optional[Literal["todo", "in_progress", "done"]] = None
    priority: Optional[Literal["low", "medium", "high"]] = None
    due_date: Optional[date] = None
    tags: Optional[List[str]] = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    project_id: int
    assignee_id: Optional[int]
    status: str
    priority: str
    due_date: Optional[date]
    created_at: datetime
    updated_at: datetime
    tags: List[str] = []

    @classmethod
    def from_orm_task(cls, task):
        data = {c: getattr(task, c) for c in [
            "id", "title", "description", "project_id", "assignee_id",
            "status", "priority", "due_date", "created_at", "updated_at",
        ]}
        data["tags"] = [t.name for t in task.tags]
        return cls(**data)
