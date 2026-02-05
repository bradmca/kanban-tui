import pytest
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from database import Database, TaskStatus

@pytest.fixture
def db(tmp_path):
    db_file = tmp_path / "test_tasks.db"
    database = Database(db_path=db_file)
    yield database
    database.close()

def test_create_task(db):
    task = db.create_task("Test Title", "Test Description", ["tag1", "tag2"])
    assert task.title == "Test Title"
    assert task.description == "Test Description"
    assert "tag1" in task.tags
    assert task.status == TaskStatus.TODO

def test_update_status(db):
    task = db.create_task("Test Task")
    updated_task = db.update_task_status(task.id, TaskStatus.DOING)
    assert updated_task.status == TaskStatus.DOING

def test_delete_task(db):
    task = db.create_task("Delete me")
    assert db.delete_task(task.id) is True
    assert db.get_task(task.id) is None

def test_get_all_tags(db):
    db.create_task("Task 1", tags=["urgent", "feature"])
    db.create_task("Task 2", tags=["feature", "bug"])
    tags = db.get_all_tags()
    assert "urgent" in tags
    assert "feature" in tags
    assert "bug" in tags
    assert len(tags) == 3
