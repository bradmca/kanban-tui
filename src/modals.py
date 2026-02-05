"""Modal dialogs for the Kanban TUI."""

from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, TextArea, Static
from textual.binding import Binding

from database import Task


class TaskModal(ModalScreen[Task | None]):
    """Modal for creating or editing a task."""

    DEFAULT_CSS = """
    TaskModal {
        align: center middle;
    }

    TaskModal > Vertical {
        width: 60;
        height: auto;
        max-height: 80%;
        background: $surface;
        border: thick $primary;
        padding: 1 2;
    }

    TaskModal .modal-title {
        text-align: center;
        text-style: bold;
        color: $accent;
        padding-bottom: 1;
        border-bottom: solid $primary-darken-2;
        margin-bottom: 1;
    }

    TaskModal Label {
        margin-top: 1;
        color: $text-muted;
    }

    TaskModal Input, TaskModal TextArea {
        margin-bottom: 1;
    }

    TaskModal TextArea {
        height: 5;
    }

    TaskModal .button-row {
        margin-top: 1;
        align: center middle;
        height: auto;
    }

    TaskModal Button {
        margin: 0 1;
    }
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
    ]

    def __init__(self, task: Task = None, **kwargs) -> None:
        super().__init__(**kwargs)
        self.task = task
        self.is_edit = task is not None

    def compose(self) -> ComposeResult:
        """Compose the modal content."""
        with Vertical():
            yield Static(
                "Edit Task" if self.is_edit else "New Task",
                classes="modal-title"
            )
            
            yield Label("Title *")
            yield Input(
                value=self.task.title if self.task else "",
                placeholder="Enter task title...",
                id="task-title"
            )
            
            yield Label("Description")
            yield TextArea(
                self.task.description if self.task else "",
                id="task-description"
            )
            
            yield Label("Tags (comma-separated)")
            yield Input(
                value=",".join(self.task.tags) if self.task and self.task.tags else "",
                placeholder="e.g., urgent, feature, bug",
                id="task-tags"
            )
            
            with Horizontal(classes="button-row"):
                yield Button("Save", variant="success", id="save-btn")
                yield Button("Cancel", variant="error", id="cancel-btn")

    def on_mount(self) -> None:
        """Focus the title input on mount."""
        self.query_one("#task-title", Input).focus()

    def action_cancel(self) -> None:
        """Cancel the modal."""
        self.dismiss(None)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "cancel-btn":
            self.dismiss(None)
        elif event.button.id == "save-btn":
            self._save_task()

    def _save_task(self) -> None:
        """Gather input and dismiss with result."""
        title = self.query_one("#task-title", Input).value.strip()
        if not title:
            self.query_one("#task-title", Input).focus()
            return

        description = self.query_one("#task-description", TextArea).text.strip()
        tags_input = self.query_one("#task-tags", Input).value.strip()
        tags = [t.strip() for t in tags_input.split(",") if t.strip()]

        # Create a result dict (we'll handle actual DB ops in the app)
        result = {
            "title": title,
            "description": description,
            "tags": tags,
        }
        if self.task:
            result["id"] = self.task.id
        
        self.dismiss(result)


class ConfirmModal(ModalScreen[bool]):
    """Modal for confirming actions."""

    DEFAULT_CSS = """
    ConfirmModal {
        align: center middle;
    }

    ConfirmModal > Vertical {
        width: 50;
        height: auto;
        background: $surface;
        border: thick $error;
        padding: 2;
    }

    ConfirmModal .confirm-title {
        text-align: center;
        text-style: bold;
        color: $error;
        margin-bottom: 1;
    }

    ConfirmModal .confirm-message {
        text-align: center;
        margin-bottom: 2;
    }

    ConfirmModal .button-row {
        align: center middle;
        height: auto;
    }

    ConfirmModal Button {
        margin: 0 1;
    }
    """

    BINDINGS = [
        Binding("escape", "cancel", "Cancel"),
        Binding("y", "confirm", "Yes"),
        Binding("n", "cancel", "No"),
    ]

    def __init__(self, title: str, message: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.title_text = title
        self.message_text = message

    def compose(self) -> ComposeResult:
        """Compose the modal content."""
        with Vertical():
            yield Static(self.title_text, classes="confirm-title")
            yield Static(self.message_text, classes="confirm-message")
            with Horizontal(classes="button-row"):
                yield Button("Yes (Y)", variant="error", id="yes-btn")
                yield Button("No (N)", variant="primary", id="no-btn")

    def action_confirm(self) -> None:
        """Confirm the action."""
        self.dismiss(True)

    def action_cancel(self) -> None:
        """Cancel the action."""
        self.dismiss(False)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "yes-btn":
            self.dismiss(True)
        else:
            self.dismiss(False)


class HelpModal(ModalScreen[None]):
    """Modal for displaying help information."""

    DEFAULT_CSS = """
    HelpModal {
        align: center middle;
    }

    HelpModal > Vertical {
        width: 70;
        height: auto;
        max-height: 80%;
        background: $surface;
        border: thick $accent;
        padding: 1 2;
    }

    HelpModal .help-title {
        text-align: center;
        text-style: bold;
        color: $accent;
        padding-bottom: 1;
        border-bottom: solid $primary-darken-2;
        margin-bottom: 1;
    }

    HelpModal .help-section {
        margin-top: 1;
        text-style: bold;
        color: $primary;
    }

    HelpModal .help-key {
        color: $accent;
    }

    HelpModal .help-desc {
        color: $text-muted;
    }

    HelpModal .button-row {
        margin-top: 2;
        align: center middle;
        height: auto;
    }
    """

    BINDINGS = [
        Binding("escape", "close", "Close"),
        Binding("q", "close", "Close"),
    ]

    def compose(self) -> ComposeResult:
        """Compose the help content."""
        with Vertical():
            yield Static("⌨️ Keyboard Shortcuts", classes="help-title")
            
            yield Static("Navigation", classes="help-section")
            yield Static("[bold cyan]h/l[/] or [bold cyan]←/→[/] - Move between columns", markup=True)
            yield Static("[bold cyan]j/k[/] or [bold cyan]↓/↑[/] - Move between tasks", markup=True)
            yield Static("[bold cyan]Tab[/] - Cycle columns forward", markup=True)
            yield Static("[bold cyan]Shift+Tab[/] - Cycle columns backward", markup=True)
            
            yield Static("Task Actions", classes="help-section")
            yield Static("[bold cyan]n[/] or [bold cyan]a[/] - Create new task", markup=True)
            yield Static("[bold cyan]e[/] or [bold cyan]Enter[/] - Edit selected task", markup=True)
            yield Static("[bold cyan]d[/] or [bold cyan]Delete[/] - Delete selected task", markup=True)
            yield Static("[bold cyan]>[/] - Move task to next column", markup=True)
            yield Static("[bold cyan]<[/] - Move task to previous column", markup=True)
            
            yield Static("Application", classes="help-section")
            yield Static("[bold cyan]?[/] - Show this help", markup=True)
            yield Static("[bold cyan]q[/] or [bold cyan]Ctrl+C[/] - Quit application", markup=True)
            
            with Horizontal(classes="button-row"):
                yield Button("Close", variant="primary", id="close-btn")

    def action_close(self) -> None:
        """Close the modal."""
        self.dismiss(None)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        self.dismiss(None)
