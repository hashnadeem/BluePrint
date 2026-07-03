# Database Design Documentation

## Domain: Task Management System

## Entities

### 1. User
| Column | Type | Constraints |
|---|---|---|
| id | Integer | PK, autoincrement |
| name | String(100) | NOT NULL |
| email | String(150) | NOT NULL, UNIQUE |
| password_hash | String(255) | NOT NULL |
| role | String(20) | NOT NULL, default='member' (admin/member) |
| created_at | DateTime | NOT NULL, default=now |

### 2. Project
| Column | Type | Constraints |
|---|---|---|
| id | Integer | PK |
| name | String(150) | NOT NULL |
| description | Text | nullable |
| owner_id | Integer | FK -> users.id, NOT NULL |
| status | String(20) | default='active' (active/archived) |
| created_at | DateTime | NOT NULL, default=now |

### 3. Task
| Column | Type | Constraints |
|---|---|---|
| id | Integer | PK |
| title | String(200) | NOT NULL |
| description | Text | nullable |
| project_id | Integer | FK -> projects.id, NOT NULL, ON DELETE CASCADE |
| assignee_id | Integer | FK -> users.id, nullable |
| status | String(20) | default='todo' (todo/in_progress/done) |
| priority | String(10) | default='medium' (low/medium/high) |
| due_date | Date | nullable |
| created_at | DateTime | NOT NULL, default=now |
| updated_at | DateTime | NOT NULL, default=now, onupdate=now |

### 4. Comment
| Column | Type | Constraints |
|---|---|---|
| id | Integer | PK |
| task_id | Integer | FK -> tasks.id, NOT NULL, ON DELETE CASCADE |
| author_id | Integer | FK -> users.id, NOT NULL |
| body | Text | NOT NULL |
| created_at | DateTime | NOT NULL, default=now |

### 5. Tag
| Column | Type | Constraints |
|---|---|---|
| id | Integer | PK |
| name | String(50) | NOT NULL, UNIQUE |

### Association: task_tags (many-to-many)
| Column | Type | Constraints |
|---|---|---|
| task_id | Integer | FK -> tasks.id, PK part |
| tag_id | Integer | FK -> tags.id, PK part |

## Relationships
- User (1) ── (N) Project [owner]
- User (1) ── (N) Task [assignee, nullable]
- User (1) ── (N) Comment [author]
- Project (1) ── (N) Task, cascade delete
- Task (1) ── (N) Comment, cascade delete
- Task (N) ── (N) Tag via task_tags

## Constraints & Integrity Rules
- `users.email` unique, not null
- `tags.name` unique
- Cascade delete: deleting a Project deletes its Tasks; deleting a Task deletes its Comments and task_tags rows
- `tasks.status` restricted via application-level enum validation (todo/in_progress/done)
- `tasks.priority` restricted via enum (low/medium/high)
- Transactions: task creation + audit log write, and bulk import, are wrapped in a single DB transaction (commit/rollback)

## Why this schema
It covers one-to-many (User→Project, Project→Task, User→Task, Task→Comment) and many-to-many (Task↔Tag) relationship types, gives natural grounds for filtering/searching (by status, priority, assignee, tag, text search on title), and supports a meaningful "slow operation" (aggregating tasks/comments into a project report).
