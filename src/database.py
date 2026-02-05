"""SQLite database module for task persistence."""

import sqlite3
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from enum import Enum


class TaskStatus(Enum):
    """Task status enumeration matching Kanban columns."""
    TODO = "todo"
    DOING = "doing"
    DONE = "done"


@dataclass
class Task:
    """Represents a Kanban task."""
    id: int
    title: str
    description: str
    status: TaskStatus
    tags: list[str]
    created_at: str
    updated_at: str

    @classmethod
    def from_row(cls, row: tuple) -> "Task":
        """Create a Task from a database row."""
        return cls(
            id=row[0],
            title=row[1],
            description=row[2] or "",
            status=TaskStatus(row[3]),
            tags=row[4].split(",") if row[4] else [],
            created_at=row[5],
            updated_at=row[6],
        )


class Database:
    """SQLite database handler for Kanban tasks."""

    def __init__(self, db_path: Optional[Path] = None):
        """Initialize database connection."""
        if db_path is None:
            db_path = Path.home() / ".kanban-tui" / "tasks.db"
        
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self._init_schema()

    def _init_schema(self) -> None:
        """Initialize the database schema."""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL DEFAULT 'todo',
                tags TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def create_task(self, title: str, description: str = "", tags: list[str] = None) -> Task:
        """Create a new task."""
        tags_str = ",".join(tags) if tags else ""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO tasks (title, description, status, tags)
            VALUES (?, ?, ?, ?)
            """,
            (title, description, TaskStatus.TODO.value, tags_str),
        )
        self.conn.commit()
        return self.get_task(cursor.lastrowid)

    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a task by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
        row = cursor.fetchone()
        return Task.from_row(row) if row else None

    def get_tasks_by_status(self, status: TaskStatus) -> list[Task]:
        """Get all tasks with a specific status."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM tasks WHERE status = ? ORDER BY updated_at DESC",
            (status.value,),
        )
        return [Task.from_row(row) for row in cursor.fetchall()]

    def get_all_tasks(self) -> list[Task]:
        """Get all tasks."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM tasks ORDER BY status, updated_at DESC")
        return [Task.from_row(row) for row in cursor.fetchall()]

    def update_task_status(self, task_id: int, status: TaskStatus) -> Optional[Task]:
        """Update a task's status."""
        cursor = self.conn.cursor()
        cursor.execute(
            """
            UPDATE tasks 
            SET status = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = ?
            """,
            (status.value, task_id),
        )
        self.conn.commit()
        return self.get_task(task_id)

    def update_task(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        tags: Optional[list[str]] = None,
    ) -> Optional[Task]:
        """Update a task's details."""
        task = self.get_task(task_id)
        if not task:
            return None

        new_title = title if title is not None else task.title
        new_description = description if description is not None else task.description
        new_tags = ",".join(tags) if tags is not None else ",".join(task.tags)

        cursor = self.conn.cursor()
        cursor.execute(
            """
            UPDATE tasks 
            SET title = ?, description = ?, tags = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE id = ?
            """,
            (new_title, new_description, new_tags, task_id),
        )
        self.conn.commit()
        return self.get_task(task_id)

    def delete_task(self, task_id: int) -> bool:
        """Delete a task."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        self.conn.commit()
        return cursor.rowcount > 0

    def get_all_tags(self) -> list[str]:
        """Get all unique tags."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT DISTINCT tags FROM tasks WHERE tags != ''")
        all_tags = set()
        for (tags_str,) in cursor.fetchall():
            for tag in tags_str.split(","):
                if tag.strip():
                    all_tags.add(tag.strip())
        return sorted(all_tags)

    def close(self) -> None:
        """Close the database connection."""
        self.conn.close()
