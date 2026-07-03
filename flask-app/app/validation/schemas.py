from marshmallow import Schema, fields, validate


class UserCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True)
    password = fields.String(required=True, validate=validate.Length(min=8))
    role = fields.String(validate=validate.OneOf(["admin", "member"]), load_default="member")


class ProjectCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=150))
    description = fields.String(required=False, allow_none=True)
    owner_id = fields.Integer(required=True)
    status = fields.String(validate=validate.OneOf(["active", "archived"]), load_default="active")


class ProjectUpdateSchema(Schema):
    name = fields.String(validate=validate.Length(min=1, max=150))
    description = fields.String(allow_none=True)
    status = fields.String(validate=validate.OneOf(["active", "archived"]))


class TaskCreateSchema(Schema):
    title = fields.String(required=True, validate=validate.Length(min=1, max=200))
    description = fields.String(required=False, allow_none=True)
    project_id = fields.Integer(required=True)
    assignee_id = fields.Integer(required=False, allow_none=True)
    status = fields.String(validate=validate.OneOf(["todo", "in_progress", "done"]), load_default="todo")
    priority = fields.String(validate=validate.OneOf(["low", "medium", "high"]), load_default="medium")
    due_date = fields.Date(required=False, allow_none=True)
    tags = fields.List(fields.String(), required=False, load_default=list)


class TaskUpdateSchema(Schema):
    title = fields.String(validate=validate.Length(min=1, max=200))
    description = fields.String(allow_none=True)
    assignee_id = fields.Integer(allow_none=True)
    status = fields.String(validate=validate.OneOf(["todo", "in_progress", "done"]))
    priority = fields.String(validate=validate.OneOf(["low", "medium", "high"]))
    due_date = fields.Date(allow_none=True)
    tags = fields.List(fields.String())


class CommentCreateSchema(Schema):
    author_id = fields.Integer(required=True)
    body = fields.String(required=True, validate=validate.Length(min=1))
