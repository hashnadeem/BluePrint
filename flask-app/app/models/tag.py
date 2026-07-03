from app.database.db import db
from app.models.associations import task_tags


class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)

    tasks = db.relationship("Task", secondary=task_tags, back_populates="tags")

    def to_dict(self):
        return {"id": self.id, "name": self.name}
