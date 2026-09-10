from .column import Column
from .project import Project
from .task import Task


class ProjectWithTasks:
    """ProjectWithTasks Class for TickTick."""

    def __init__(
        self,
        project: Project,
        tasks: list[Task] | None = None,
        columns: list[Column] | None = None,
    ) -> None:
        """Initialize a ProjectWithTasks object."""
        self.project = project
        self.tasks = tasks if tasks is not None else []
        self.columns = columns if columns is not None else []

    @staticmethod
    def from_dict(data: dict) -> "ProjectWithTasks":
        """Create a ProjectWithTasks instance from a dictionary."""
        project = Project.from_dict(data["project"]) if "project" in data else None
        tasks = (
            [
                Task.from_dict(task)
                for task in data.get("tasks", [])
                if task.get("status") in (0, "0", None)
            ]
            if data.get("tasks")
            else []
        )
        columns = (
            [Column.from_dict(col) for col in data.get("columns", [])]
            if data.get("columns")
            else []
        )

        return ProjectWithTasks(
            project=project,
            tasks=tasks,
            columns=columns,
        )

