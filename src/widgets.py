"""Custom widgets for the Kanban TUI."""



from textual.app import ComposeResult
from textual.containers import Vertical, ScrollableContainer, Horizontal
from textual.widgets import Static, Label
from textual.reactive import reactive
from textual.message import Message
from database import Task, TaskStatus


class TaskCard(Static):
    """A task card widget displaying task information."""

    DEFAULT_CSS = """
    TaskCard {
        width: 100%;
        height: auto;
        margin: 0 0 1 0;
        padding: 0 1;
        background: $surface;
        border: tall $primary-darken-2;
        color: $text;
    }

    TaskCard:hover {
        background: $surface-lighten-1;
        border: tall $primary;
    }

    TaskCard.selected {
        border: tall $accent;
        background: $primary-darken-3;
    }

    TaskCard .task-title {
        text-style: bold;
        color: $text;
        margin-top: 1;
        padding: 0 1;
    }

    TaskCard .task-description {
        color: $text-muted;
        margin-bottom: 1;
        padding: 0 1;
    }

    TaskCard .task-tags-container {
        height: auto;
        margin-bottom: 1;
        padding: 0 1;
    }

    TaskCard .tag {
        background: $accent-darken-3;
        color: $accent-lighten-2;
        padding: 0 1;
        margin-right: 1;
        text-style: italic;
    }
    """

    selected = reactive(False)

    class Selected(Message):
        """Message sent when a task is selected."""
        def __init__(self, task: Task) -> None:
            self.task = task
            super().__init__()

    def __init__(self, task: Task, **kwargs) -> None:
        super().__init__(**kwargs)
        self.task = task

    def compose(self) -> ComposeResult:
        """Compose the task card content."""
        yield Label(self.task.title, classes="task-title")
        if self.task.description:
            desc = self.task.description.split("\n")[0]
            yield Label(
                desc[:47] + ("..." if len(desc) > 47 else ""),
                classes="task-description"
            )
        
        if self.task.tags:
            with Horizontal(classes="task-tags-container"):
                for tag in self.task.tags:
                    if tag.strip():
                        yield Label(f" {tag.strip()} ", classes="tag")

    def watch_selected(self, selected: bool) -> None:
        """Update styling when selection changes."""
        self.set_class(selected, "selected")

    def on_click(self) -> None:
        """Handle click events."""
        self.post_message(self.Selected(self.task))


class KanbanColumn(Vertical):
    """A Kanban column widget containing tasks."""

    DEFAULT_CSS = """
    KanbanColumn {
        width: 1fr;
        height: 100%;
        border: round $primary;
        padding: 1;
        margin: 0 1;
    }

    KanbanColumn.focused {
        border: round $accent;
    }

    KanbanColumn > .column-header {
        dock: top;
        height: 3;
        content-align: center middle;
        text-style: bold;
        background: $primary-darken-2;
        margin-bottom: 1;
    }

    KanbanColumn > .column-header.todo {
        background: $warning-darken-2;
        color: $text;
    }

    KanbanColumn > .column-header.doing {
        background: $primary-darken-2;
        color: $text;
    }

    KanbanColumn > .column-header.done {
        background: $success-darken-2;
        color: $text;
    }

    KanbanColumn > ScrollableContainer {
        height: 1fr;
    }

    KanbanColumn .empty-message {
        color: $text-muted;
        text-style: italic;
        text-align: center;
        padding: 2;
    }
    """

    focused_column = reactive(False)

    COLUMN_TITLES = {
        TaskStatus.TODO: "📋 To Do",
        TaskStatus.DOING: "🔄 Doing",
        TaskStatus.DONE: "✅ Done",
    }

    def __init__(self, status: TaskStatus, tasks: list[Task] = None, **kwargs) -> None:
        super().__init__(**kwargs)
        self.status = status
        self.tasks = tasks or []
        self.selected_index = 0

    def compose(self) -> ComposeResult:
        """Compose the column content."""
        yield Static(
            self.COLUMN_TITLES[self.status],
            classes=f"column-header {self.status.value}"
        )
        with ScrollableContainer():
            if self.tasks:
                for i, task in enumerate(self.tasks):
                    card = TaskCard(task, id=f"task-{task.id}")
                    if i == 0:
                        card.selected = True
                    yield card
            else:
                yield Static("No tasks", classes="empty-message")

    def watch_focused_column(self, focused: bool) -> None:
        """Update styling when focus changes."""
        self.set_class(focused, "focused")

    def refresh_tasks(self, tasks: list[Task]) -> None:
        """Refresh the tasks in this column."""
        self.tasks = tasks
        container = self.query_one(ScrollableContainer)
        container.remove_children()
        
        if tasks:
            for i, task in enumerate(tasks):
                card = TaskCard(task, id=f"task-{task.id}")
                if i == self.selected_index:
                    card.selected = True
                container.mount(card)
        else:
            container.mount(Static("No tasks", classes="empty-message"))

    def select_task(self, index: int) -> Task | None:
        """Select a task by index."""
        if not self.tasks:
            return None
        
        # Deselect current
        cards = self.query(TaskCard)
        for card in cards:
            card.selected = False
        
        # Select new
        self.selected_index = max(0, min(index, len(self.tasks) - 1))
        cards = list(self.query(TaskCard))
        if cards and self.selected_index < len(cards):
            cards[self.selected_index].selected = True
            return self.tasks[self.selected_index]
        return None

    def get_selected_task(self) -> Task | None:
        """Get the currently selected task."""
        if not self.tasks or self.selected_index >= len(self.tasks):
            return None
        return self.tasks[self.selected_index]

    def move_selection(self, delta: int) -> Task | None:
        """Move selection by delta."""
        return self.select_task(self.selected_index + delta)
