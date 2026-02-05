"""Main Kanban TUI application."""

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Input
from textual.binding import Binding
from textual.reactive import reactive

from database import Database, TaskStatus
from widgets import KanbanColumn, TaskCard
from modals import TaskModal, ConfirmModal, HelpModal


class SearchBar(Input):
    """A search bar for filtering tasks."""
    DEFAULT_CSS = """
    SearchBar {
        margin: 0 1;
        background: $surface;
        border: none;
        height: 3;
    }
    SearchBar:focus {
        border: tall $accent;
    }
    """


class KanbanApp(App):
    """A terminal-based Kanban board application."""

    CSS = """
    Screen {
        background: $background;
    }

    #header-container {
        height: auto;
        border-bottom: solid $primary;
        padding: 0 1;
    }

    #board {
        width: 100%;
        height: 1fr;
        padding: 0 1;
    }

    #status-bar {
        dock: bottom;
        height: 1;
        background: $primary-darken-3;
        color: $text-muted;
        padding: 0 2;
    }

    .column-title-container {
        height: 3;
        align: center middle;
    }
    """

    TITLE = "Kanban TUI"
    SUB_TITLE = "Terminal Task Manager"

    BINDINGS = [
        # Navigation
        Binding("h", "move_column(-1)", "← Column", show=False),
        Binding("l", "move_column(1)", "→ Column", show=False),
        Binding("left", "move_column(-1)", "← Column", show=False),
        Binding("right", "move_column(1)", "→ Column", show=False),
        Binding("j", "move_task(1)", "↓ Task", show=False),
        Binding("k", "move_task(-1)", "↑ Task", show=False),
        Binding("down", "move_task(1)", "↓ Task", show=False),
        Binding("up", "move_task(-1)", "↑ Task", show=False),
        Binding("tab", "cycle_column(1)", "Next Column", show=False),
        Binding("shift+tab", "cycle_column(-1)", "Prev Column", show=False),
        Binding("f", "focus_search", "Search/Filter"),
        Binding("slash", "focus_search", "Search/Filter", show=False),
        
        # Task Actions
        Binding("n", "new_task", "New Task"),
        Binding("a", "new_task", "New Task", show=False),
        Binding("e", "edit_task", "Edit Task"),
        Binding("enter", "edit_task", "Edit Task", show=False),
        Binding("d", "delete_task", "Delete Task"),
        Binding("delete", "delete_task", "Delete Task", show=False),
        Binding("greater_than", "move_task_right", "Move →"),
        Binding("less_than", "move_task_left", "Move ←"),
        
        # Application
        Binding("question_mark", "show_help", "Help"),
        Binding("q", "quit", "Quit"),
    ]

    current_column = reactive(0)
    search_query = reactive("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = Database()
        self.columns: list[KanbanColumn] = []

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        yield Header()
        
        with Vertical(id="header-container"):
            yield SearchBar(placeholder="Search tasks or filter by #tag...", id="search-bar")
        
        with Horizontal(id="board"):
            # Create the three Kanban columns
            for status in [TaskStatus.TODO, TaskStatus.DOING, TaskStatus.DONE]:
                tasks = self.db.get_tasks_by_status(status)
                column = KanbanColumn(status, tasks, id=f"column-{status.value}")
                self.columns.append(column)
                yield column
        
        yield Static(
            "h/l: columns | j/k: tasks | n: new | e: edit | d: delete | >/<: move task | ?: help",
            id="status-bar"
        )
        yield Footer()

    def on_mount(self) -> None:
        """Initialize the app after mounting."""
        self._update_column_focus()

    def watch_current_column(self, old: int, new: int) -> None:
        """Update column focus when current column changes."""
        self._update_column_focus()

    def _update_column_focus(self) -> None:
        """Update visual focus indicator on columns."""
        for i, column in enumerate(self.columns):
            column.focused_column = (i == self.current_column)

    def _get_current_column(self) -> KanbanColumn:
        """Get the currently focused column."""
        return self.columns[self.current_column]

    def _refresh_all_columns(self) -> None:
        """Refresh all columns from the database with current search filter."""
        for status, column in zip(
            [TaskStatus.TODO, TaskStatus.DOING, TaskStatus.DONE],
            self.columns
        ):
            tasks = self.db.get_tasks_by_status(status)
            
            # Apply search filter
            if self.search_query:
                query = self.search_query.lower()
                is_tag_search = query.startswith("#")
                
                filtered_tasks = []
                for task in tasks:
                    if is_tag_search:
                        tag_to_find = query[1:]
                        if any(tag_to_find in t.lower() for t in task.tags):
                            filtered_tasks.append(task)
                    else:
                        if (query in task.title.lower() or 
                            query in task.description.lower() or
                            any(query in t.lower() for t in task.tags)):
                            filtered_tasks.append(task)
                tasks = filtered_tasks

            column.refresh_tasks(tasks)

    # Navigation Actions
    def action_focus_search(self) -> None:
        """Focus the search bar."""
        self.query_one("#search-bar").focus()

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle search input changes."""
        if event.input.id == "search-bar":
            self.search_query = event.value
            self._refresh_all_columns()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle search input submission."""
        if event.input.id == "search-bar":
            # Return focus to the board
            self.set_focus(None)
            self._update_column_focus()

    def action_move_column(self, delta: int) -> None:
        """Move to adjacent column."""
        new_col = self.current_column + delta
        if 0 <= new_col < len(self.columns):
            self.current_column = new_col

    def action_cycle_column(self, delta: int) -> None:
        """Cycle through columns."""
        self.current_column = (self.current_column + delta) % len(self.columns)

    def action_move_task(self, delta: int) -> None:
        """Move task selection up/down."""
        column = self._get_current_column()
        column.move_selection(delta)

    # Task Actions
    def action_new_task(self) -> None:
        """Open modal to create a new task."""
        def handle_result(result: dict | None) -> None:
            if result:
                self.db.create_task(
                    title=result["title"],
                    description=result["description"],
                    tags=result["tags"]
                )
                self._refresh_all_columns()

        self.push_screen(TaskModal(), handle_result)

    def action_edit_task(self) -> None:
        """Open modal to edit the selected task."""
        column = self._get_current_column()
        task = column.get_selected_task()
        if not task:
            return

        def handle_result(result: dict | None) -> None:
            if result and "id" in result:
                self.db.update_task(
                    task_id=result["id"],
                    title=result["title"],
                    description=result["description"],
                    tags=result["tags"]
                )
                self._refresh_all_columns()

        self.push_screen(TaskModal(task), handle_result)

    def action_delete_task(self) -> None:
        """Delete the selected task after confirmation."""
        column = self._get_current_column()
        task = column.get_selected_task()
        if not task:
            return

        def handle_result(confirmed: bool) -> None:
            if confirmed:
                self.db.delete_task(task.id)
                self._refresh_all_columns()

        self.push_screen(
            ConfirmModal(
                "Delete Task",
                f'Delete task "{task.title}"?'
            ),
            handle_result
        )

    def action_move_task_right(self) -> None:
        """Move the selected task to the next column."""
        column = self._get_current_column()
        task = column.get_selected_task()
        if not task:
            return

        status_order = [TaskStatus.TODO, TaskStatus.DOING, TaskStatus.DONE]
        current_idx = status_order.index(task.status)
        if current_idx < len(status_order) - 1:
            new_status = status_order[current_idx + 1]
            self.db.update_task_status(task.id, new_status)
            self._refresh_all_columns()

    def action_move_task_left(self) -> None:
        """Move the selected task to the previous column."""
        column = self._get_current_column()
        task = column.get_selected_task()
        if not task:
            return

        status_order = [TaskStatus.TODO, TaskStatus.DOING, TaskStatus.DONE]
        current_idx = status_order.index(task.status)
        if current_idx > 0:
            new_status = status_order[current_idx - 1]
            self.db.update_task_status(task.id, new_status)
            self._refresh_all_columns()

    def action_show_help(self) -> None:
        """Show the help modal."""
        self.push_screen(HelpModal())

    def on_task_card_selected(self, event: TaskCard.Selected) -> None:
        """Handle task card selection via click."""
        # Find which column contains this task and focus it
        for i, column in enumerate(self.columns):
            for j, task in enumerate(column.tasks):
                if task.id == event.task.id:
                    self.current_column = i
                    column.select_task(j)
                    return

    def action_quit(self) -> None:
        """Quit the application."""
        self.db.close()
        self.exit()


def main():
    """Entry point for the application."""
    app = KanbanApp()
    app.run()


if __name__ == "__main__":
    main()
