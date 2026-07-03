from datetime import datetime, timezone
from app.database.db import db
from app.models.associations import task_tags


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="todo")  # todo/in_progress/done
    priority = db.Column(db.String(10), nullable=False, default="medium")  # low/medium/high
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime, nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    project = db.relationship("Project", back_populates="tasks")
    assignee = db.relationship("User", back_populates="assigned_tasks")
    comments = db.relationship("Comment", back_populates="task", cascade="all, delete-orphan")
    tags = db.relationship("Tag", secondary=task_tags, back_populates="tasks")

    VALID_STATUSES = {"todo", "in_progress", "done"}
    VALID_PRIORITIES = {"low", "medium", "high"}

    def to_dict(self, include_comments=False):
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "project_id": self.project_id,
            "assignee_id": self.assignee_id,
            "status": self.status,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "tags": [t.name for t in self.tags],
        }
        if include_comments:
            data["comments"] = [c.to_dict() for c in self.comments]
        return data
